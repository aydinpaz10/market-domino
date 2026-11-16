#!/usr/bin/env bash
# Reproduce the full analysis. Requires: python3, internet, and SEC_CONTACT_EMAIL (SEC fair-access policy asks for a contact).
# Steps 1-5 depend on live SEC search results, so a rerun can discover slightly different pairs. The committed files in data/
# (pairs, events, placebo events) and app_data/ let you rerun from step 8 onward and reproduce the reported numbers exactly (seeded).
set -euo pipefail
: "${SEC_CONTACT_EMAIL:?Set SEC_CONTACT_EMAIL=you@example.com first}"
PY=${PY:-python3}
$PY scripts/fetch_filings.py $($PY scripts/universe.py)   # 1. latest 10-K per firm in the semiconductor/hardware universe
$PY scripts/discover.py                                    # 2. named-customer disclosures in that universe
$PY scripts/discover_fts.py                                # 3. SEC full-text search across 34 large customers (other industries)
$PY scripts/build_pairs.py                                 # 4. Phase 1 hand-verified semiconductor pairs (quotes asserted verbatim)
$PY scripts/build_pairs2.py                                # 5. curated Phase 2 pair list
$PY scripts/backverify.py                                  # 6. first public disclosure date per pair (all 10-Ks since 2017)
$PY scripts/fetch_8k2.py                                   # 7. earnings-release timestamps (8-K Item 2.02)
$PY scripts/get_factors.py                                 # 8. Fama-French factors + SMH
$PY scripts/build_events2.py                               # 9. abnormal returns around each announcement
$PY scripts/placebo.py                                     # 10. placebo events
$PY scripts/analyze2.py > RESULTS_PHASE2.txt               # 11. pre-registered tests -> app_data/results.json
$PY scripts/prep_app_data.py                               # 12. compact data for the app
cp RESULTS_PHASE2.txt app_data/ && cp docs/PHASE2_RESULTS.md app_data/
echo "Done. Launch the app with: streamlit run app.py"
