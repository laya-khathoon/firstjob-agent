import unittest

import internship_searcher


class SummariseResultsTests(unittest.TestCase):
    def test_counts_postings_and_pages(self):
        summary = internship_searcher.summarise_results(
            {"live": [{"url": "a"}], "pages": [{}, {}], "unverified_pages": [],
             "stats": {}})
        self.assertEqual(summary, "1 live posting, 2 search pages checked.")

    def test_plural_is_used_for_several_postings(self):
        summary = internship_searcher.summarise_results(
            {"live": [{}, {}, {}], "pages": [{}], "unverified_pages": [],
             "stats": {}})
        self.assertIn("3 live postings", summary)
        self.assertIn("1 search page checked", summary)

    def test_unchecked_pages_are_named(self):
        summary = internship_searcher.summarise_results(
            {"live": [], "pages": [], "unverified_pages": [{}, {}], "stats": {}})
        self.assertIn("2 could not be checked", summary)

    def test_unverified_links_are_never_called_confirmed(self):
        summary = internship_searcher.summarise_results(
            {"live": [{}], "pages": [], "unverified_pages": [],
             "stats": {"links_unverified": True}})
        self.assertIn("not verified", summary)

    def test_nothing_found_is_said_plainly(self):
        summary = internship_searcher.summarise_results({})
        self.assertTrue(summary.startswith("No live postings"))

    def test_none_is_accepted(self):
        self.assertIn("No live postings",
                      internship_searcher.summarise_results(None))


if __name__ == "__main__":
    unittest.main()
