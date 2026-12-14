"""Keeping only the postings that match a place and a minimum stipend."""
import unittest

import internship_searcher

POSTINGS = [
    {"location": "Work from home", "title": "Data intern", "company": "Alpha",
     "stipend": "₹ 15,000 /month"},
    {"location": "Mumbai", "title": "Web intern", "company": "Beta",
     "stipend": "₹ 5,000 /month"},
    {"location": "Delhi", "title": "ML intern", "company": "Gamma",
     "stipend": "Unpaid"},
]


class FilterPostingsTests(unittest.TestCase):
    def test_no_filters_keeps_everything(self):
        self.assertEqual(len(internship_searcher.filter_postings(POSTINGS)), 3)

    def test_place_word_matches_the_location(self):
        kept = internship_searcher.filter_postings(POSTINGS, location="mumbai")
        self.assertEqual([p["company"] for p in kept], ["Beta"])

    def test_remote_finds_a_work_from_home_posting(self):
        for spelling in ("remote", "work from home", "WFH"):
            with self.subTest(spelling=spelling):
                kept = internship_searcher.filter_postings(POSTINGS, location=spelling)
                self.assertEqual([p["company"] for p in kept], ["Alpha"])

    def test_minimum_stipend_drops_low_and_unpaid(self):
        kept = internship_searcher.filter_postings(POSTINGS, min_stipend=6000)
        self.assertEqual([p["company"] for p in kept], ["Alpha"])

    def test_zero_minimum_keeps_unpaid_postings(self):
        self.assertEqual(len(internship_searcher.filter_postings(POSTINGS, min_stipend=0)), 3)

    def test_place_and_stipend_apply_together(self):
        self.assertEqual(
            internship_searcher.filter_postings(POSTINGS, location="delhi", min_stipend=1), [])

    def test_empty_input_is_empty(self):
        self.assertEqual(internship_searcher.filter_postings([]), [])
        self.assertEqual(internship_searcher.filter_postings(None), [])


if __name__ == "__main__":
    unittest.main()
