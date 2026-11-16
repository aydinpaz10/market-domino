# Market Domino

An interactive supply-chain intelligence project. It maps **named supplier→customer relationships between listed companies**
(taken from SEC 10-K filings) and tests whether **one firm's earnings news predicts its customers' or suppliers' stock returns**.

> Research project, not investment advice. The headline result is a **null**: no detectable delayed spillover.


## Two research parts
1. **Event study (complete, unchanged):** do earnings announcements along SEC-disclosed supply links predict stock returns? Result: no delayed spillover. See the sections below, `docs/`, and `views/event_study.py`.
2. **Customer-exposure screener (narrow, verified core set):** can we build a trustworthy "who depends on this company?" dataset from SEC filings, with percentages of revenue, fiscal years and filing evidence? See [exposure_pilot/docs/PILOT_REPORT.md](exposure_pilot/docs/PILOT_REPORT.md) and its [iteration 2 follow-up](exposure_pilot/docs/ITERATION2_REPORT.md). Verdict: accuracy passes, coverage does not yet, so the screener is deliberately limited to the verified core (141 suppliers, 105 customers, 222 relationships) and says so on every page. Four views: *who depends on this company*, supplier lookup, a first-order revenue-at-risk calculator, and a concentration screener, each with the filing excerpt behind the number.

## Part 1 headline result: event study
| | |
|---|---|
| Relationships | 101 named pairs, 100 listed firms, each with a verbatim filing quote |
| Observations | 3,793 announcement–link observations from 2,313 unique earnings announcements (2019-06 to 2026-09), Fama-French 3-factor abnormal returns |
| Primary pre-registered test | supplier shock → customer return, days +1 to +5: **−1.1 bp per 1-sd shock, 95% bootstrap CI [−5.3, +3.1] bp, p = 0.59** (n = 1,722 observations from 1,427 unique supplier announcements) |
| Same-day co-movement | present and small (+3.8 bp, +8.6 bp per sd), survives Holm correction |
| Placebos | random unlinked customer p = 0.85; random non-event days p = 0.86 |

**How the counts relate.** One earnings announcement can touch several links (a supplier with many named customers), and each link is tested in two directions. That gives 3,793 announcement–link observations (2,001 supplier→customer + 1,792 customer→supplier) from 2,313 unique announcements. The primary test uses only supplier→customer observations (2,001 from 1,614 unique announcements) and drops the 279 where the customer's own earnings fall inside the +1 to +5 window, leaving 1,722.

A phase 1 hint of a delayed *reversal* disappeared after controlling look-ahead bias, enlarging the sample and clustering errors.
Details: [docs/PHASE2_RESULTS.md](docs/PHASE2_RESULTS.md) · paper: [docs/PAPER.md](docs/PAPER.md) · method: [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Product site (Next.js)
The product experience lives in `web/` (Next.js, React, TypeScript, static export). The Streamlit app remains as the research lab.

```bash
# one-time: Node.js 20+ is required (https://nodejs.org)
cd web && npm install
npm run dev          # http://localhost:3000, hot reload
npm run build        # static site in web/out (also type-checks)
npm run start        # serve the built site at http://localhost:3000
npm run test:data    # integrity checks on the exported data
```

Public search lists only companies with verified or documented relationships; the full screened universe stays internal. Coverage work (audit, targets, validation, results): [docs/COVERAGE_EXPANSION.md](docs/COVERAGE_EXPANSION.md). Tests: `npm test` runs the data-integrity and search-regression checks.

To refresh the site's data after changing the research outputs (this replaces the earlier `16_export_web_data.py`, which is kept for reproducibility): `.venv/bin/python exposure_pilot/scripts/15_build_app_data.py && .venv/bin/python exposure_pilot/scripts/28_export_web_v2.py`. Design rationale: [docs/FRONTEND.md](docs/FRONTEND.md).

## Deployment
The app is ready to deploy but **not deployed**; the repository is private. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for the hosting recommendation and launch checklist, and [docs/QA_REPORT.md](docs/QA_REPORT.md) for the final QA.

## Run the app
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # app only; use requirements-research.txt to rerun the pipeline
.venv/bin/streamlit run app.py
```
Tabs: overview · company network (NetworkX + pyvis, with filing citations) · earnings-event explorer · statistical results · method and limits.
The app reads only `app_data/`, so it runs without internet.

## Reproduce the analysis
```bash
export SEC_CONTACT_EMAIL=you@example.com   # SEC asks automated clients to identify themselves
./run_pipeline.sh
```
Steps 1–5 use live SEC search, so a rerun may discover slightly different pairs. The committed `data/` files let you rerun steps 8+ and
reproduce the reported numbers exactly (random seeds are fixed). Raw filing text (hundreds of MB) is not committed; scripts re-download it.

## Layout
```
exposure_pilot/         Part 2: scripts/, data/, app_data/ (screener dataset), docs/ (pilot + iteration 2 reports)
app.py                  Streamlit entry point (navigation between the two parts)
views/exposure.py       Part 2 screener page
views/event_study.py    Part 1 event-study page
app_data/               compact data the app reads (results.json is written by the analysis)
scripts/                numbered pipeline (see run_pipeline.sh); phase1_exploration/ = early feasibility work
data/                   derived data: pairs, first-disclosure dates, events, placebo events, prices, factors
docs/                   pre-registration, methodology, results, paper, resume bullets
```

## Honest limitations
Survivorship bias (universe from currently listed firms) · many small suppliers sell to mega-cap customers whose price cannot react ·
the disclosure check is a text-pattern heuristic · about 7 years of data, not 10 · the pair list is a sample of discoverable named disclosures.
See the methodology document for the full list.

## Data and attribution
SEC EDGAR (filings, full-text search, 8-K timestamps) · Yahoo Finance via `yfinance` (unaudited prices) · Fama-French factors from Kenneth French's Data Library.
Released under the MIT License (see [LICENSE](LICENSE)).
