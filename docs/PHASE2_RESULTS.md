# Market Domino, Phase 2: Do supplier earnings predict customer returns?

**Short answer: no detectable delayed spillover.** The Phase 1 "reversal" disappeared once the look-ahead rule, a bigger
sample, factor-adjusted returns and clustered inference were applied. It was an artifact of a tiny, overlapping sample.
Same-day co-movement along supply links is real but small. Full output: `RESULTS_PHASE2.txt`; plan: `docs/PREREGISTRATION.md`.

## Data
- **Relationships:** 102 named supplier-customer pairs from SEC 10-Ks (explicit named customers only; quote stored per pair,
  `data/pairs_phase2.csv`), covering 100 listed firms across retail, autos, aerospace/defense, pharma distribution and semiconductors.
  Found by SEC full-text search plus manual review of ~120 candidate disclosures.
- **Look-ahead control:** every 10-K since 2017 was re-checked; an event counts only after the pair's first public disclosure
  (contiguous to present). Funnel: 102 curated pairs -> 98 with retrievable filing history (4 lacked an SEC ticker mapping) -> 92 with a
  continuous disclosure record -> 91 with price and event data -> 89 in the primary test after exclusions.
- **Events:** 8-K Item 2.02 timestamps (after-close news assigned to the next trading day), 2019-06 to 2026-09.
  **Not ~10 years**: price and factor history start in 2018 and a 250-day estimation window is required.
- **Returns:** Fama-French 3-factor abnormal returns (estimation window [-250,-30]); robustness with an added semiconductor ETF (SMH) factor.

## Primary pre-specified test
Supplier announcement shock (standardized) -> customer CAR over days +1 to +5. n = 1,746 events, 89 pairs, 93 firms, 626 dates.
- Slope: **-1.2 bp per +1 sd supplier shock** (t = -0.59, p = 0.56). 95% date-cluster bootstrap CI **[-5.2, +3.0] bp**.
- Reading: effects larger than about 5 bp of customer return per 1-sd supplier surprise are ruled out. This is economically zero.

## Secondary family (8 tests, Holm-corrected)
| Direction | Window | n | Slope (bp/sd) | Holm p |
|---|---|---|---|---|
| supplier -> customer | day 0 | 1,991 | +3.6 | **0.005** |
| supplier -> customer | day +1 | 1,940 | +1.4 | 0.67 |
| supplier -> customer | [1,5] | 1,746 | -1.2 | 1.00 |
| supplier -> customer | [1,10] | 1,488 | -2.8 | 1.00 |
| customer -> supplier | day 0 | 1,777 | +8.6 | **0.001** |
| customer -> supplier | day +1 | 1,730 | -3.7 | 0.24 |
| customer -> supplier | [1,5] | 1,475 | -4.1 | 1.00 |
| customer -> supplier | [1,10] | 1,296 | -4.0 | 1.00 |

Only same-day effects survive correction. They show news moves linked firms together on the day it breaks, but they say nothing
about delayed predictability, and they may partly reflect shared industry news. Customer news moves suppliers more than the reverse.

## Robustness and placebos
FF3+SMH (-1.3 bp), no contamination exclusion (+0.9 bp), winsorized (-1.1 bp), raw shocks, semis-only (n=121), non-semis, large-shock,
positive-only and negative-only subsets: all insignificant (exploratory, uncorrected). Placebos: random unlinked customer
(empirical p = 0.72) and random non-event days (p = 0.92) give slopes indistinguishable from the real one.

## Limitations
1. **Survivorship bias:** the universe comes from currently listed filers' latest 10-Ks; delisted or acquired firms are missing (e.g., Qorvo).
2. **Materiality unknown:** many suppliers are small caps selling to mega-cap customers (Walmart, Apple); their news cannot move the customer.
   A test restricted to material links would need customer-share data and is a natural next step. It is not run here, to avoid adding specifications after seeing results.
3. **Disclosure check is a regex heuristic**, not a human read of every year's 10-K; borderline wording may be misclassified. 40 pairs are censored at 2017.
4. **Annual customer lists, not contracts:** relationship strength varies and is not modeled.
5. **Power:** the data can rule out large effects, not small ones. Short windows after after-close releases rely on yfinance daily closes (unaudited).
6. FTS discovery covered 34 named large customers, top 30 hits each, so the pair list is a sample, not the full universe.

## Verdict for the project
A well-documented **null result** with a clean pipeline is a legitimate research outcome and a good interview story. The interactive
platform (Phase 3) should present the network, citations and these results honestly, including that delayed spillovers were not found.
