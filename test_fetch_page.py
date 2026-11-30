import unittest
from unittest.mock import Mock, patch

import internship_searcher


class FetchPageTests(unittest.TestCase):
    def test_good_response_returns_text(self):
        reply = Mock(status_code=200, text="<html>ok</html>")
        with patch.object(internship_searcher.requests, "get", return_value=reply):
            self.assertEqual(internship_searcher._fetch("https://example.com"), "<html>ok</html>")

    def test_error_status_returns_none(self):
        reply = Mock(status_code=500, text="oops")
        with patch.object(internship_searcher.requests, "get", return_value=reply):
            self.assertIsNone(internship_searcher._fetch("https://example.com"))

    def test_network_error_returns_none(self):
        with patch.object(internship_searcher.requests, "get", side_effect=OSError("down")):
            self.assertIsNone(internship_searcher._fetch("https://example.com"))
