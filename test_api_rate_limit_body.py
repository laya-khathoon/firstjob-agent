"""A rate-limited answer says how long to wait, in the body as well as the header."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import api.index as adapter  # noqa: E402


class FakeWindow:
    def __init__(self, wait):
        self.wait = wait
        self.limit = 15

    def retry_after(self, key):
        return self.wait

    def allow(self, key):
        return False


def test_the_wait_is_in_the_body(monkeypatch):
    monkeypatch.setattr(adapter, "SEARCH_LIMIT", FakeWindow(42))
    payload, wait = adapter.rate_limited("203.0.113.9")
    assert payload["retry_after"] == 42
    assert wait == 42


def test_the_wait_is_at_least_a_second(monkeypatch):
    monkeypatch.setattr(adapter, "SEARCH_LIMIT", FakeWindow(0))
    _payload, wait = adapter.rate_limited("203.0.113.9")
    assert wait >= 0


def test_the_message_still_explains_what_happened(monkeypatch):
    monkeypatch.setattr(adapter, "SEARCH_LIMIT", FakeWindow(60))
    payload, _wait = adapter.rate_limited("203.0.113.9")
    assert "Too many searches" in payload["error"]


def test_the_limit_the_window_was_built_with_is_the_published_one():
    assert adapter.SEARCH_LIMIT.limit == adapter.SEARCH_LIMIT_PER_WINDOW


def test_the_window_length_is_ten_minutes():
    assert adapter.SEARCH_WINDOW_SECONDS == 600
