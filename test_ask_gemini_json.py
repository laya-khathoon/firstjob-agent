"""Tests for tolerant JSON parsing of Gemini replies."""

import resume_parser
from resume_parser import ask_gemini_json


def _reply(monkeypatch, text):
    monkeypatch.setattr(resume_parser, "ask_gemini",
                        lambda prompt, max_output_tokens=None: text)


def test_plain_json_is_parsed(monkeypatch):
    _reply(monkeypatch, '{"level": "beginner"}')
    assert ask_gemini_json("prompt") == {"level": "beginner"}


def test_json_wrapped_in_prose_is_still_found(monkeypatch):
    _reply(monkeypatch, 'Sure, here it is: {"level": "advanced"} hope that helps')
    assert ask_gemini_json("prompt") == {"level": "advanced"}


def test_markdown_fences_are_tolerated(monkeypatch):
    _reply(monkeypatch, '```json\n{"skills": ["python"]}\n```')
    assert ask_gemini_json("prompt") == {"skills": ["python"]}


def test_a_json_array_reply_is_parsed(monkeypatch):
    _reply(monkeypatch, '[{"title": "Data Intern"}]')
    assert ask_gemini_json("prompt") == [{"title": "Data Intern"}]


def test_broken_json_returns_none(monkeypatch):
    _reply(monkeypatch, '{"level": ')
    assert ask_gemini_json("prompt") is None


def test_a_reply_without_json_returns_none(monkeypatch):
    _reply(monkeypatch, "I could not answer that.")
    assert ask_gemini_json("prompt") is None


def test_an_empty_reply_returns_none(monkeypatch):
    _reply(monkeypatch, "")
    assert ask_gemini_json("prompt") is None
