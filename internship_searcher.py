"""Internship search for FirstJob Agent. Real links only, never invented.

Two kinds of results:
- "live": real postings extracted just now from a site's own search page
  (currently Internshala, which serves its listings in the HTML).
- "pages": the site's own live search page for the student's keywords, so the
  student can browse current openings even when a page cannot be parsed
  (Unstop blocks bots; the AICTE portal renders with JavaScript).

Every link is checked to respond before it is shown.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.9",
}
TIMEOUT = 6
LINK_TIMEOUT = 5
MAX_LIVE = 10
MAX_LINK_CHECKS = 14
MAX_KEYWORD_CHARS = 60

AICTE_URL = "https://internship.aicte-india.org/internships"


def build_search_pages(keywords):
    """Real search-page URLs on each board for the student's top keywords."""
    kws = []
    seen = set()
    for keyword in keywords or []:
        # Runs of spaces or tabs inside a keyword would become "---" in a URL.
        keyword = " ".join(keyword.split()) if keyword else ""
        # A very long keyword would make a huge search URL; keep the start.
        keyword = keyword[:MAX_KEYWORD_CHARS].strip()
        # The same keyword in another case would give duplicate links.
        if keyword and keyword.lower() not in seen:
            seen.add(keyword.lower())
            kws.append(keyword)
    kws = kws[:3]
    pages = []
    for kw in kws:
        slug = quote(kw.lower().replace(" ", "-"))
        pages.append({"site": "Internshala", "keyword": kw,
                      "url": f"https://internshala.com/internships/keywords-{slug}/"})
        pages.append({"site": "Unstop", "keyword": kw,
                      "url": f"https://unstop.com/internships?searchTerm={quote(kw)}"})
    if kws:
        pages.append({"site": "AICTE National Internship Portal",
                      "keyword": kws[0], "url": AICTE_URL})
    return pages


def link_works(url):
    """True if the URL responds without an error (HEAD first, GET fallback)."""
    try:
        r = requests.head(url, headers=HEADERS, timeout=LINK_TIMEOUT, allow_redirects=True)
        if r.status_code < 400:
            return True
        r = requests.get(url, headers=HEADERS, timeout=LINK_TIMEOUT, stream=True)
        r.close()
        return r.status_code < 400
    except Exception:
        return False


def _fetch(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code < 400:
            return r.text
    except Exception:
        pass
    return None


def _parse_internshala(html, keyword):
    """Pull real postings out of an Internshala search page."""
    soup = BeautifulSoup(html, "lxml")
    postings = []
    seen = set()
    for card in soup.select("div.individual_internship[data-href]"):
        link = card.select_one("a.job-title-href")
        href = link.get("href") if link else card.get("data-href", "")
        if not href:
            continue
        if href.startswith("/"):
            href = "https://internshala.com" + href
        if href in seen:
            continue
        seen.add(href)
        company_el = card.select_one("p.company-name")
        location_el = card.select_one("div.row-1-item.locations")
        stipend_el = card.select_one("span.stipend")
        postings.append({
            "title": link.get_text(strip=True) if link else keyword,
            "company": company_el.get_text(strip=True) if company_el else "",
            "location": location_el.get_text(" ", strip=True) if location_el else "",
            "stipend": stipend_el.get_text(strip=True) if stipend_el else "",
            "skills": [s.get_text(strip=True) for s in card.select("div.job_skill")],
            "url": href,
            "site": "Internshala",
            "keyword": keyword,
        })
    return postings


def find_live_postings(keywords, progress=None, max_live=MAX_LIVE,
                       max_checks=MAX_LINK_CHECKS):
    """Phase 1: fetch and link-check real postings for the keywords.

    max_live / max_checks can shrink the pass for quick resume-tuned searches.
    Returns {"live": [...], "pages": <all board pages for phase 2>,
             "fetched": n, "checked": n, "links_unverified": bool}.
    Never raises; network failures just shrink the list.
    """
    pages = build_search_pages(keywords)

    internshala = [p for p in pages if p["site"] == "Internshala"]

    # Fetch the Internshala search pages in parallel.
    if progress:
        progress("Fetching live internships from Internshala...")
    with ThreadPoolExecutor(max_workers=3) as pool:
        htmls = list(pool.map(_fetch, [p["url"] for p in internshala]))
    found = []
    for page, html in zip(internshala, htmls):
        if not html:
            continue
        found.extend(_parse_internshala(html, page["keyword"]))
    # Two keywords can find the same posting, and the board writes the same
    # link with and without a query string. One posting, one card.
    postings = dedupe_postings(found)

    # Check posting links in parallel and keep the first MAX_LIVE working ones.
    if progress:
        progress("Checking posting links...")
    candidates = postings[:max_checks]
    with ThreadPoolExecutor(max_workers=8) as pool:
        checks = list(pool.map(link_works, [p["url"] for p in candidates]))
    live = []
    for posting, ok in zip(candidates, checks):
        if ok and len(live) < max_live:
            live.append(posting)

    # If postings were fetched but every link check failed, the checks are
    # being blocked from this network, not the links. These links came from
    # the site's own search page just now, so show them flagged unverified.
    links_unverified = False
    if not live and candidates:
        live = candidates[:max_live]
        links_unverified = True

    return {"live": live, "pages": pages, "fetched": len(postings),
            "checked": len(candidates), "links_unverified": links_unverified}


def check_board_pages(pages, progress=None):
    """Phase 2: check the board search pages in parallel.

    Returns (working_pages, unverified_pages). Never raises.
    """
    if progress:
        progress("Checking internship boards...")
    with ThreadPoolExecutor(max_workers=7) as pool:
        page_checks = list(pool.map(link_works, [p["url"] for p in pages]))
    working_pages = [p for p, ok in zip(pages, page_checks) if ok]
    unverified_pages = [p for p, ok in zip(pages, page_checks) if not ok]
    return working_pages, unverified_pages


def search_internships(keywords, progress=None):
    """Fetch live postings and verified search pages for the given keywords.

    Returns {"keywords": [...], "live": [...], "pages": [...]}.
    Never raises; network failures just shrink the lists.
    """
    part = find_live_postings(keywords, progress)
    pages = part["pages"]
    working_pages, unverified_pages = check_board_pages(pages, progress)

    stats = {"fetched": part["fetched"], "postings_checked": part["checked"],
             "live_ok": 0 if part["links_unverified"] else len(part["live"]),
             "boards_ok": len(working_pages), "boards_total": len(pages),
             "links_unverified": part["links_unverified"]}
    return {"keywords": [p["keyword"] for p in pages], "live": part["live"],
            "pages": working_pages, "unverified_pages": unverified_pages,
            "stats": stats}

_MONEY = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(k?)", re.IGNORECASE)


def stipend_amount(stipend):
    """Read the monthly pay in rupees from a board's stipend text.

    Internshala writes "₹ 15,000 /month", "₹ 8,000 - 10,000 /month", "₹ 5k"
    or "Unpaid". A range keeps its lower end, so the number never overstates
    what a posting pays. Anything unrecognisable returns None rather than a
    guess.
    """
    if not isinstance(stipend, str) or not stipend.strip():
        return None
    text = stipend.strip()
    if text.lower().startswith("unpaid"):
        return 0
    match = _MONEY.search(text)
    if not match:
        return None
    amount = float(match.group(1).replace(",", ""))
    if match.group(2):
        amount *= 1000
    return int(round(amount))


def _place_word(text):
    """Lowercase a place phrase and fold the usual work-from-home spellings together."""
    words = (text or "").strip().lower()
    for spelling in ("work from home", "work-from-home", "wfh", "remote"):
        words = words.replace(spelling, "remote")
    return words


def filter_postings(postings, location=None, min_stipend=None):
    """Keep the postings that match a place word and pay at least a minimum.

    location is matched against the posting's location, title and company, so
    "remote" finds a work-from-home listing too. A posting whose stipend cannot
    be read is dropped when a minimum is asked for, because it cannot be shown
    to meet it.
    """
    kept = []
    place = _place_word(location)
    for posting in postings or []:
        if place:
            haystack = _place_word(" ".join(
                str(posting.get(field, "")) for field in ("location", "title", "company")
            ))
            if place not in haystack:
                continue
        if min_stipend is not None:
            amount = stipend_amount(posting.get("stipend"))
            if amount is None or amount < min_stipend:
                continue
        kept.append(posting)
    return kept


def summarise_results(results):
    """One plain sentence about what a search found, for the page and the log.

    Reads the dict search_internships returns. It counts what is there and
    says plainly when a link check was blocked, so the student never reads an
    unverified link as a confirmed one.
    """
    results = results or {}
    live = results.get("live") or []
    pages = results.get("pages") or []
    unverified = results.get("unverified_pages") or []
    stats = results.get("stats") or {}

    parts = [f"{len(live)} live posting{'s' if len(live) != 1 else ''}"]
    best_pay = max((stipend_amount(posting.get("stipend")) or 0) for posting in live) if live else 0
    if best_pay:
        parts.append(f"best pay ₹{best_pay:,} a month")
    parts.append(f"{len(pages)} search page{'s' if len(pages) != 1 else ''} checked")

    if unverified:
        parts.append(f"{len(unverified)} could not be checked")
    if stats.get("links_unverified"):
        parts.append("posting links shown but not verified from this network")
    if not live and not pages and not unverified:
        return "No live postings or search pages came back. Try again in a moment."
    return ", ".join(parts) + "."


def sort_by_fit(postings):
    """Order postings best fit first, tolerating a missing or odd score.

    The fit score is an estimate written by `score_fit`; a posting that never
    reached it, or that carries a string instead of a number, sorts last
    instead of raising. The order of equally scored postings is kept, so the
    source's own ranking still shows through ties.
    """
    def score(posting):
        value = posting.get("fit_score")
        return value if isinstance(value, (int, float)) else 0

    return sorted(postings or [], key=lambda posting: -score(posting))


def _link_key(url):
    """Return a comparable form of a posting link.

    The same internship is often found by two keywords, and the board can
    write its link with or without a scheme, a `www.`, a query string or a
    trailing slash. Folding those away gives one key for one posting.
    """
    text = str(url or "").strip().lower()
    if not text:
        return ""
    for prefix in ("https://", "http://"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    if text.startswith("www."):
        text = text[4:]
    text = text.split("#", 1)[0]
    text = text.split("?", 1)[0]
    return text.rstrip("/")


def dedupe_postings(postings):
    """Keep one posting per link, in the order they were found.

    A search runs several keywords, and the same internship can come back
    more than once. The first copy is kept because the earlier keyword is the
    one the visitor asked for first. A live posting carries its address as
    `url` and a board card as `link`, so both are read. A posting with no
    readable link is kept as it is: two postings without a link cannot be
    shown to be the same one.
    """
    seen = set()
    kept = []
    for posting in postings or []:
        link = None
        if isinstance(posting, dict):
            link = posting.get("link") or posting.get("url")
        key = _link_key(link)
        if key:
            if key in seen:
                continue
            seen.add(key)
        kept.append(posting)
    return kept


def sort_by_stipend(postings):
    """Order postings by monthly pay, best paid first.

    The pay comes from `stipend_amount`, so a range sorts by its lower end and
    "Unpaid" sorts last as zero. A posting whose pay cannot be read keeps its
    place at the end instead of raising, and equally paid postings keep the
    order they arrived in, so the board's own ranking still shows through.
    """
    def pay(posting):
        amount = stipend_amount((posting or {}).get("stipend"))
        return amount if isinstance(amount, int) else -1

    return sorted(postings or [], key=lambda posting: -pay(posting))
