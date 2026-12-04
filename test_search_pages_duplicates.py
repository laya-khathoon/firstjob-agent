"""build_search_pages ignores repeated keywords (no network)."""
import unittest

from internship_searcher import build_search_pages


class SearchPagesDuplicateTests(unittest.TestCase):
    def test_same_keyword_in_other_case_is_used_once(self):
        pages = build_search_pages(["Python", "python", " PYTHON "])
        self.assertEqual({p["keyword"] for p in pages}, {"Python"})
        self.assertEqual(len([p for p in pages if p["site"] == "Internshala"]), 1)

    def test_duplicates_do_not_use_up_the_three_keyword_limit(self):
        pages = build_search_pages(["a", "A", "b", "c", "d"])
        self.assertEqual({p["keyword"] for p in pages}, {"a", "b", "c"})

    def test_first_spelling_is_kept(self):
        pages = build_search_pages(["Data Science", "data science"])
        self.assertEqual(pages[0]["keyword"], "Data Science")


if __name__ == "__main__":
    unittest.main()
