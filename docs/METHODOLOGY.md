# Methodology

## 1. Relationship data
**Definition.** A pair is directional: *supplier → customer*, where a 10-K of the **supplier** (or, for NVIDIA→CoreWeave and the
NVIDIA-purchasing pairs, of the buyer) names the counterparty in a revenue, customer or purchasing disclosure with a percentage or a
"largest/significant customer" statement. Competitors and aggregated lists ("top five customers") were not treated as customers.

**Discovery.** (a) Regex and window scan of the latest 10-K for ~75 semiconductor/hardware firms; (b) SEC full-text search for 34 large
named customers (Walmart, Apple, Home Depot, GM, Lockheed, McKesson and others), top 30 hits each, then text verification.
~120 candidate windows were read by hand; excluded were aggregated lists, accounts-receivable-only mentions, marketplace channel sales
(e.g., selling on Amazon) and one-year mentions without a current relationship.

**Evidence.** Each pair stores the filing's accession number, URL and a verbatim text window. For the first 10 hand-verified pairs the code asserts
that the quote appears exactly in the downloaded filing.

**Funnel.** 101 curated pairs (100 firms) → 96 history-checked (4 lacked an SEC ticker mapping) → 90 with a continuous
disclosure record → 89 with price and event data → 87 in the primary test after exclusions.

## 2. Look-ahead control
Every 10-K since 2017 for each supplier was downloaded and tested for the named-customer pattern. A pair's *first public disclosure* is the filing
date of the earliest 10-K in the unbroken run of disclosing filings up to today. Only announcements whose reaction day falls **after** that
date are used. 39 pairs are left-censored at 2017 (disclosed in every filing we checked).

## 2b. What an "event" is
An *observation* is one earnings announcement along one link in one direction. A single announcement can appear in several observations (one per linked firm, and in both directions). Totals: 3,793 observations from 2,313 unique announcements. Primary test: 2,001 supplier→customer observations (1,614 unique announcements) minus 279 with customer earnings inside [0,+5] = 1,722 observations (1,427 unique announcements). Standard errors are clustered by calendar date to account for the overlap.

## 3. Event timing
Earnings events are 8-K Item 2.02 filings. The SEC acceptance timestamp (converted to New York time) decides the reaction day: accepted
at or after 16:00 ET → next trading day. Day 0 is the first trading day whose close reflects the news.

## 4. Abnormal returns
Fama-French 3-factor model (market, size, value; daily, Kenneth French Data Library) estimated by OLS on trading days [−250, −30] before the
event, requiring ≥120 observations. Abnormal return = actual excess return − predicted. Shocks are **standardized** by the estimation-window
residual standard deviation. A robustness variant adds the SMH semiconductor ETF as a fourth factor.

## 5. Tests (pre-registered in `PREREGISTRATION.md`)
- **Primary:** `customer CAR[1,5] = a + b · supplier shock_z`, pooled OLS, standard errors clustered by calendar date; date-cluster bootstrap CI (3,000 draws).
  Events where the customer's own earnings reaction falls in [0, +5] are excluded.
- **Secondary family (8 tests):** {supplier→customer, customer→supplier} × {day 0, day +1, [1,5], [1,10]}, Holm-corrected together.
- **Exploratory (uncorrected):** FF3+SMH, unstandardized shocks, winsorizing, semis vs non-semis, large shocks, positive/negative only.
- **Placebos (1,000 draws each):** (a) customer replaced by a random unlinked firm on the same event day; (b) random non-event days for the same pairs.

## 6. Deviations from the original plan
- History is ~7 years (2019-06 to 2026-09), not 10: price/factor data start in 2018 and a 250-day estimation window is required.
- Customer-share (materiality) data were not available, so no materiality-weighted test was run; adding one after seeing results would have broken the pre-registration.
- Phase 1 (a 284-event pilot with market-model returns) suggested a delayed reversal. It was exploratory, used unclustered, partly look-ahead-contaminated data, and did not replicate. It is documented in `PHASE1_FEASIBILITY.md`.
- The pre-registration was written after the event dataset was built but before any regression was run.

## 7. Known threats to validity
Survivorship (universe from currently listed firms) · text-pattern disclosure detection (not a human read of each year) · small-cap suppliers whose news
cannot move a mega-cap customer · annual disclosure granularity (relationship strength changes) · Yahoo Finance prices are unaudited ·
shared industry news on announcement days (same-day effects are co-movement, not causal spillover) · power: the data can rule out large effects, not small ones.

## 8. Data correction (post-hoc audit)
An audit of the app before publication found two pairs coded in the wrong direction: `CRWV>NVDA` duplicated the correct `NVDA>CRWV` backwards, and
`SCSC>CSCO` treated Cisco as a customer although ScanSource lists Cisco as its supplier. Both were corrected (the Cisco pair is now `CSCO>SCSC`) and the full
pipeline from event construction onward was rerun. Buyer-disclosed pairs (`NVDA>CRWV`, `TSM>NVDA`, `MU>NVDA`, `CSCO>SCSC`) have no supplier-side disclosure history,
so they are shown in the app but not tested. The fix is a data correction, not a change to the pre-registered specification. Headline numbers moved by about 0.1 to 0.2 bp
(primary slope −1.2 → −1.1 bp, p 0.56 → 0.59, n 1,746 → 1,722); the conclusion is unchanged. The first push to the private repository contained the earlier numbers.
