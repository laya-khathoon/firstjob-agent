"""Ordering postings best fit first."""
import unittest

import internship_searcher


class SortByFitTests(unittest.TestCase):
    def test_highest_score_comes_first(self):
        postings = [{"fit_score": 40}, {"fit_score": 90}, {"fit_score": 65}]
        self.assertEqual([p["fit_score"] for p in internship_searcher.sort_by_fit(postings)],
                         [90, 65, 40])

    def test_a_missing_score_sorts_last(self):
        postings = [{"title": "no score"}, {"fit_score": 10}]
        self.assertEqual([p.get("title") for p in internship_searcher.sort_by_fit(postings)],
                         [None, "no score"])

    def test_a_none_score_sorts_last_instead_of_raising(self):
        postings = [{"fit_score": None}, {"fit_score": 5}]
        self.assertEqual([p["fit_score"] for p in internship_searcher.sort_by_fit(postings)],
                         [5, None])

    def test_a_string_score_is_ignored_rather_than_crashing(self):
        postings = [{"fit_score": "high"}, {"fit_score": 3}]
        self.assertEqual([p["fit_score"] for p in internship_searcher.sort_by_fit(postings)],
                         [3, "high"])

    def test_ties_keep_the_order_they_came_in(self):
        postings = [{"id": 1, "fit_score": 50}, {"id": 2, "fit_score": 50}]
        self.assertEqual([p["id"] for p in internship_searcher.sort_by_fit(postings)], [1, 2])

    def test_an_empty_list_stays_empty(self):
        self.assertEqual(internship_searcher.sort_by_fit([]), [])

    def test_none_is_treated_as_nothing_to_sort(self):
        self.assertEqual(internship_searcher.sort_by_fit(None), [])


if __name__ == "__main__":
    unittest.main()
