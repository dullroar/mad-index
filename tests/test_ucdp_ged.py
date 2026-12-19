"""Synthetic archives for UCDP temporal containment and failure handling."""
import csv
from datetime import date
import io
import unittest
from unittest.mock import patch
import zipfile

from mad_index.collect import ucdp_ged as ged


def row(identifier, start, end=None, precision='1', kind='1'):
    values = dict.fromkeys(ged.FIELDS, '')
    values.update(id=str(identifier), year=start[:4], type_of_violence=kind, date_prec=precision,
                  date_start=start + ' 00:00:00.000', date_end=(end or start) + ' 00:00:00.000')
    return values


def archive(rows, fields=ged.FIELDS, member=ged.MEMBER, extra=False):
    content = io.StringIO(newline='')
    writer = csv.DictWriter(content, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(member, content.getvalue().encode())
        if extra:
            z.writestr('extra', b'')
    return out.getvalue()


def parse(rows):
    return ged._parse(archive(rows), expected_rows=len(rows), expected_years={int(r['year']) for r in rows})


class UcdpArchiveTests(unittest.TestCase):
    def test_containment_crossing_threshold_and_zero(self):
        rows = [row(1, '2023-01-02', '2023-01-08', '3'),
                row(2, '2023-01-03'), row(3, '2023-01-04'), row(4, '2023-01-05'),
                row(5, '2023-01-08', '2023-01-09', '2'),
                row(6, '2023-01-15', '2023-01-16', '2'),
                row(7, '2025-12-28'), row(8, '2025-12-29')]
        weeks, receipt = parse(rows)
        self.assertIsNone(receipt)
        self.assertEqual(len(weeks), 156)
        self.assertEqual((weeks[0].value, weeks[0].expected_count, weeks[0].valid_count), (4, 5, 4))
        self.assertEqual(dict(weeks[0].diagnostics)['cross_week_overlap_count'], 1)
        self.assertIsNone(weeks[1].value)
        self.assertEqual(dict(weeks[1].diagnostics)['cross_week_overlap_count'], 2)
        self.assertEqual(weeks[2].value, None)
        self.assertEqual(weeks[3].value, 0)
        self.assertEqual((weeks[-1].start, weeks[-1].value), (date(2025, 12, 22), 1))
        self.assertEqual(weeks[1].reason, 'temporal_coverage_below_80_percent')

    def test_all_types_and_precision_classes(self):
        rows = [row(i, '2024-01-01', '2024-01-01' if i == 1 else '2024-01-02', str(i), str((i-1)%3+1)) for i in range(1, 6)]
        weeks, _ = parse(rows)
        self.assertEqual(next(w.value for w in weeks if w.start == date(2024, 1, 1)), 5)

    def test_reject_invalid_rows(self):
        good = row(1, '2023-01-02')
        cases = [dict(good, id='0'), dict(good, id='01'), dict(good, date_start='2023-01-02'),
                 dict(good, date_end='2023-01-03 00:00:00.000'), dict(good, date_prec='6'),
                 dict(good, type_of_violence='4'), dict(good, year='2024'),
                 dict(good, date_start='2026-01-02 00:00:00.000', year='2026')]
        for invalid in cases:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                ged._parse(archive([invalid]), expected_rows=1, expected_years={2023})
        with self.assertRaises(ValueError):
            parse([good, good])
        with self.assertRaises(ValueError):
            ged._parse(archive([good]), expected_rows=2, expected_years={2023})
        with self.assertRaises(ValueError):
            ged._parse(archive([good]), expected_rows=1, expected_years={2023, 2024})
        self.assertFalse(ged.valid_schema(archive([good])))

    def test_archive_safety_and_crc(self):
        good = row(1, '2023-01-02')
        for data in (archive([good], member='../' + ged.MEMBER), archive([good], extra=True), archive([good], fields=ged.FIELDS[:-1]), b'not zip'):
            with self.subTest(size=len(data)), self.assertRaises(ValueError):
                ged._parse(data, expected_rows=1, expected_years={2023})
        original = archive([good])
        with zipfile.ZipFile(io.BytesIO(original)) as source:
            payload = source.read(ged.MEMBER)
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, 'w', zipfile.ZIP_STORED) as z:
            z.writestr(ged.MEMBER, payload)
        broken = bytearray(raw.getvalue()); offset = 30 + len(ged.MEMBER) + len(payload) - 3; broken[offset] ^= 1
        with self.assertRaises(ValueError):
            ged._parse(bytes(broken), expected_rows=1, expected_years={2023})
        with patch.object(ged, 'COMPRESSED_LIMIT', 2):
            self.assertFalse(ged.valid_schema(archive([good])))
        with patch.object(ged, 'EXPANDED_LIMIT', 2):
            with self.assertRaises(ValueError):
                ged._parse(archive([good]), expected_rows=1, expected_years={2023})

    def test_public_path_requires_qualified_count(self):
        data = archive([row(1, '2023-01-02')])
        with self.assertRaises(ValueError):
            ged.parse_weekly(data)
        with patch.object(ged, 'QUALIFIED_ROWS', 1), patch.object(ged, '_YEARS', {'2023'}):
            self.assertFalse(ged.valid_schema(data))  # All release years still required.
        full_years = archive([row(year, f'{year}-01-01') for year in range(1989, 2026)])
        with patch.object(ged, 'QUALIFIED_ROWS', 37):
            self.assertTrue(ged.valid_schema(full_years))
            weeks, receipt = ged.parse_weekly(full_years)
            self.assertIsNone(receipt)
            self.assertEqual(len(weeks), 156)
