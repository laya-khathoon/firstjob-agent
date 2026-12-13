"""bounded_gemini's model fallback, with requests.post replaced by a fake."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import api.index as adapter  # noqa: E402


class FakeResponse:
    def __init__(self, status_code, payload=None):
        self.status_code = status_code
        self._payload = payload or {}
        self.ok = 200 <= status_code < 300

    def json(self):
        return self._payload


def reply(text):
    return FakeResponse(200, {"candidates": [{"content": {"parts": [{"text": text}]}}]})


def test_no_api_key_returns_none(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert adapter.bounded_gemini("hello") is None


def test_a_working_first_model_is_used(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        return reply("the answer")

    monkeypatch.setattr(adapter.requests, "post", fake_post)
    assert adapter.bounded_gemini("hello") == "the answer"
    assert len(calls) == 1
    assert "gemini-2.5-flash-lite" in calls[0]


def test_a_rate_limited_first_model_falls_through_to_the_next(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        if "flash-lite" in url:
            return FakeResponse(429, {"error": "quota"})
        return reply("from the second model")

    monkeypatch.setattr(adapter.requests, "post", fake_post)
    assert adapter.bounded_gemini("hello") == "from the second model"
    assert len(calls) == 2


def test_a_rejected_key_stops_instead_of_trying_again(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "bad-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        return FakeResponse(403, {"error": "forbidden"})

    monkeypatch.setattr(adapter.requests, "post", fake_post)
    assert adapter.bounded_gemini("hello") is None
    assert len(calls) == 1


def test_a_named_model_is_the_only_one_tried(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-pro")
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        return FakeResponse(500, {})

    monkeypatch.setattr(adapter.requests, "post", fake_post)
    assert adapter.bounded_gemini("hello") is None
    assert len(calls) == 1
    assert "gemini-2.5-pro" in calls[0]


def test_a_connection_error_is_swallowed(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    def fake_post(url, **kwargs):
        raise adapter.requests.RequestException("no network")

    monkeypatch.setattr(adapter.requests, "post", fake_post)
    assert adapter.bounded_gemini("hello") is None
