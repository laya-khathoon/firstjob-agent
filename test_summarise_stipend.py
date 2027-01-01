"""The summary names the best pay found, and says nothing when there is none."""
import unittest

import internship_searcher


def _results(live):
    return {"live": live, "pages": [], "unverified_pages": [], "stats": {}}


class SummariseStipendTests(unittest.TestCase):
    def test_the_best_pay_is_named(self):
        sentence = internship_searcher.summarise_results(_results(
            [{"stipend": "₹ 8,000 /month"}, {"stipend": "₹ 15,000 /month"}]))
        self.assertIn("best pay ₹15,000 a month", sentence)

    def test_unpaid_postings_add_nothing(self):
        sentence = internship_searcher.summarise_results(_results([{"stipend": "Unpaid"}]))
        self.assertNotIn("best pay", sentence)

    def test_no_live_postings_adds_nothing(self):
        sentence = internship_searcher.summarise_results(_results([]))
        self.assertNotIn("best pay", sentence)


if __name__ == "__main__":
    unittest.main()
