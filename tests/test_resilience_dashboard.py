"""Offline checks for the public projection, renderer and high-rank links."""
from datetime import date
from fractions import Fraction
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import resilience_dashboard as dashboard


class Anchors(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = []
        self.targets = []
        self.by_id = {}
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and attrs["href"].startswith("#"):
            self.targets.append(attrs["href"][1:])
            if "id" in attrs:
                self.by_id[attrs["id"]] = attrs["href"][1:]


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = json.loads(dashboard.SERIES.read_bytes())
        cls.notes = dashboard.contexts(json.loads(dashboard.CONTEXT.read_bytes()))
        cls.html = dashboard.SAMPLE.read_text(encoding="utf-8")

    def test_reproducible_public_page(self):
        dashboard.rebuild(check=True)
        self.assertEqual(len(self.series), 49)
        for week, row in self.series.items():
            self.assertEqual(set(row), set(dashboard.PUBLIC))
            self.assertEqual(date.fromisoformat(week).weekday(), 0)
            total = sum(Fraction(item["rank"]) for item in row.values())
            bounds = f"{float(total/6):.1f}–{float((total+300)/6):.1f}"
            line = next(s for s in self.html.splitlines() if s.startswith(f'<tr id="week-{week}"'))
            self.assertIn(f"<td>{bounds}</td>", line)
            for key, item in row.items():
                allowed = {"rank", "observed"}
                if key == "CYB-01" and Fraction(item["rank"]) >= 90:
                    allowed.add("vendors")
                self.assertEqual(set(item), allowed)

    def test_unique_links_and_return_paths(self):
        page = Anchors(self.html)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertFalse(set(page.targets) - set(page.ids))
        expected = set()
        geo = set()
        for week, row in self.series.items():
            for key, item in row.items():
                if Fraction(item["rank"]) >= 90:
                    tag = f'{week}-{dashboard.LABEL[key].lower()}'
                    expected.add("note-" + tag)
                    self.assertEqual(page.by_id["cell-" + tag], "note-" + tag)
                    self.assertIn(f'href="#cell-{tag}"', self.html)
                    if key == "GEO-GPR-01":
                        geo.add(week)
        self.assertEqual(expected, {x for x in page.ids if x.startswith("note-")})
        self.assertEqual(len(expected), 41)
        self.assertEqual(geo, set(self.notes))
        self.assertEqual(len([x for x in expected if "2026-03-16" in x]), 3)

    def test_exact_threshold_and_peak(self):
        week = "2026-01-05"
        item = dict(rank="8999/100", observed="1")
        row = dict(zip(dashboard.PUBLIC, [None, item, dict(rank="90", observed="123")]))
        html, notes, _ = dashboard.weekly({week: row}, {})
        self.assertEqual(len(notes), 1)
        self.assertIn("seven-day mean", notes[0])
        self.assertIn("123.0", notes[0])
        self.assertEqual(html.count('href="#note-2026-01-05-geo"'), 2)
        self.assertIn("<td>NA</td>", html)

    def test_projection_excludes_hidden_inputs(self):
        week = "2026-03-16"
        data = dict(raw=1, percentile=90, evidence="private")
        components = {key: data if key in dashboard.PUBLIC else {"raw": "private"} for key in dashboard.DOMAINS}
        r = dict(week=week, components=components, value="private", flags=["private"])
        entry = dict(dateAdded="2026-03-22", vendorProject="<quoted>")
        result = dashboard.project([r], [entry])
        self.assertNotIn("private", json.dumps(result))
        html, notes, _ = dashboard.weekly(result, self.notes)
        self.assertIn("45.0–95.0", html)
        self.assertIn("&lt;quoted&gt;", notes[0])
        self.assertNotIn("<quoted>", notes[0])
        with self.assertRaises(ValueError):
            dashboard.project([r], [dict(entry, dateAdded="2026-03-23")])

    def test_context_scope_and_escaping(self):
        note = dict(date="2026-03-22", text="<unsafe>", source="A & B", url="https://example.org/")
        notes = dashboard.contexts([note])
        self.assertEqual(list(notes), ["2026-03-16"])
        result = dashboard.explanation("GEO-GPR-01", "2026-03-16", dict(observed="1"), notes)
        self.assertIn("&lt;unsafe&gt;", result)
        self.assertIn("A &amp; B", result)
        with self.assertRaises(ValueError):
            dashboard.contexts([note, note])
        with self.assertRaises(ValueError):
            dashboard.contexts([dict(note, url="javascript:alert(1)")])
