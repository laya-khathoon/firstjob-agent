"""Whitespace inside keywords for build_search_pages (no network)."""
import unittest

from internship_searcher import build_search_pages


class SearchPagesWhitespaceTests(unittest.TestCase):
    def _internshala_url(self, keyword):
        pages = build_search_pages([keyword])
        return [p for p in pages if p["site"] == "Internshala"][0]["url"]

    def test_repeated_spaces_become_one_dash(self):
        self.assertTrue(
            self._internshala_url("machine    learning").endswith("keywords-machine-learning/"))

    def test_tabs_and_newlines_count_as_spaces(self):
        self.assertTrue(
            self._internshala_url("data\t\nscience").endswith("keywords-data-science/"))

    def test_the_shown_keyword_is_tidied_too(self):
        pages = build_search_pages(["  web   development "])
        self.assertEqual(pages[0]["keyword"], "web development")

    def test_spacing_variants_are_one_keyword(self):
        pages = build_search_pages(["machine learning", "machine   learning"])
        self.assertEqual(len({p["keyword"] for p in pages}), 1)


if __name__ == "__main__":
    unittest.main()
