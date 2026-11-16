# Resume bullets (verified work only)

Every figure below comes from `RESULTS_PHASE2.txt` / `app_data/results.json`. Re-check them if you rerun the analysis.
The app has **not** been deployed publicly; do not say "live" until it is.

## Recommended entry
**Market Domino: Supply-Chain Event Study & Interactive App** (*Python, pandas, statsmodels, NetworkX, Streamlit*) — Fall 2026
- Built a dataset of 101 named supplier–customer relationships across 100 listed firms from SEC 10-K filings, storing verbatim source quotes and first-disclosure dates to prevent look-ahead bias
- Ran a pre-registered event study on 2,313 earnings announcements (3,793 announcement–link observations) using Fama-French abnormal returns, date-clustered errors, bootstrap CIs, and placebo tests; found no delayed spillover (−1.1 bp per 1-sd shock, 95% CI −5.3 to +3.1 bp)
- Developed a Streamlit app with interactive NetworkX/pyvis relationship graphs, filing citations, and event-level abnormal return charts

## One-line version
- Pre-registered event study of 2,313 earnings announcements across 100 firms linked by SEC-disclosed supply chains; Streamlit app with cited relationship graphs (null result reported honestly)

## Interview notes
- Lead with the rigor: look-ahead control, pre-registration, Holm correction, placebos.
- Expect: *"Why a null?"* → CI rules out effects above ~5 bp; many small suppliers sell to mega-caps; same-day effects exist.
- Expect: *"What was the pilot's reversal?"* → a false positive from a 284-event, uncorrected pilot that did not replicate.
- Do not claim the model "predicts" returns. Do not call it live or deployed until it is.
