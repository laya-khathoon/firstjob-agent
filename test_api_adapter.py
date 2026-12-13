"""The Vercel adapter's checks, without network or an API key."""

import base64
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import api.index as adapter  # noqa: E402


def test_a_payload_that_is_not_an_object_is_refused():
    with pytest.raises(ValueError, match="JSON object"):
        adapter.run_action(["search"])


def test_an_unknown_action_is_refused():
    with pytest.raises(ValueError, match="Unknown action"):
        adapter.run_action({"action": "delete"})


def test_a_short_resume_is_refused_with_advice():
    with pytest.raises(ValueError, match="at least 30 characters"):
        adapter.run_action({"action": "search", "resume": "too short"})


def test_roles_that_are_not_a_list_are_refused():
    with pytest.raises(ValueError, match="Invalid roles"):
        adapter.run_action({"action": "search", "resume": "x" * 40, "roles": "Data"})


def test_a_role_list_with_a_non_text_entry_is_refused():
    with pytest.raises(ValueError, match="Invalid roles"):
        adapter.run_action({"action": "search", "resume": "x" * 40, "roles": ["Data", 3]})


def test_a_pdf_that_is_not_base64_is_refused():
    with pytest.raises(ValueError, match="could not be read"):
        adapter.run_action({"action": "search", "pdf": "not base64!!"})


def test_a_file_that_is_not_a_pdf_is_refused():
    payload = base64.b64encode(b"hello, this is not a pdf").decode()
    with pytest.raises(ValueError, match="real PDF"):
        adapter.run_action({"action": "search", "pdf": payload})


def test_a_pdf_over_two_megabytes_is_refused():
    payload = base64.b64encode(b"%PDF-" + b"0" * 2_000_001).decode()
    with pytest.raises(ValueError, match="smaller than 2 MB"):
        adapter.run_action({"action": "search", "pdf": payload})


def test_draft_input_that_is_not_an_object_is_refused():
    with pytest.raises(ValueError, match="Invalid draft input"):
        adapter.run_action({"action": "draft", "analysis": "text", "match": {}})
