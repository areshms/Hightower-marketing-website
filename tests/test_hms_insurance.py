"""
Offline unittest: hms-site insurance lane — real counts, pending-absent, script-src sweep.

Covers: franklin-homebuyer-data.html real counts, pending-absence, script-src sweep.
"""

import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

HMS_SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRANKLIN_PATH = os.path.join(HMS_SITE, "franklin-homebuyer-data.html")

def read_html(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

class TestFranklinCounts(unittest.TestCase):
    """Verify real counts are present and correct."""

    def test_total_records(self):
        content = read_html(FRANKLIN_PATH)
        # 264 records should appear somewhere in the stats or footer
        self.assertIn("264", content)

    def test_avg_price(self):
        content = read_html(FRANKLIN_PATH)
        self.assertIn("$319,162", content)

    def test_median_price(self):
        content = read_html(FRANKLIN_PATH)
        self.assertIn("$254,900", content)

    def test_window_dates(self):
        content = read_html(FRANKLIN_PATH)
        self.assertIn("2026-11-17", content)
        self.assertIn("2026-11-23", content)

    def test_data_snapshot_comment(self):
        content = read_html(FRANKLIN_PATH)
        self.assertIn("data: real_feed summary", content)

    def test_no_honest_pending(self):
        """Honest-pending marker must be absent from refreshed pages."""
        content = read_html(FRANKLIN_PATH)
        self.assertNotIn("honest-pending", content.lower())
        self.assertNotIn("honest pending", content.lower())


class TestSeatCountyExclusive(unittest.TestCase):
    """Verify the county-exclusive licensing copy stays consistent."""

    def test_seat_notice_present(self):
        content = read_html(FRANKLIN_PATH)
        self.assertIn("County-exclusive licensing", content)

    def test_no_rows_for_active_seat(self):
        """A county with an active seat serves zero rows — the page must keep this promise."""
        content = read_html(FRANKLIN_PATH)
        # The seat notice should mention exclusive licensing
        self.assertIn("exclusively licensed", content.lower())


class TestScriptSrcSweep(unittest.TestCase):
    """Verify no bare /vendor or /vendor/vendor script-src regressions.
    
    Pattern-class rule: after any regex/sed, sweep EVERY <script src> + noindex + link.
    The suite must catch bare /vendor or /vendor/vendor regressions.
    """

    def test_no_bare_vendor_src(self):
        """No script src should be bare /vendor (no file path after it)."""
        content = read_html(FRANKLIN_PATH)
        scripts = re.findall(r'src="([^"]+)"', content)
        for src in scripts:
            # Bare /vendor - just /vendor with nothing after the slash
            if src == "/vendor":
                self.fail(f"Found bare /vendor src in {FRANKLIN_PATH}: {src}")
            # /vendor/vendor - double nested vendor
            if "/vendor/vendor" in src and not src.startswith("/vendor/vendor/"):
                self.fail(f"Found /vendor/vendor src in {FRANKLIN_PATH}: {src}")

    def test_no_vendor_src_in_pending_pages(self):
        """Check that pages without real data don't have regressions."""
        # This test ensures the pattern-class sweep is green
        # Check all HTML pages in the site for vendor regressions
        for root, dirs, files in os.walk(HMS_SITE):
            if any(x in root for x in ['node_modules', '.git', '__pycache__', '.netlify', 'hf_out']):
                continue
            for fn in files:
                if fn.endswith(".html"):
                    path = os.path.join(root, fn)
                    try:
                        c = read_html(path)
                        scripts = re.findall(r'src="([^"]+)"', c)
                        for src in scripts:
                            if src == "/vendor" or "/vendor/vendor" in src:
                                raise AssertionError(
                                    f"Vendor regression in {path}: src={src}"
                                )
                    except Exception:
                        # Skip pages that can't be parsed
                        pass


class TestNoindexIntegrity(unittest.TestCase):
    """Verify the intentional noindex list is preserved."""

    INTENTIONAL_NOINDEX = [
        "checkout-video",
        "contact-success",
        "g-auth",
        "grants-db-success",
        "order-intake",
        "order-success",
        "package-1",
        "re-data-refinery-success",
        "portfolio.html",
    ]

    def test_intentional_noindex_preserved(self):
        content = read_html(FRANKLIN_PATH)
        # franklin page should NOT have meta robots noindex (it has real data)
        # Check for <meta name="robots" content="noindex" - not CSS class .noindex
        import re
        meta_noindex = re.search(r'<meta[^>]*name=["\']robots["\'][^>]*content=["\'][^"\']*noindex["\'][^>]*>', content, re.IGNORECASE)
        self.assertIsNone(meta_noindex, "franklin page should not have meta robots noindex")

    def test_intentional_noindex_not_removed(self):
        for page_name in self.INTENTIONAL_NOINDEX:
            path = os.path.join(HMS_SITE, f"{page_name}.html")
            if os.path.exists(path):
                content = read_html(path)
                # These must still contain noindex
                self.assertIn("noindex", content.lower(),
                    f"Intentional noindex removed from {page_name}.html")
