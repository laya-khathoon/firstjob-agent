# FirstJob Agent

Find internships you actually qualify for. Built for Code for a Billion 2026 (Code for India), track: Other.

**Live demo (Vercel):** https://firstjob-agent.vercel.app/

**Previous Streamlit demo, kept as a backup:** https://firstjob-agent.streamlit.app/

The Vercel version has a static web interface, PDF/text resume analysis, live board searches and reviewable application drafts. Setup, limits and Windows sync steps: [Vercel deployment guide](VERCEL_DEPLOYMENT.md).

Vercel fit scores are keyword estimates. Work mode and stipend are preferences, not verified listing filters. AI features depend on the configured Gemini model and available free-tier quota; basic search still works when AI is unavailable.

## What it does
- Paste your resume (or upload a PDF) and answer 3 quick questions.
- Get real, currently open internships ranked by fit score (0-100), each with a direct apply link and one line on why you fit or what skill is missing.
- Pick one and get a tailored application message drafted from your own resume.
- No invented listings: every match links to a real posting or a live search page on the site itself, and every link is checked before it is shown.
- Nothing is stored: your resume stays in the session only.

## How it is organized
- `public/index.html` and `api/index.py` - the Vercel interface and stateless Python API; `vercel.json` wires the two together and keeps the tests out of the bundle.
- Postings are shown best fit first: `sort_by_fit` in `internship_searcher.py` orders them by the fit score, keeps the source order on ties, and puts a posting with no score last, so a missing score never breaks the API.
- `app.py` - the original Streamlit app (resume upload, questions, results, drafts).
- `resume_parser.py` - resume analysis and fit scoring; uses Gemini when a key is set and a keyword scan when it is not.
- `internship_searcher.py` - live posting search and link checks (Internshala, Unstop, AICTE portal).
  `summarise_results` turns a finished search into one plain sentence (how many postings,
  how many pages checked, the best monthly pay it found, and whether the link check was
  blocked from this network).
  `stipend_amount` reads a board's stipend text into a monthly rupee figure (a range keeps
  its lower end, `Unpaid` is 0, anything unclear is None), and `filter_postings` keeps the
  postings that match a place word and pay at least a minimum, so "remote" also finds a
  work-from-home listing. `sort_by_stipend` orders postings by what they pay, best paid
  first, reading the pay with `stipend_amount` so a range sorts by its lower end, `Unpaid`
  sorts last and a posting whose pay cannot be read keeps its place at the end.
  `dedupe_postings` keeps one card per posting: two keywords that
  find the same internship, or the same link with and without a query string, show up once.
- `application_drafter.py` - the tailored application message for a chosen match.
- `test_*.py` - offline tests (`python -m pytest`); the fallback paths and link building are covered without network or API calls.
- `rate_limit.py` - the per-address search limit on the live site (15 searches per 10 minutes, plus a 400-an-hour cap per instance), so one visitor cannot use up the free Gemini quota. The count lives in the running instance's memory. An address over the limit gets HTTP 429 with `Retry-After` and the same number in the body as `retry_after`, and the page turns that into "try again in about N minutes". `GET` on the function reports the budget it is enforcing, so a script can read the limits instead of guessing them.
- `sample_resume.txt` - a resume to paste when you want to try the flow without your own file.
- `VERCEL_DEPLOYMENT.md` - the deploy steps, environment variables and Windows sync notes for the Vercel version.

## Run it locally
```
pip install -r requirements.txt
python -m streamlit run app.py
```

The app needs a free Google Gemini API key for resume analysis, fit scores and application drafts:
1. Get a key free at https://aistudio.google.com/apikey (no card needed).
2. Either set it as an environment variable: `GEMINI_API_KEY=your-key`
3. Or, on Streamlit Cloud: app Settings -> Secrets -> add `GEMINI_API_KEY = "your-key"`, then restart.

To run the Vercel version locally instead, use the Vercel CLI from the
repository root:

```
vercel dev
```

`vercel dev` reads `GEMINI_API_KEY` from a local environment file, not from
Streamlit's secrets. Both routes are described in
[VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md).

No key? The app still runs: resume analysis and fit scores fall back to a simple keyword scan, so you can try the whole flow before getting a key. Drafts and scores are better with Gemini.

## Sources it searches
- Live postings scraped from Internshala search pages (Internshala serves its listings in the page HTML).
- Live board and search pages for Unstop and the AICTE National Internship Portal, linked so the student can browse current openings there directly (Unstop blocks bots and the AICTE portal renders with JavaScript, so their individual postings cannot be fetched programmatically).

Every link returned is fetched and checked before it is shown; anything that cannot be verified is labeled as such.

## Honest limits
- Coverage is only as good as the public boards above - many internships are only on LinkedIn or company career pages, which do not allow scraping.
- The Gemini free tier has daily quota limits; when quota runs out the app falls back to keyword matching until it resets.

## Troubleshooting

- **No Gemini key set.** The app still runs: resume analysis and fit scores fall back to the keyword scan, and drafts are shorter. Add `GEMINI_API_KEY` and restart to get the model-written versions.
- **Quota exhausted mid-session.** The Gemini free tier has a daily limit. When it runs out the app keeps working on keyword matching until the quota resets.
- **A link is labelled unverified.** The check request was blocked from that network, so the app says so instead of pretending the posting is live.
- **The Streamlit backup is slow to open.** Free Streamlit apps sleep when nobody visits. The first load after a quiet spell takes a while; the Vercel version does not sleep.

## Run the tests
```
python -m pytest
```

192 tests across 36 test files. The suite runs fully offline (no API key or network needed): resume parsing, fit scoring, internship-page parsing, Gemini JSON handling and apply-link printing, plus the Vercel adapter's input checks and the Gemini model fallback.

## License
MIT - see LICENSE.
