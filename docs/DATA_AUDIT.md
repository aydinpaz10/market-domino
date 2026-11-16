# Public data audit

Script: `exposure_pilot/scripts/35_audit_public_data.py` (add `--network` to fetch every SEC link). Result of the last run: `docs/data_audit_result.json`.

| Check | What it verifies | Result |
|---|---|---|
| Directionality | The cited filing belongs to the **supplier** (its CIK in the SEC URL equals the supplier's filer ID) for every verified, documented and lead row; no self-relationships; no pair present in both directions; vendor wording before a customer name is flagged | 0 failures, 0 warnings |
| Percentages | Every figure is between 5% and 100%; every text-confirmed point's excerpt contains its percentage; latest value equals the last series point; disclosed customers of one supplier never sum above 100% in a year | 0 failures, 0 warnings |
| Fiscal years | Series strictly ascending; latest year not after the filing's year and not more than 3 years before; "not in newest filing" flag consistent; accession year plausible for the filing year | 0 failures, 0 warnings |
| SEC citations | Every URL has the EDGAR archive format and every one of the **389 distinct** filing URLs (verified, documented, leads and the event study's links) returned HTTP 200 | 0 unreachable |
| Search separation | The searchable set equals the set of companies with a verified or documented relationship; leads never add a company | consistent |
| Event study | The primary result is preserved: p > 0.05, the interval spans zero, slope unchanged at -1.1 bp | preserved (null) |

One false positive was found while writing the check: Dauch's filing says "we are a supplier to Ford", which a naive vendor-wording rule read as a direction problem. The direction is correct (Ford is the customer); the rule now ignores "supplier to".

Limits of this audit: it checks structure, consistency and citations, not whether each sentence is semantically right. Semantic precision comes from the two-reviewer holdouts described in [COVERAGE_EXPANSION.md](COVERAGE_EXPANSION.md); the human audit is still pending.
