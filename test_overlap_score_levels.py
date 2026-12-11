"""Tests for the local fit score, including the level adjustments."""

from resume_parser import _overlap_score


def test_no_shared_skill_gives_the_floor_score():
    assert _overlap_score(["python"], "a role about gardening") == 25


def test_each_shared_skill_adds_fifteen_points():
    assert _overlap_score(["python"], "we use python daily") == 45
    assert _overlap_score(["python", "sql"], "python and sql") == 60


def test_the_score_is_capped_at_ninety_five():
    skills = ["python", "sql", "excel", "git", "docker", "linux", "aws"]
    assert _overlap_score(skills, " ".join(skills)) == 95


def test_an_entry_level_posting_suits_a_beginner():
    assert _overlap_score(["python"], "python internship for freshers", "beginner") == 55


def test_a_senior_posting_costs_a_beginner_points():
    assert _overlap_score(["python"], "python senior engineer", "beginner") == 30


def test_a_senior_posting_helps_an_advanced_student():
    assert _overlap_score(["python"], "python senior engineer", "advanced") == 50


def test_level_words_are_ignored_for_other_levels():
    assert _overlap_score(["python"], "python internship", "intermediate") == 45
