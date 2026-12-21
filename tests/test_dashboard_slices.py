from datetime import date, datetime, timezone
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import dashboard as d, dashboard_slices as s
from src.mad_index.collect.ofr import HEADER

WEEK = date(2026, 12, 7)


class Slices(TestCase):
    def test_rsv_to_page_and_vintage(self):
        rows = [dict(jurisdiction='USA', weekendingdate='2026-12-'+day+'T00:00:00.000',
                     totalconfrsvnewadmper100k=v, totalconfrsvnewadmperchosprep=80)
                for day, v in [('05', 123.47), ('12', 123.57)]]
        values = s.rsv(rows, WEEK)
        self.assertEqual(values, dict(reporting=80, change=.1))
        rows[0]['totalconfrsvnewadmperchosprep'] = 79.99
        self.assertIsNone(s.rsv(rows, WEEK)['change'])
        with self.assertRaises(ValueError):
            s.rsv(rows*2, WEEK)
        source = json.loads((d.SOURCE/'monitor.json').read_bytes())['hospital']
        row = dict(series='rsv', snapshot=source['sha256'], week=str(WEEK), values=values,
                   credit='CDC · NHSN', license='US public domain')
        read = d.Path.read_text
        def fixture(path, **kw):
            return json.dumps([row]) if path.name == 'slices.json' else read(path, **kw)
        with patch.object(d.Path, 'read_text', fixture), patch.dict(s.APPROVED, {
                (str(WEEK),'rsv',source['sha256']): s.digest(row)}):
            self.assertIn(b'"change":0.1', d.render())
            for bad in [dict(raw='patient'),dict(snapshot='0'*64),dict(credit='<script>')]:
                with patch.dict(row,bad), self.assertRaises(ValueError):
                    d.render()

    def test_additions(self):
        rows = [dict(cveID=f'CVE-2026-100{i}', dateAdded=str(WEEK), vendorProject=v,
                     knownRansomwareCampaignUse='Unknown' if i else 'Known')
                for i,v in enumerate('BABAC')]
        def calc(day=WEEK):
            raw = json.dumps(dict(title='Test',catalogVersion='1',dateReleased='2026-12-14T00:00:00Z',
                                  count=len(rows),vulnerabilities=rows)).encode()
            return s.additions(raw,day,complete=True)
        self.assertEqual(calc(),dict(total=5,known=1,unknown=4,share=.2,leaders=['A','B'],bulk=[str(WEEK)]))
        self.assertIsNone(calc(date(2026,11,30))['share'])
        with patch.dict(rows[0],vendorProject='<img>'), self.assertRaises(ValueError):
            calc()
        rows.append(rows[0])
        with self.assertRaises(ValueError):
            calc()

    def test_news_and_sessions(self):
        rows = [s.gpr.HEADERS,*[(f'202612{i:02}',0,1,2,3,*['']*6) for i in range(7,14)]]
        self.assertEqual(s.split(rows,WEEK),dict(GPRD_ACT=2,GPRD_THREAT=3))
        with self.assertRaises(ValueError):
            s.split(rows[:-1],WEEK)
        cal = dict(id='test',start=str(WEEK),end_exclusive='2026-12-14',weekends='closed',
                   early_close='session',full_closures=[])
        csv = ','.join(HEADER)+'\n'+''.join(f'2026-12-{i:02},5,1,1,1,1,1,1,2,2\n' for i in range(7,12))
        def calc(text):
            return s.contributions(text.encode(),WEEK,cal,datetime(2026,12,15,tzinfo=timezone.utc),5)
        self.assertEqual(sum(calc(csv)['regions'].values()),5)
        for bad in [csv.replace('Credit','credit'),csv.replace(',2,2',',2,3'),csv.rsplit('\n',2)[0]]:
            with self.assertRaises(ValueError):
                calc(bad)
