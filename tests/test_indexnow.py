"""Regression tests for spec 012 — IndexNow key file and submission payload.

No network: indexnow_submit() is never called here; the payload and key file are
checked against the built site and the sitemap.
"""

import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import build  # noqa: E402


class IndexNowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_dist = build.DIST
        build.DIST = tempfile.mkdtemp(prefix="iskeru-test-")
        build.main()
        with open(os.path.join(build.DIST, "sitemap.xml"), encoding="utf-8") as f:
            cls.sitemap_locs = re.findall(r"<loc>([^<]+)</loc>", f.read())

    @classmethod
    def tearDownClass(cls):
        build.DIST = cls._orig_dist

    def test_key_format(self):
        # IndexNow: 8-128 chars of a-z, A-Z, 0-9 and dashes.
        self.assertRegex(build.INDEXNOW_KEY, r"^[A-Za-z0-9-]{8,128}$")

    def test_key_file_served_at_root_with_exact_key(self):
        path = os.path.join(build.DIST, f"{build.INDEXNOW_KEY}.txt")
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), build.INDEXNOW_KEY)

    def test_payload_matches_sitemap(self):
        p = build.indexnow_payload()
        self.assertEqual(p["host"], "iskeru.com")
        self.assertEqual(p["key"], build.INDEXNOW_KEY)
        self.assertEqual(p["keyLocation"], f"https://iskeru.com/{build.INDEXNOW_KEY}.txt")
        self.assertEqual(p["urlList"], self.sitemap_locs)
        self.assertTrue(all(u.startswith("https://iskeru.com/") for u in p["urlList"]))
        self.assertNotIn("https://iskeru.com/404.html", p["urlList"])

    def test_key_file_not_advertised(self):
        self.assertFalse(any(build.INDEXNOW_KEY in u for u in self.sitemap_locs))


if __name__ == "__main__":
    unittest.main()
