"""What GET tells a client about the function and its search budget."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import api.index as adapter  # noqa: E402


def test_the_status_is_ok():
    assert adapter.status_payload()["status"] == "ok"


def test_the_search_budget_is_published():
    limit = adapter.status_payload()["search_limit"]
    assert limit == {"per_window": adapter.SEARCH_LIMIT_PER_WINDOW,
                     "window_seconds": adapter.SEARCH_WINDOW_SECONDS}


def test_a_configured_key_is_reported(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    assert adapter.status_payload()["gemini_configured"] is True


def test_no_key_is_reported_as_not_configured(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert adapter.status_payload()["gemini_configured"] is False


def test_the_answer_is_json_ready():
    import json
    json.dumps(adapter.status_payload())
