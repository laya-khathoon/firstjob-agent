"""The page is one HTML file; these tests guard its shell."""
from pathlib import Path

PAGE = (Path(__file__).resolve().parent / "public" / "index.html").read_text(encoding="utf-8")


def test_the_page_calls_the_adapter_it_ships_with():
    assert "/api/index" in PAGE


def test_status_messages_are_announced():
    assert 'role="status"' in PAGE
    assert 'aria-live="polite"' in PAGE


def test_only_the_known_boards_are_linked():
    for host in ("internshala.com", "unstop.com", "internship.aicte-india.org"):
        assert host in PAGE
    assert "u.protocol==='https:'" in PAGE


def test_the_resume_box_is_capped():
    assert 'maxlength="12000"' in PAGE


def test_a_rate_limited_answer_says_how_long_to_wait():
    assert "d.retry_after" in PAGE
    assert "Try again in about" in PAGE


def test_the_reduced_motion_preference_is_honoured():
    assert "prefers-reduced-motion:reduce" in PAGE


def test_the_page_says_nothing_is_submitted_to_employers():
    assert "Nothing is submitted to employers" in PAGE
