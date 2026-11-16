# Do Supplier Earnings Announcements Predict Customer Stock Returns? Evidence from SEC-Disclosed Supply Links

*Market Domino research note. Not investment advice.*

## Abstract
Prior work finds that economic links between firms can predict returns when information diffuses slowly (Cohen and Frazzini, 2008).
We build a dataset of 101 named supplier-customer relationships among 100 listed firms from SEC 10-K filings and test whether a firm's earnings
announcement shock predicts abnormal returns of its linked firm over the following five trading days. Using 1,722 supplier-announcement/link observations (1,427 unique announcements, 2019-2026),
Fama-French three-factor abnormal returns, date-clustered inference and a pre-registered primary test, we find **no delayed spillover**:
a one-standard-deviation supplier surprise is associated with a −1.1 basis-point customer return (95% bootstrap CI −5.3 to +3.1 bp, p = 0.59).
Same-day co-movement is statistically detectable but small. Placebo tests cannot distinguish the estimate from noise.

## 1. Question
If investors process supply-chain information slowly, news at one firm should move its customers and suppliers with a delay. We ask whether
the earnings-day reaction of one firm predicts the following week's abnormal return of a firm it is publicly linked to.

## 2. Data
**Links.** Named customers and suppliers disclosed in 10-Ks, found by SEC full-text search and a scan of ~75 semiconductor and hardware filers,
then reviewed by hand. Aggregated customer lists, receivables-only mentions and marketplace channels were excluded. Every pair keeps its filing, accession number and quote.
**Disclosure timing.** For each pair we re-checked all 10-Ks since 2017 and keep only events after the pair's first public disclosure, to avoid look-ahead.
**Events.** Earnings releases (8-K Item 2.02) with SEC acceptance timestamps; after-close releases are assigned to the next trading day.
**Returns.** Daily prices from Yahoo Finance and Fama-French factors from Kenneth French's library.

## 3. Method
Abnormal returns come from a Fama-French three-factor model estimated over [−250, −30] trading days. The announcer's day-0 abnormal return is standardized by its
estimation-window residual deviation (the *shock*). The primary regression is customer CAR[1,5] on the supplier shock, pooled across events, with standard errors
clustered by calendar date and a date-cluster bootstrap interval. Events where the customer's own earnings fall in [0, +5] are excluded.
The test, window and exclusion were fixed in advance (`docs/PREREGISTRATION.md`). A secondary family of eight tests (two directions, four windows) is corrected with Holm's method.
Placebos replace the customer with a random unlinked firm, or move events to random non-announcement days.

## 4. Results
| Direction | Window | Observations | Slope (bp / sd) | Holm p |
|---|---|---|---|---|
| Supplier → customer | day 0 | 1,959 | +3.8 | 0.004 |
| Supplier → customer | day +1 | 1,908 | +1.4 | 0.84 |
| Supplier → customer | days 1–5 (primary) | 1,722 | -1.1 | 1.00 |
| Supplier → customer | days 1–10 | 1,475 | -2.7 | 1.00 |
| Customer → supplier | day 0 | 1,750 | +8.6 | 0.001 |
| Customer → supplier | day +1 | 1,703 | -3.9 | 0.22 |
| Customer → supplier | days 1–5 | 1,453 | -4.1 | 1.00 |
| Customer → supplier | days 1–10 | 1,275 | -4.7 | 1.00 |

The primary estimate is −1.1 bp per standard deviation (t = −0.54; bootstrap CI −5.3 to +3.1 bp). Only same-day effects survive correction, and they say
nothing about delayed predictability. Customer news moves suppliers more than the reverse. Replacing the customer with a random unlinked firm
gives an empirical p of 0.85 and using random days gives 0.86; the real slope is indistinguishable from both. Exploratory variants (adding a semiconductor factor,
winsorizing, subsamples by industry, shock sign and size) are all insignificant and uncorrected.

## 5. Discussion
We find no evidence that disclosed supply links produce a tradable delayed return in this sample. The confidence interval excludes effects larger than about
5 bp of customer return per standard deviation of supplier surprise. An earlier pilot (284 events, market-model returns, partly look-ahead-contaminated) suggested a delayed
reversal; it did not survive a larger sample, factor adjustment, clustering and the disclosure-date rule, and we treat it as a false positive.

## 6. Limitations
Survivorship bias from a universe built on currently listed filers · many small suppliers sell to mega-cap customers whose prices cannot react, which dilutes any effect
(a materiality-weighted test needs customer-share data and was not run, to preserve the pre-registration) · disclosure detection uses text patterns · about seven years of data ·
unaudited price data · same-day effects partly reflect shared industry news · low power for small effects.

## References
Cohen, L. and Frazzini, A. (2008). Economic links and predictable returns. *Journal of Finance*, 63(4).
Fama, E. and French, K. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics*, 33(1).
