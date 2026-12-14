"""Reading a monthly stipend out of the board's own text."""
import unittest

import internship_searcher


class StipendAmountTests(unittest.TestCase):
    def test_plain_monthly_amount(self):
        self.assertEqual(internship_searcher.stipend_amount("₹ 15,000 /month"), 15000)

    def test_a_range_keeps_the_lower_end(self):
        self.assertEqual(internship_searcher.stipend_amount("₹ 8,000 - 10,000 /month"), 8000)

    def test_thousands_shortcut(self):
        self.assertEqual(internship_searcher.stipend_amount("₹ 5k /month"), 5000)

    def test_unpaid_is_zero_not_missing(self):
        self.assertEqual(internship_searcher.stipend_amount("Unpaid"), 0)

    def test_unreadable_text_is_none(self):
        self.assertIsNone(internship_searcher.stipend_amount("negotiable"))
        self.assertIsNone(internship_searcher.stipend_amount(""))
        self.assertIsNone(internship_searcher.stipend_amount(None))


if __name__ == "__main__":
    unittest.main()
