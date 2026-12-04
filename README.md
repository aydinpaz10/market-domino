# Market Domino

**Who depends on this company?** Market Domino maps the customer relationships that public companies disclose in their SEC 10-K filings: which supplier gets what share of its revenue from which customer, how that changed over time, and the exact filing behind every number. It also includes a pre-registered event study asking whether one firm's earnings news predicts its linked firms' stock returns (it does not).

> Independent research project, not investment advice. Nothing here predicts stock prices. Live site: https://aydinpaz10.github.io/market-domino/

## What is in it

**Product site** (`web/`, Next.js static export)
- **Dependency explorer**: search a company, see an interactive graph of the suppliers that depend on it (or the customers it depends on), revenue share by fiscal year, and the filing excerpt with the figure highlighted, linked to SEC EDGAR.
- **Concentration screener** and **shock simulator** (first-order arithmetic on disclosed revenue shares; clearly labeled, not a forecast).
- **Documented links**: customers named in a filing without a revenue percentage. Kept apart from verified data and never used in calculations.
- **Unverified leads**: lower-confidence extractions on a separate page; they never make a company searchable.
- **Spillover study** and **Method** pages (aggregate event-study results, confidence tiers, accuracy, limits).

**Research lab** (`app.py`, Streamlit): the original analysis app, including the per-event event-study explorer. It reads the frozen first-release snapshot of the verified dataset (the `v1` core), not the larger current dataset behind the site.

## Current data

Every figure below is generated from the exported site data by `exposure_pilot/scripts/34_sync_stats.py`, and `npm test` fails if it drifts.

<!-- STATS:START -->
| Statistic | Value |
|---|---|
| Verified relationships | 320 |
| Verified pair-years of data | 687 |
| SEC filings behind verified relationships | 208 |
| Companies with verified relationships | 326 |
| Documented links (no percentage) | 127 |
| Companies with documented links | 149 |
| Searchable companies | 428 |
| Unverified leads | 156 pairs (304 rows) |
| Listed companies screened | 4,171 of 5,679 |
| Annual reports read in total | 4,801 |
| Event-study supply links | 101 |

Definitions and the verified/documented/leads distinction: [docs/STATS.md](docs/STATS.md).
<!-- STATS:END -->

*Verified*, *documented*, *searchable* and *screened* mean different things; definitions in [docs/STATS.md](docs/STATS.md).

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | Next.js 16 (App Router, static export), React 19, TypeScript, Tailwind CSS v4, d3-force / d3-shape (custom SVG graph and charts), Geist fonts |
| Data pipeline | Python 3.14, pandas, requests; SEC EDGAR full-text search, submissions API and inline XBRL |
| Statistics | statsmodels, SciPy: Fama-French 3-factor abnormal returns, date-clustered OLS, bootstrap, Holm correction, placebo tests |
| Research app | Streamlit, Plotly, NetworkX, pyvis |
| Quality | Node data-integrity and search-regression tests, Python data audit, two-reviewer holdout validation |

## How it works

```
SEC EDGAR (10-K filings)
  -> discovery: full-text search, customer-centric search, submissions API
  -> extraction: inline XBRL customer-concentration facts + a text extractor for named customers
  -> entity resolution: names to listed tickers (affiliates, subsidiaries, brands; aggregates refused)
  -> confidence tiers + release gate (new rules ship only after independent holdouts)
  -> static JSON  ->  Next.js static site (no server, no database)
```

Each relationship carries its source filing, fiscal year and evidence text. Verified percentage relationships, documented named-customer links and unverified leads are separate files and separate pages.

## Quick start

Prerequisites: Node 20.9+ (`.nvmrc` pins 24). Python is only needed to regenerate data or run the research lab.

```bash
cd web
npm install
npm run dev          # http://localhost:3000 (hot reload)
npm run build        # type-check + static export to web/out
npm run start        # serve web/out locally
npm test             # data integrity, search regression, docs consistency
npm run clean        # safe cleanup: never deletes .next while a dev server is running
```

Regenerate the site's data after changing research outputs, then re-sync the documented numbers:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-research.txt
.venv/bin/python exposure_pilot/scripts/15_build_app_data.py
.venv/bin/python exposure_pilot/scripts/28_export_web_v2.py
.venv/bin/python exposure_pilot/scripts/34_sync_stats.py
.venv/bin/python exposure_pilot/scripts/35_audit_public_data.py     # directionality, percentages, fiscal years, citations
```

Research lab (Streamlit; app dependencies only: `pip install -r requirements.txt`):

```bash
.venv/bin/streamlit run app.py
```

The SEC asks automated clients to identify themselves; set `SEC_CONTACT_EMAIL` before running any script that downloads filings. No contact details are stored in the repository.

## Research methodology

**Customer-exposure dataset.** A relationship is "supplier S disclosed that customer C accounted for X% of S's revenue in fiscal year Y". Numbers come from the supplier's own filing, so direction is fixed by construction.
- *Verified* tiers: XBRL customer-concentration facts confirmed against the filing text, and percentages read from filing sentences that name the customer. Excerpts are shown with the figure highlighted.
- *Documented* tier: a filing names the company as a customer but gives no verified percentage.
- *Unverified leads*: everything else extracted; shown for orientation only.
- Accuracy is measured on independent holdouts (items excluded from all earlier reviews) labeled by two reviewers, one of them blind; disagreements are resolved conservatively and rules enter the product only through a release gate (`exposure_pilot/data/release_gate.json`). Both reviewers are AI models; a 60-item human audit sheet is prepared and still pending. Full account: [docs/COVERAGE_EXPANSION.md](docs/COVERAGE_EXPANSION.md), [exposure_pilot/docs/](exposure_pilot/docs/).

**Event study (complete, unchanged).** Do earnings announcements along SEC-disclosed supply links predict stock returns?

| | |
|---|---|
| Relationships | 101 named pairs, 100 listed firms, each with a verbatim filing quote |
| Observations | 3,793 announcement-link observations from 2,313 unique earnings announcements (2019-06 to 2026-09), Fama-French 3-factor abnormal returns |
| Primary pre-registered test | supplier shock to customer return, days +1 to +5: **-1.1 bp per 1-sd shock, 95% bootstrap CI [-5.3, +3.1] bp, p = 0.59** (n = 1,722 observations from 1,427 unique supplier announcements) |
| Same-day co-movement | present and small (+3.8 bp, +8.6 bp per sd), survives Holm correction; observed after the fact, not a trading signal |
| Placebos | random unlinked customer p = 0.85; random non-event days p = 0.86 |

The headline result is a **null**: no detectable delayed spillover. One announcement can touch several links and each link is tested in two directions, which is why observations exceed announcements. An early hint of a delayed reversal disappeared after controlling look-ahead bias, enlarging the sample and clustering errors. Details: [docs/PHASE2_RESULTS.md](docs/PHASE2_RESULTS.md), [docs/PAPER.md](docs/PAPER.md), [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Quality checks

- `web/scripts/check-data.mjs`: schema of the exported data; every text-confirmed point's excerpt contains its percentage; every searchable company has verified or documented evidence; documented rows carry no percentage and never duplicate verified pairs; leads never make a company searchable; the internal universe file is not published.
- `web/scripts/check-search.mjs`: ticker, full-name and alias lookup; exact ticker and name rank first; companies without evidence are absent.
- `web/scripts/check-docs.mjs`: documented statistics match the exported data.
- `exposure_pilot/scripts/35_audit_public_data.py`: filing CIK matches the supplier, percentage ranges and per-year sums, fiscal-year consistency, reverse-pair detection, SEC link reachability, and that the event study's null result is preserved.

## Repository layout

```
web/                    Next.js site (app/, components/, lib/, scripts/ tests, public/data = exported JSON)
exposure_pilot/         customer-exposure pipeline: scripts/, data/, app_data/, docs/, human_review/
app.py, views/          Streamlit research lab
scripts/, data/, app_data/   event-study pipeline and data
docs/                   methodology, paper, results, coverage report, generated STATS.md, deployment notes
```

## Limitations

- Disclosure starts around 10% of revenue and many companies anonymize customers, so a missing customer is not zero exposure. Coverage is partial and measured, not complete.
- "Searchable" means at least one verified or documented relationship exists; most screened companies disclose none.
- Accuracy figures come from small samples labeled by AI reviewers; the human audit is pending.
- Event study: survivorship bias (universe of currently listed firms), small suppliers selling to mega-cap customers whose price cannot react, a text-pattern disclosure check, about 7 years of data, and a pair list that samples discoverable named disclosures. See [docs/METHODOLOGY.md](docs/METHODOLOGY.md).
- Event-study returns derive from Yahoo Finance prices via `yfinance` (unaudited; redistribution terms apply), so the site publishes only aggregate results, never per-event returns.

## Deployment status

The site is a static export deployed to GitHub Pages by [.github/workflows/pages.yml](.github/workflows/pages.yml) on every push to `main`: https://aydinpaz10.github.io/market-domino/. Any other static host also works (see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)); sub-path hosting uses `NEXT_PUBLIC_BASE_PATH`.

## Data and attribution

SEC EDGAR (filings, full-text search, submissions) · Yahoo Finance via `yfinance` · Fama-French factors from Kenneth French's Data Library. Released under the MIT License ([LICENSE](LICENSE)).
