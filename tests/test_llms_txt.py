"""Regression tests for /llms.txt (spec 010): generated from the site data, plain text,
states the name aliases and links every press item, product, post and page."""

import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import build  # noqa: E402


class LlmsTxtTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_dist = build.DIST
        build.DIST = tempfile.mkdtemp(prefix="iskeru-test-")
        build.main()
        with open(os.path.join(build.DIST, "llms.txt"), encoding="utf-8") as f:
            cls.txt = f.read()

    @classmethod
    def tearDownClass(cls):
        build.DIST = cls._orig_dist

    def test_llmstxt_shape(self):
        lines = self.txt.splitlines()
        self.assertTrue(lines[0].startswith("# "))
        self.assertTrue(any(l.startswith("> ") for l in lines[:4]))

    def test_states_names(self):
        for name in build.PERSON_ALT_NAMES + [build.PERSON_NAME]:
            self.assertIn(name, self.txt)

    def test_links_everything(self):
        for x in build.PRESS:
            self.assertIn(f"]({x['url']})", self.txt)
        for post in build.POSTS:
            self.assertIn(build.SITE + build.ROUTES[post["key"]]["en"], self.txt)
        for key in ("about", "fractional_cto", "custom_dev", "products"):
            for lang in build.LANGS:
                self.assertIn(build.SITE + build.ROUTES[key][lang], self.txt)

    def test_plain_text_no_html_and_no_empty_links(self):
        self.assertNotRegex(self.txt, r"<[a-zA-Z/][^>]*>")
        self.assertNotIn("&amp;", self.txt)
        self.assertNotIn("]()", self.txt)
        self.assertNotIn("\u2011", self.txt)


if __name__ == "__main__":
    unittest.main()
