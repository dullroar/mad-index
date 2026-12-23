from contextlib import redirect_stdout
from datetime import date, datetime, timezone
from hashlib import sha256
import io
import json
from unittest import TestCase
from unittest.mock import Mock, patch
from scripts import dashboard_daily as a, dashboard_monitor as m, dashboard as d


class Adapters(TestCase):
    def test_request_limits(self):
        url='https://example.org/data'
        read=Mock()
        with self.assertRaises(PermissionError):
            a.acquire('kev',read)
        read.assert_not_called()
        with patch.dict(a.ROUTES,{'kev':dict(terms='terms',terms_hash=sha256(b'ok').hexdigest(),endpoint=url)}):
            read.return_value=b'changed'
            with self.assertRaises(PermissionError):
                a.acquire('kev',read)
            read.assert_called_once_with('terms')
        for dest,raw,length in [('https://other.org',b'a',1),(url,b'short',10),(url,b'too big',7)]:
            stream=io.BytesIO(raw)
            stream.url=dest
            stream.status=200
            stream.headers={'Content-Length':length}
            get=a.Reader([url],{'example.org'},budget=5,open_url=Mock(return_value=stream))
            with self.assertRaises((PermissionError,ValueError)):
                get(url)
            with self.assertRaises(PermissionError):
                get(url)
        with self.assertRaises(PermissionError):
            a.Reader([url],{'other.org'},open_url=read)(url)
        self.assertEqual(read.call_count,1)

    def test_memory_only(self):
        old=json.loads((d.SOURCE/'monitor.json').read_bytes())
        read=Mock(side_effect=[b'{}',b'changed',b'{"licenseId":"USGOV_WORKS"}',b'example'])
        failures={}
        with (
            redirect_stdout(io.StringIO()) as log,
            patch.object(m, 'project', return_value=old['shipping']['series']),
            patch.object(m.Path, 'write_bytes', side_effect=AssertionError),
        ):
            new,errors=m.collect(old,datetime.now(timezone.utc),None,read,
                                 authorized=set(m.FEEDS),failures=failures)
        self.assertEqual(old,new)
        self.assertEqual(errors,['hospital','tracker'])
        self.assertEqual(set(failures.values()),{'permission'})
        self.assertIn('Weekly tracker failed during permission', log.getvalue())
        self.assertEqual(read.call_count,4)

    def test_kev(self):
        def data(day):
            return json.dumps(dict(catalogVersion='1',title='Catalog',count=1,
                dateReleased='2026-12-04T14:00:00Z',vulnerabilities=[
                    dict(cveID='CVE-2026-1234',dateAdded=day)])).encode()
        start,stop=date(2026,12,1),date(2026,12,2)
        self.assertEqual(a.kev(data(str(start)),start,stop,True),1)
        self.assertEqual(a.kev(data(str(stop)),start,stop,True),0)
        with self.assertRaises(ValueError):
            a.kev(data(str(stop)),start,stop,False)

    def test_catalog_release_gaps_and_corrections(self):
        def data(added, released):
            return json.dumps(dict(catalogVersion='1', title='Catalog', count=1,
                dateReleased=released, vulnerabilities=[
                    dict(cveID='CVE-2026-1234', dateAdded=added)])).encode()

        now = datetime(2026, 12, 11, 14, tzinfo=timezone.utc)
        first = data('2026-12-07', '2026-12-09T23:00:00Z')
        rows = a.catalog_days(first, now, [])
        self.assertEqual(len(rows), 28)
        self.assertEqual(rows[-1]['through'], '2026-12-08')
        self.assertEqual(rows[-1]['expires'], '2026-12-12T00:00:00Z')
        self.assertEqual([r['value'] for r in rows[-2:]], [1, 0])
        later = now.replace(hour=15)
        self.assertEqual(a.catalog_days(first, later, rows), rows)
        corrected = data('2026-12-08', '2026-12-11T14:30:00Z')
        added = a.catalog_days(corrected, later, rows)
        history = a.roll(rows, added, '2026-12-11T15:00:00Z')
        self.assertEqual(len(history), 32)
        items = a.project(history)
        self.assertEqual(len(items), 30)
        self.assertEqual(items[-3]['revisions'], [rows[-1]])
        self.assertEqual(items[-3]['value'], 1)
        self.assertEqual(items[-3]['initial'], rows[-1]['initial'])
        self.assertTrue(all(r['rank'] is None and r['alert'] is None for r in items))
        with self.assertRaises(ValueError):
            a.catalog_days(first, later, history)
        with self.assertRaises(ValueError):
            a.catalog_days(corrected, now, [])
        for bad in (dict(expires=rows[0]['expires']), dict(issued=None), dict(credit=''),
                    dict(license=''), dict(state='partial'), dict(rank=91)):
            with self.assertRaises(ValueError):
                a.validate(dict(rows[-1], **bad))
        for output in d.build(daily_rows=history).values():
            self.assertIn(b'CISA Known Exploited Vulnerabilities Catalog', output)
            self.assertIn(b'CC0 1.0', output)
            self.assertNotIn(b'CVE-2026-1234', output)

    def test_sessions(self):
        row={'10y':4,'2y':3,'3m':5,'kind':'nominal','unit':'percent','day':'a'}
        self.assertEqual(a.curves([row],['a'],'nominal')['a'],{'2y':1,'3m':-1})
        real={'10y':1,'5y':2,'kind':'real','unit':'percent','day':'a'}
        self.assertEqual(a.curves([real],['a'],'real')['a'],{'5y':-1})
        for bad in [dict(row,unit='bps'),dict(row,day='b'),dict(row,extra=1),real]:
            with self.assertRaises(ValueError):
                a.curves([bad],['a'],'nominal')
        t='2026-01-03T00:00:00Z'
        rows=[dict(key='new',frequency='daily',issued=t,day=i,value=i/10) for i in (1,2)]
        self.assertEqual(a.ciss(rows,'new',[1,2],t),.1)
        for key,now in [('old',t),('new','2026-01-01T00:00:00Z')]:
            with self.assertRaises(ValueError):
                a.ciss(rows,key,[1,2],now)

    def test_quake_and_product(self):
        start,stop='2026-01-01T00:00:00Z','2026-01-02T00:00:00Z'
        event=dict(id='q',aliases=['q'],magnitude=6,scale='mw',origin=start,cleared=True)
        other=dict(event,id='b',aliases=['b'])
        self.assertEqual(a.earthquakes([event,other],start,stop,2,True),2)
        self.assertEqual(a.earthquakes([dict(event,origin=stop)],start,stop,1,True),0)
        for events,n,ok in [([event,event],2,True),([],1,True),([],0,False)]:
            with self.assertRaises(ValueError):
                a.earthquakes(events,start,stop,n,ok)
        self.assertIsNone(a.pager([],['q'],stop))
        products=[dict(event='q',product='p',tier=tier,issued=t) for tier,t in
                  [('red',start),('retracted',stop)]]
        self.assertEqual(a.pager(products,['q'],start),1)
        self.assertEqual(a.pager(products,['q'],stop),0)

    def test_route_details_stay_private(self):
        from test_dashboard_daily import SPEC, sample
        spec=dict(SPEC,hosts={'example.org'},endpoint='internal-only',terms_hash='internal-only')
        with patch.dict(a.ROUTES,{'test':spec}):
            files=d.build(daily_rows=[sample(1)])
            for data in files.values():
                self.assertNotIn(b'internal-only',data)
            with patch.dict(spec,meaning='<bad>'),self.assertRaises(ValueError):
                d.build(daily_rows=[sample(1)])
