"""Tests for the live posting pass, with the network replaced by fakes."""

import internship_searcher as searcher


def _card(job_id, title="Data Intern", company="Acme"):
    return f"""
    <div class="individual_internship" data-href="/internship/detail/{job_id}">
      <a class="job-title-href" href="/internship/detail/{job_id}">{title}</a>
      <p class="company-name">{company}</p>
      <div class="row-1-item locations">Kochi</div>
      <span class="stipend">10,000</span>
      <div class="job_skill">Python</div>
    </div>
    """


def test_a_working_posting_is_kept_with_an_absolute_link(monkeypatch):
    monkeypatch.setattr(searcher, "_fetch", lambda url: _card(123))
    monkeypatch.setattr(searcher, "link_works", lambda url: True)
    result = searcher.find_live_postings(["python"])
    assert result["fetched"] == 1
    assert result["live"][0]["url"] == "https://internshala.com/internship/detail/123"
    assert result["live"][0]["company"] == "Acme"
    assert result["live"][0]["site"] == "Internshala"
    assert result["links_unverified"] is False


def test_the_same_posting_on_two_pages_is_listed_once(monkeypatch):
    monkeypatch.setattr(searcher, "_fetch", lambda url: _card(7))
    monkeypatch.setattr(searcher, "link_works", lambda url: True)
    result = searcher.find_live_postings(["python", "data"])
    assert result["fetched"] == 1


def test_a_broken_link_is_dropped(monkeypatch):
    monkeypatch.setattr(searcher, "_fetch", lambda url: _card(1) + _card(2))
    monkeypatch.setattr(searcher, "link_works", lambda url: url.endswith("/1"))
    result = searcher.find_live_postings(["python"])
    assert [p["url"] for p in result["live"]] == ["https://internshala.com/internship/detail/1"]


def test_all_links_failing_flags_them_unverified(monkeypatch):
    monkeypatch.setattr(searcher, "_fetch", lambda url: _card(5))
    monkeypatch.setattr(searcher, "link_works", lambda url: False)
    result = searcher.find_live_postings(["python"])
    assert result["links_unverified"] is True
    assert len(result["live"]) == 1


def test_max_live_caps_the_list(monkeypatch):
    monkeypatch.setattr(searcher, "_fetch", lambda url: _card(1) + _card(2) + _card(3))
    monkeypatch.setattr(searcher, "link_works", lambda url: True)
    result = searcher.find_live_postings(["python"], max_live=2)
    assert len(result["live"]) == 2


def test_an_empty_page_finds_nothing(monkeypatch):
    monkeypatch.setattr(searcher, "_fetch", lambda url: "")
    monkeypatch.setattr(searcher, "link_works", lambda url: True)
    result = searcher.find_live_postings(["python"])
    assert result["fetched"] == 0
    assert result["live"] == []
