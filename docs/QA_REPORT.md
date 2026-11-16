# Final QA report (before deployment)

> **Point-in-time report (first screener QA).** Figures below were correct for that phase and have been superseded. Current, reconciled numbers and definitions: [docs/STATS.md](STATS.md).


Date of check: the local build at the commit that includes this file.

## Data
- Verified core set (`exposure_pilot/app_data/exposure_core.csv`): 534 supplier-customer-year rows, 141 suppliers, 105 customers, 222 relationships. No null values in key fields, percentages between 5 and 100, no duplicate supplier-customer-year keys, fiscal years 2023 to 2026.
- **All 397 text-confirmed rows contain their stated percentage in the displayed filing excerpt.** (A first check found 31 mismatches caused by my 520-character truncation of the excerpt; fixed by keeping the full excerpt.)
- 137 rows are XBRL-tagged but not text-confirmed; the app labels them "XBRL only".
- Two Duolingo rows (Apple, Alphabet) were removed by hand: app-store payment processing, not customers.
- 28 of 222 pairs have no row in their newest filing year (below the disclosure threshold or an unreadable period tag, for example Cal-Maine's fiscal 2026 Walmart figure). The table flags them.
- Lower-confidence candidates (`exposure_candidates.csv`: 356 rows, 208 pairs) live in a separate file and on a separate page, with the measured accuracy of each group (about 80% and 73% in review). Text-derived names without a ticker and ambiguous multi-year sentences are not shown. Nothing from this file feeds any calculator or statistic.

## Links
- All 141 filing links in the verified set and all 110 additional links in the candidate set return the SEC filing index (one candidate link returned a temporary 503 and passed on retry).

## Calculations
- Revenue at risk = disclosed % of revenue x assumed reduction in the customer's purchases, summed over selected customers per supplier. Checked against Cal-Maine and Walmart: 33.6% x 30% = 10.1%. Overlapping affiliates can be double counted, and the page says so.
- Screener filters, sums and counts were run through Streamlit's test harness with no errors; the "sum of disclosed %" is labeled a lower bound.

## Interface
- All five Customer Exposure tabs, the lower-confidence page, and the Event Study page (all five tabs, including the network graph after moving to `st.iframe`) load without errors at desktop and phone widths.
- The "Coverage & limits" tab states scope, accuracy (with the small-sample caveat), and what is missing. A banner repeats the scope on the first tab. The event study carries a "not a trading signal" note, and the sidebar says nothing here predicts stock prices.

## Bugs found and fixed in this pass
1. Truncated evidence excerpts hid the percentage on 31 rows.
2. Deprecated `st.components.v1.html` (scheduled for removal) replaced.
3. Verified and unverified relationships are now on separate pages.
4. App-only requirements split from the research requirements so deployment installs only what it needs.
5. Name casing ("Campbell'S") and truncated metric labels fixed earlier in the screener build.

## Known limitations (not bugs)
- Coverage: the verified set is narrow by design (about 65% recall for the broader pipeline on an independent benchmark; the core is smaller).
- The accuracy reviews were done by AI reviewers and need a human audit.
- Event-study data derives from Yahoo Finance prices (licensing question in `DEPLOYMENT.md`).
