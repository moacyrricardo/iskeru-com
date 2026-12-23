"""Regression tests for spec 010 — name disambiguation + "Press & talks" on /about/.

The site brands the person as "Moacyr Ricardo", but older third-party sources cite
"Moacyr Pereira". The about page must state the full name, list the mentions, and
emit the aliases + subjectOf in the Person JSON-LD so the names resolve to one entity.
"""

import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import build  # noqa: E402

LD_RE = re.compile(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', re.DOTALL)


def person(html_text):
    graph = json.loads(LD_RE.search(html_text).group(1))["@graph"]
    return next(n for n in graph if n["@type"] == "Person")


class NameDisambiguationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_dist = build.DIST
        build.DIST = tempfile.mkdtemp(prefix="iskeru-test-")
        build.main()

        def read(*parts):
            with open(os.path.join(build.DIST, *parts), encoding="utf-8") as f:
                return f.read()
        cls.en, cls.pt = read("about", "index.html"), read("pt", "sobre", "index.html")
        cls.home = read("index.html")

    @classmethod
    def tearDownClass(cls):
        build.DIST = cls._orig_dist

    def test_full_name_and_aliases_visible_in_both_languages(self):
        for page in (self.en, self.pt):
            self.assertIn('id="press"', page)
            for name in ("Moacyr Ricardo Pereira Neto", "Moacyr Pereira", "Moacyr Ricardo"):
                self.assertIn(name, page)

    def test_every_mention_is_linked_with_quote_or_blurb(self):
        for lang, page in (("en", self.en), ("pt", self.pt)):
            for x in build.PRESS:
                self.assertIn(f'href="{x["url"]}"', page)
                if x.get("quote"):
                    self.assertIn(f'“{x["quote"]}”', page)  # verbatim, both languages
                else:
                    self.assertIn(x["blurb"][lang], page)

    def test_full_name_appears_in_footer_and_privacy(self):
        self.assertIn("iskeru · Moacyr Ricardo Pereira Neto", self.home)
        for path in (("privacy", "index.html"), ("pt", "privacidade", "index.html")):
            with open(os.path.join(build.DIST, *path), encoding="utf-8") as f:
                self.assertIn("Moacyr Ricardo Pereira Neto.", f.read())

    def test_logo_falls_back_to_wordmark(self):
        x = dict(build.PRESS[0], slug="no-such-logo")
        self.assertIn('class="press-wordmark"', build.press_logo(x))

    def test_person_ld_has_aliases_everywhere(self):
        for page in (self.en, self.pt, self.home):
            p = person(page)
            self.assertEqual(p["name"], "Moacyr Ricardo")
            self.assertIn("Moacyr Pereira", p["alternateName"])
            self.assertIn("Moacyr Pereira Neto", p["alternateName"])
            self.assertIn("Moacyr Ricardo Pereira Neto", p["alternateName"])
            self.assertEqual(p["familyName"], "Pereira Neto")

    def test_subject_of_only_on_about_and_matches_press(self):
        for page in (self.en, self.pt):
            urls = [w["url"] for w in person(page)["subjectOf"]]
            self.assertEqual(urls, [x["url"] for x in build.PRESS])
        self.assertNotIn("subjectOf", person(self.home))

    def test_video_objects_meet_google_requirements(self):
        # Search Console: uploadDate + thumbnailUrl are critical; description and
        # contentUrl/embedUrl are recommended.
        for page in (self.en, self.pt):
            videos = [w for w in person(page)["subjectOf"] if w["@type"] == "VideoObject"]
            self.assertTrue(videos)
            for v in videos:
                for field in ("name", "uploadDate", "thumbnailUrl", "description"):
                    self.assertTrue(v.get(field), field)
                self.assertTrue(v.get("embedUrl") or v.get("contentUrl"))
                self.assertRegex(v["uploadDate"], r"^\d{4}-\d{2}-\d{2}T")

    def test_book_cites_page_30(self):
        book = next(x for x in build.PRESS if x["type"] == "Book")
        self.assertEqual(book["cited_as"], "Moacyr Pereira Neto")
        self.assertIn("Moacyr Pereira Neto, aluno da Unicamp", book["quote"])
        self.assertIn("p. 30", self.en)
        self.assertIn("p. 30", self.pt)


if __name__ == "__main__":
    unittest.main()
