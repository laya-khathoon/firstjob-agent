import unittest
from unittest.mock import Mock, patch

import internship_searcher


def _response(status):
    return Mock(status_code=status)


class LinkWorksTests(unittest.TestCase):
    def test_head_success_is_enough(self):
        with patch.object(internship_searcher.requests, "head", return_value=_response(200)), \
             patch.object(internship_searcher.requests, "get") as get:
            self.assertTrue(internship_searcher.link_works("https://example.com"))
            get.assert_not_called()

    def test_get_is_tried_when_head_fails(self):
        with patch.object(internship_searcher.requests, "head", return_value=_response(405)), \
             patch.object(internship_searcher.requests, "get", return_value=_response(200)):
            self.assertTrue(internship_searcher.link_works("https://example.com"))

    def test_both_failing_gives_false(self):
        with patch.object(internship_searcher.requests, "head", return_value=_response(404)), \
             patch.object(internship_searcher.requests, "get", return_value=_response(404)):
            self.assertFalse(internship_searcher.link_works("https://example.com"))

    def test_network_error_gives_false(self):
        with patch.object(internship_searcher.requests, "head", side_effect=OSError("down")):
            self.assertFalse(internship_searcher.link_works("https://example.com"))
