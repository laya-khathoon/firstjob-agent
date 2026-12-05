"""Very long keywords are shortened before they go into search links."""
from internship_searcher import MAX_KEYWORD_CHARS, build_search_pages


def test_long_keyword_is_cut_to_the_cap():
    pages = build_search_pages(["python " * 40])
    assert pages
    assert all(len(p["keyword"]) <= MAX_KEYWORD_CHARS for p in pages)


def test_short_keyword_is_unchanged():
    pages = build_search_pages(["data science"])
    assert pages[0]["keyword"] == "data science"


def test_cut_keyword_has_no_trailing_space():
    pages = build_search_pages(["a" * (MAX_KEYWORD_CHARS - 1) + " tail"])
    assert pages[0]["keyword"] == "a" * (MAX_KEYWORD_CHARS - 1)


def test_long_keywords_that_match_after_the_cut_are_not_repeated():
    pages = build_search_pages(["x" * 80, "x" * 90])
    internshala = [p for p in pages if p["site"] == "Internshala"]
    assert len(internshala) == 1
