"""Ordering postings by what they pay."""
import unittest

import internship_searcher


class SortByStipendTests(unittest.TestCase):
    def test_best_paid_comes_first(self):
        postings = [{"stipend": "₹ 8,000 /month"}, {"stipend": "₹ 15,000 /month"}]
        self.assertEqual([p["stipend"] for p in internship_searcher.sort_by_stipend(postings)],
                         ["₹ 15,000 /month", "₹ 8,000 /month"])

    def test_unpaid_comes_last(self):
        postings = [{"stipend": "Unpaid"}, {"stipend": "₹ 5k"}]
        self.assertEqual(internship_searcher.sort_by_stipend(postings)[0]["stipend"], "₹ 5k")

    def test_an_unreadable_stipend_sits_at_the_end(self):
        postings = [{"stipend": "as discussed"}, {"stipend": "₹ 6,000 /month"}]
        self.assertEqual(internship_searcher.sort_by_stipend(postings)[0]["stipend"],
                         "₹ 6,000 /month")

    def test_a_range_sorts_by_its_lower_end(self):
        postings = [{"stipend": "₹ 10,000 - 20,000 /month"}, {"stipend": "₹ 12,000 /month"}]
        self.assertEqual(internship_searcher.sort_by_stipend(postings)[0]["stipend"],
                         "₹ 12,000 /month")

    def test_equal_pay_keeps_the_order_it_arrived_in(self):
        postings = [{"id": 1, "stipend": "₹ 5,000"}, {"id": 2, "stipend": "₹ 5,000"}]
        self.assertEqual([p["id"] for p in internship_searcher.sort_by_stipend(postings)], [1, 2])

    def test_empty_and_missing_lists(self):
        self.assertEqual(internship_searcher.sort_by_stipend([]), [])
        self.assertEqual(internship_searcher.sort_by_stipend(None), [])


if __name__ == "__main__":
    unittest.main()
