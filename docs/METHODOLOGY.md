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

**Funnel.** 102 curated pairs (100 firms) → 98 with retrievable filing history (4 lacked an SEC ticker mapping) → 92 with a continuous
disclosure record → 91 with price and event data → 89 in the primary test after exclusions.

## 2. Look-ahead control
Every 10-K since 2017 for each supplier was downloaded and tested for the named-customer pattern. A pair's *first public disclosure* is the filing
date of the earliest 10-K in the unbroken run of disclosing filings up to today. Only announcements whose reaction day falls **after** that
date are used. 40 pairs are left-censored at 2017 (disclosed in every filing we checked).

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
