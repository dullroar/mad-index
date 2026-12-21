"""Offline Daily Pulse regression. Run with Playwright and Chromium via python -m tests.browser_daily."""

from datetime import datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from playwright.sync_api import expect, sync_playwright

from scripts import dashboard


class PulseBrowser(unittest.TestCase):
    def test_monday_rollover_and_weekly_fallback(self):
        # A Friday catalog covers Thursday. The following Monday has no daily rows.
        catalog = json.dumps(dict(
            title="Catalog", catalogVersion="1", dateReleased="2026-12-18T18:00:00Z",
            count=1, vulnerabilities=[dict(cveID="CVE-2026-1234", dateAdded="2026-12-17")],
        )).encode()
        now = datetime.fromisoformat("2026-12-21T13:30:00Z")
        rows = dashboard.daily.catalog_days(catalog, now, [])
        outputs = dashboard.build()
        weekly = json.loads(outputs["latest.json"])["weekly"]
        with TemporaryDirectory() as folder, sync_playwright() as engine:
            path = Path(folder) / "index.html"
            browser = engine.chromium.launch()
            for width in (360, 1360):
                page = browser.new_page(viewport=dict(width=width, height=900))
                page.route("https://**/*", lambda route: route.abort())
                page.add_init_script("Date.now = () => Date.parse('2026-12-21T14:00:00Z')")
                page.set_default_timeout(3000)
                path.write_bytes(outputs["index.html"])
                page.goto(path.as_uri())
                table = page.locator("main table.brief")
                expected = table.inner_text()
                self.assertEqual(table.locator("tbody tr").count(), 7)
                for history in ([], rows, rows[:-1]):
                    with self.subTest(width=width, days=len(history)):
                        path.write_bytes(dashboard.build(daily_rows=history)["index.html"])
                        page.goto(path.as_uri() + "#daily/2026-10-26/LOG")
                        page.reload()
                        self.assertEqual(table.inner_text(), expected)
                        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                        main = page.locator("main").inner_text()
                        self.assertNotIn("Unavailable", main)
                        if history:
                            card = page.locator("main section.note").inner_text()
                            self.assertIn(history[-1]["through"], card)
                            self.assertIn(str(history[-1]["value"]) + " catalog addition", card)
                            self.assertIn("Expired", card)
                            self.assertIn(history[-1]["credit"], card)
                            self.assertIn(history[-1]["license"], card)
                            self.assertIn("2026-12-21 gap", page.locator(".bars").get_attribute("aria-label"))
                            picker = page.locator("#pulseDay")
                            expect(picker).to_have_value(history[-1]["through"])
                            page.locator("#dayBack").click()
                            page.wait_for_url(path.as_uri() + "#daily/" + history[-2]["through"])
                            expect(page.locator("main section.note")).to_contain_text("0 catalog additions")
                            page.locator("#dayForward").click()
                            page.wait_for_url(path.as_uri() + "#daily/" + history[-1]["through"])
                            expect(picker).to_have_value(history[-1]["through"])
                            picker.fill("2026-12-21")
                            page.wait_for_url(path.as_uri() + "#daily/2026-12-21")
                            expect(page.locator("main")).to_contain_text("No daily observation for 2026-12-21")
                            self.assertEqual(table.inner_text(), expected)
                            page.locator("main a.button[href='#daily']").click()
                            page.wait_for_url(path.as_uri() + "#daily")
                            expect(picker).to_have_value(history[-1]["through"])
                        else:
                            self.assertIn("no daily observations", main)
                        page.locator("main .hero a[href^='#brief/']").click()
                        page.wait_for_url(path.as_uri() + "#brief/" + weekly["d"] + "/CYB")
                        expect(page.locator("#pulseDay")).to_have_count(0)
                        self.assertEqual(table.inner_text(), expected)
                page.close()
            browser.close()


if __name__ == "__main__":
    unittest.main()
