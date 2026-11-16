# Iteration 2: closing the coverage gap (prose extractor, tighter rules, wider universe)

> **Point-in-time report (iteration 2 and the first screener build).** Figures below were correct for that phase and have been superseded. Current, reconciled numbers and definitions: [docs/STATS.md](../../docs/STATS.md).


*Follow-up to [PILOT_REPORT.md](PILOT_REPORT.md). Still no interface. The event study is untouched.*

## 1. Verdict

**Better, still not comprehensive. Accuracy is solid for the XBRL layer and mediocre for the new prose layer. Recall rose from about 50% to about 65% but is below the 80% bar, and the "many customers with many dependents" bar is also not met.** Recommendation: build nothing yet. Decide between (a) one more extraction iteration or (b) a narrower first product built on the verified core (section 6).

| Criterion | Pilot | Iteration 2 | Bar | Status |
|---|---|---|---|---|
| Recall vs independent event-study pairs (suppliers in universe) | 46/92, about 50% | **64/99, about 65%** (66/99 any tier) | 80% | Not met |
| Precision, XBRL resolved tiers | 90% (Tier A, n=29) | **100% (13/13 decisive; CI 77–100%)** | 90% | Met, small n |
| Precision, XBRL named-unresolved (A2) | not separated | **81% (17/21; CI 60–92%)** | 90% | Not met |
| Precision, prose resolved (P_A) | n/a | **73% (22/30; CI 56–86%)** on the last fresh holdout | 90% | Not met |
| Customers with 3+ dependents | 16 | **23** (extended set) | 50 | Not met |
| Multi-year tracking | 78% with 3+ years | not re-measured for the 724 new filers | 70% | Unchanged (pilot result) |

## 2. What changed

1. **Universe widened** with 12 new full-text phrasings: 724 new filers, **3,470 total** (2,746 + 724). The new filings were downloaded from SEC.gov one by one, with no bulk datasets.
2. **Prose extractor** (`scripts/prose_extract.py`). It reads the visible 10-K text and recovers statements such as "Walmart accounted for 24% of our revenue", including "respectively" lists, year-matched lists ("14%, 12% and 12% in 2025, 2024 and 2023"), appositives, and major-customer tables. It runs on all 3,470 cached filings with no network access.
3. **Rules v5** (`scripts/05b_quality_v5.py`) for XBRL rows. These add role words (Lender, Contractor, Tenant), end-market and category words, footnote-suffixed labels, sub-5% and non-positive percentages, and a stricter policy for names with no ticker. Names with no ticker are now a separate tier (A2) instead of being counted as Tier A.
4. **Prose filters:** geography and self-references; wrong-year statements (the sentence's year must match the filing's period); aggregates ("top three ... combined"); segment, product and end-market wording; threshold-only wording ("more than 10%"); acquired-company wording; and name lists where the match is only the tail of the list.
5. **Unification** (`scripts/11_unify.py`): XBRL and prose rows are merged by supplier, customer and year. XBRL wins where both exist.

## 3. Recall: what the extractor now finds, and what it never will

Of the 99 independently found event-study pairs whose supplier is in the universe, 64 are recovered at a high tier and 66 at any tier. The remaining pairs are mostly **not extractable as a single customer's percentage**:

- **Aggregates.** Mattel, Take-Two, and Armstrong World disclose "our three largest customers ... 42%" or "each exceeded 10%" without a per-customer figure.
- **Threshold-only statements** ("more than 10%").
- **Names the extractor cannot attach** to a percentage in an unusual sentence.

So 65% understates what is *disclosed* but overstates nothing: a few more pairs could be recovered with more patterns, but the ceiling is well below 100% because companies often decline to give per-customer numbers.

Recall peaked at 71/99 (72%) with the first prose version and fell to 64/99 (65%) as precision fixes were added, because each fix also removed some true rows. That is the trade-off in this method: the first prose version reached about 72% recall at roughly 60% precision, and the final one is about 65% recall at about 73%.

## 4. Accuracy: how it was measured

Four stratified samples were reviewed, each excluding every earlier-reviewed pair:

| Sample | n | Purpose |
|---|---|---|
| Pilot review (iteration 1) | 100 | original rules |
| Pilot holdout (iteration 1) | 60 | after v4 rules |
| v5 | 80 | first look at unified tiers; used to find error classes |
| v6 | 60 | fresh holdout after v5 fixes |
| v7 | 40 | fresh holdout: prose resolved and XBRL named-unresolved only, after more prose fixes |

Two reviewers labeled every row: me, and a **separate subagent that saw only a packet with no tier or source and no access to my labels**. Agreement was high: kappa 0.94 (v5), 0.83 (v6), 1.00 (v7); 100% agreement on every item both called decisive.

The blind reviewer caught two errors I had missed (Nike and Crocs as Shoe Carnival's *suppliers*, not customers), and I corrected my labels. **Both reviewers are AI.** A human audit of about 50 items is still advisable before public claims.

Precision on the fresh holdouts (decisive items only; Wilson 95% CIs):

| Tier | Primary | Blind |
|---|---|---|
| XBRL resolved (A+B), v6 | 13/13 | 15/15 |
| XBRL named-unresolved (A2), v6+v7 | 17/21 (81%) | 15/19 (79%) |
| Prose resolved (P_A), v7 | 22/30 (73%) | 22/30 (73%) |
| Prose resolved (P_A), v6, older rules | 12/20 (60%) | 12/20 (60%) |
| Prose named-unresolved (P_U), v6 | 4/9 (44%) | 5/10 (50%) |

**Caveats on these numbers:**

- The XBRL resolved tier has few holdout items. Its 100% comes from 13–15 items; the lower CI bound is 77–80%.
- After the v7 sample I applied one more round of prose fixes (list-tail names, end-market and joint-venture wording, fiscal-year edge cases). In-sample, 39 of 45 surviving prose-resolved items across all samples are correct (87%). **That is not an out-of-sample estimate.** No fresh sample followed those fixes, so I treat the prose layer as roughly 73–85% until a new holdout says otherwise.
- Remaining prose error classes: the wrong year inside a multi-year sentence, own joint ventures and segments, brand/supplier confusion in retailers (Nike at Shoe Carnival), aggregates with unusual phrasing, and end-market labels that match a ticker.

## 5. Coverage

| Set | Suppliers | Customers | Supplier-customer pairs | Pair-years | Customers with 3+ / 5+ dependents | Median % | Pairs at or above 25% in any year |
|---|---|---|---|---|---|---|---|
| **Core**: XBRL tiers A+B, resolved to a ticker | 141 | 105 | 222 | 534 | 18 / 7 | 17.0 | 66 |
| **Extended**: core + XBRL named-unresolved + prose resolved | 251 | 261 | 432 | 897 | 23 / 13 | 17.0 | 135 |

Compare with the pilot's 213 suppliers and 391 relationships: the extended set is about 18% larger in suppliers and 10% larger in relationships. The wider universe and the prose extractor added rows, but the tighter rules removed many that the pilot had counted.

Only filings that mention a customer concentration at all can contribute. The most-covered customers are the usual large retailers, wholesalers and OEMs, which makes the data useful for dependents-of-X questions about those names and thin for most others.

## 6. What this supports

**Supported now (core set):** a screener and exposure explorer for the roughly 140 suppliers and 105 resolved customers in the core set, with each percentage tied to a filing quote and an "unknown / not covered" state.

**Not supported:** a "search any company" product that promises to list all of a company's major customers. Recall is about 65%, the prose layer is not at 90% precision, and few customers have enough dependents for a meaningful "who depends on this company" page.

Options:

1. **One more extraction iteration (recommended if you want the broad product):**
   - Add per-customer patterns for the remaining sentence shapes.
   - Add a supplier-vs-customer check for retailers.
   - Run a fresh 60-item holdout on the final prose rules.
   - Widen the universe again (all 10-K filers with XBRL concentration facts, which needs a bulk SEC dataset, so ask first).
2. **Narrower first product:** a screener on the core set only, labeled "disclosed customers above 10% of revenue" with coverage stated plainly. Accurate enough today.
3. **Stop here** and use the pilot, the iteration reports and the event study as the portfolio piece.

## 7. Screener built on the core set

After review the narrow option was chosen. `views/exposure.py` is a second page of the Streamlit app (the event study is the other page, unchanged apart from moving to `views/event_study.py`). Data: `exposure_pilot/app_data/exposure_core.csv`, built by `scripts/15_build_app_data.py` from XBRL tiers A and B only (resolved customers). Two Duolingo rows (Apple, Alphabet) were removed by hand because the figures are app-store payment processing, not customers, which brought the core to 141 suppliers, 222 relationships. The page states its scope and limits at the top and in a *Coverage & limits* tab, flags 28 pairs whose newest filing year is not in the data, and does not claim completeness.

## 8. Not done

- Multi-year panel and consistency checks were not rerun for the 724 new filers; the pilot's tracking result stands for its 205 suppliers.
- No fresh holdout after the last prose fixes.
- No human audit.
- The screener is limited to the core set; the broader extended set (prose rows, unresolved names) is not exposed in the interface.

## 9. Reproducing

```bash
export SEC_CONTACT_EMAIL=you@example.com
python exposure_pilot/scripts/01b_discover_more.py           # widen universe
python exposure_pilot/scripts/02_extract_all.py exposure_pilot/data/candidates_ext.csv exposure_pilot/data/extract_ext.jsonl 1
cat exposure_pilot/data/extract_latest.jsonl exposure_pilot/data/extract_ext.jsonl > exposure_pilot/data/extract_latest2.jsonl
python exposure_pilot/scripts/03_resolve.py exposure_pilot/data/extract_latest2.jsonl exposure_pilot/data/relationships_latest2.csv
python exposure_pilot/scripts/05b_quality_v5.py exposure_pilot/data/relationships_latest2.csv exposure_pilot/data/relationships_v5.csv
python exposure_pilot/scripts/09_prose_run.py exposure_pilot/data/candidates_all.csv exposure_pilot/data/prose_latest.jsonl
python exposure_pilot/scripts/11_unify.py
python exposure_pilot/scripts/15_build_app_data.py   # screener dataset
streamlit run app.py
```

Review packets, both reviewers' labels, and the merged review table are in `exposure_pilot/data/v5_*`, `v6_*`, `v7_*` and `v5v6v7_review_merged.csv`.
