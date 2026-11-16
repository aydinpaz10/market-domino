# Market Domino: Phase 1 Feasibility Report

*Preliminary. Nothing here is a research finding yet; it is a test of whether the project is feasible.*

## 1. Verdict
**Proceed to Phase 2, with four required fixes** (section 6). The data pipeline works end to end:
SEC filings -> verified relationships -> SEC-timestamped earnings events -> market-adjusted returns.
The preliminary results are inconclusive and must not be quoted as a finding.

## 2. Verified relationships (10 directional pairs, all from the latest 10-K, quotes asserted verbatim in code)
| Supplier -> Customer | Source 10-K (filing date) | Evidence (abridged) |
|---|---|---|
| CoreWeave -> Microsoft | CRWV (2026-03-02) | "approximately 67% of our revenue from our top customer, Microsoft" |
| CoreWeave -> OpenAI | CRWV (2026-03-02) | master services agreement with OpenAI OpCo, LLC (private; not testable) |
| NVIDIA -> CoreWeave | CRWV (2026-03-02) | "all of the GPUs used in our infrastructure today are NVIDIA GPUs" |
| Cirrus Logic -> Apple | CRUS (2026-05-21) | Apple "represented approximately 91 percent" of net sales |
| Skyworks -> Apple | SWKS (2026-11-10) | Apple "accounted for 61 %" of revenue |
| KLA -> TSMC | KLAC (2026-08-06) | TSMC listed as a >10% revenue customer |
| Lam Research -> Micron | LRCX (2026-08-07) | named among "most significant customers" |
| Lam Research -> TSMC | LRCX (2026-08-07) | same sentence |
| TSMC -> NVIDIA | NVDA (2026-02-25) | NVIDIA "utilize[s] foundries, such as ... TSMC" |
| Micron -> NVIDIA | NVDA (2026-02-25) | NVIDIA "purchase[s] memory from ... Micron" |

Full table with accession numbers and URLs: `data/pairs_verified.csv`.
Competitors were not treated as customers. Samsung and SK hynix appear in these filings but are foreign
and not in the dataset yet. Many 10-Ks (Broadcom, Arista, Applied Materials, Marvell, Micron, Teradyne)
name customers only anonymously ("Customer A"), so those could not be used.
Not found by my search: Qorvo (ticker missing from SEC list; merged into Skyworks per the 10-K text).

## 3. Data sources and quality
- **Filings and earnings timing:** SEC EDGAR (10-K text; 8-K Item 2.02 acceptance timestamps). Reliable.
- **Prices:** Yahoo Finance via yfinance, split/dividend adjusted. Unofficial source; needs cross-checking.
- **Announcement timing:** the SEC acceptance time (converted to New York time) decides the reaction day.
  Filed at or after 16:00 ET -> next trading day. This matters: nearly all these firms report after the close.
- **Market adjustment:** market model vs SPY, estimated on [-250, -30] trading days, minimum 120 observations.
- **Not working:** the Ken French factor file URL returned 404, so Fama-French factors are not yet used.
- **Short history:** CoreWeave IPO'd in 2025, so only 4-5 events exist for pairs involving it.

## 4. Preliminary event study (284 events, 9 testable pairs, 2021-2026)
| Test | n | Result |
|---|---|---|
| Customer announces -> supplier, same-day | 130 | slope +0.26, t = 6.2 (shared sector news, not spillover) |
| Customer announces -> supplier, days +1..+5 | 130 | slope +0.01, t = 0.1 (nothing) |
| Supplier announces -> customer, same-day | 154 | slope +0.07, t = 2.1 |
| Supplier announces -> customer, days +1..+5 | 154 | slope -0.12, t = -2.8, p = 0.006 (placebo p = 0.003) |

Standard errors are clustered by announcement event. The negative delayed slope survives dropping events where the
customer reported its own earnings inside the window (p = 0.002) and dropping TSMC (p = 0.021).
**But:** under strict look-ahead (only events after the cited 10-K date), n = 13 and it is not significant (p = 0.34).
It is also driven mostly by Lam Research -> TSMC (p = 0.001); most other pairs are individually insignificant.

## 5. Limitations (why this is not a finding)
1. **Look-ahead bias is unresolved.** Only 28 of 284 events fall after the date of the 10-K I cited. Most of these
   relationships are long-standing, but I have not yet verified they were disclosed in the older 10-Ks.
2. **Few independent events.** The same announcements feed several pairs; the pairs are semiconductor names that move together.
3. **No sector adjustment.** SPY-only adjustment leaves semiconductor co-movement in the residuals.
4. **Multiple testing.** I ran several specifications on one small sample. The 5-day delayed test is the only one I would
   pre-register; the rest are exploratory.
5. **A negative slope has no obvious mechanism.** It may be an artifact (mean reversion in a hot sector, model misspecification).
6. Yahoo data is unaudited, and TSMC (foreign filer, 6-K) earnings dates are not yet collected.

## 6. Required for Phase 2
1. **Back-verify relationships** in each prior-year 10-K and key each pair by the first year it was disclosed.
2. **Pre-register one primary test** (supplier shock -> customer CAR[1,5]) before expanding; label the rest exploratory.
3. **Add sector-adjusted abnormal returns** (industry ETF or Fama-French; fix the factor download).
4. **Expand to 80+ firms** using XBRL customer-concentration tags to find named relationships, add placebo events, and a wild bootstrap.

## 7. Reproducing
```
python -m venv .venv && .venv/bin/pip install pandas numpy scipy statsmodels yfinance requests
export SEC_CONTACT_EMAIL=you@example.com   # SEC requires a contact in the User-Agent
.venv/bin/python scripts/fetch_filings.py AMAT LRCX KLAC ANET AVGO SWKS CRUS MRVL AMD NVDA MU COHR LITE CRWV SMCI TER
.venv/bin/python scripts/phase1_exploration/fetch_8k.py CRWV CRUS SWKS KLAC LRCX MU NVDA AAPL MSFT
.venv/bin/python scripts/build_pairs.py && .venv/bin/python scripts/phase1_exploration/event_study.py
.venv/bin/python scripts/phase1_exploration/inspect_events.py && .venv/bin/python scripts/phase1_exploration/robustness.py
```
