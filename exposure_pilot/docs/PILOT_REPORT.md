# Customer-Exposure Pilot: Is the data good enough to build a "Who depends on this company?" platform?

> **Point-in-time report (pilot).** Figures below were correct for that phase and have been superseded. Current, reconciled numbers and definitions: [docs/STATS.md](../../docs/STATS.md).


*Pilot report. No interface was built. The earlier event study is preserved untouched in the rest of this repository.*

## 1. Verdict

**Conditional go. Accuracy and multi-year tracking pass; coverage does not yet.**

| Question | Result | Verdict |
|---|---|---|
| Are the extracted relationships accurate? | Tier A (named, text-confirmed, revenue-based): **90% precise** on a fresh holdout, 95% CI about 74–96%, confirmed by two independent reviewers | **Pass** |
| Can concentration be tracked across years? | 78% of relationships have 3+ fiscal years; 93.5% identical when the same year appears in two filings | **Pass** |
| Is coverage comprehensive enough for "search any company"? | 213 suppliers, 391 relationships. Recall against an independent benchmark is **about 50%** | **Not yet** |

What this supports today: a **screener and exposure explorer for the covered set**, with every number tied to a filing quote, and an honest "not covered / not disclosed" state. What it does not yet support: a claim that a search for any company returns *all* its major customers or dependents.

**Recommendation:** do not build the interface yet. First run one more data iteration (about 1–2 weeks of work) to close the coverage gap: add a prose-based extractor alongside the XBRL one, harden the label filters, and widen the universe. If coverage then reaches the thresholds in section 8, build the interface.

## 2. What was done

1. **Universe.** SEC full-text search with 8 customer-concentration phrasings over 10-Ks filed June 2025 to November 2026, split into date slices. Result: **2,746 distinct filers** (latest 10-K each), ranked by how many phrasings matched.
2. **Extraction.** All 2,746 filings were parsed as inline XBRL. For each fact tagged *ConcentrationRiskPercentage* under a customer or supplier concentration context, the pipeline reads the named member (the customer), the percentage, the period, and what the percentage is a share of (revenue, receivables, and so on).
3. **Association check.** The XBRL context itself binds a percentage to a customer, so the check is corroboration: the customer name and the same number must appear together in the filing's visible text. Result: `confirmed` or `structured_only`.
4. **Resolution.** Customer names were matched to SEC tickers (exact, prefix, or a hand-written alias list). Unmatched names stay as named entities.
5. **Quality tiers** (after the first review): A = named, passes label rules, revenue-based, total-company (not segment), annual, text-confirmed. B = same but resolved to a ticker without text confirmation. C = unconfirmed and unresolved. Everything else is excluded.
6. **Review** of two samples by two reviewers (section 4). **History**: up to four prior 10-Ks for each supplier with a Tier A/B relationship (820 filings) to test multi-year tracking.

## 3. Coverage

**Extraction funnel (latest 10-K per filer):**

| Stage | Filings | Share |
|---|---|---|
| Candidate filings | 2,746 | 100% |
| Parsed (31 had no XBRL data to read) | 2,746 | 100% |
| Any customer-concentration fact | 1,307 | 47.6% |
| At least one *named* customer fact (any basis) | 388 | 14.1% |
| Tier A/B: usable named, revenue-based, total-company | **213** | 7.8% |

Filings matched by only one search phrasing yielded named customers 10.9% of the time versus 15 to 18% for those matched by two to five phrasings, so ranking helped but did not change the picture. Most filers disclose *anonymous* customers ("Customer A"), which is allowed.

**Usable relationships (Tier A/B, latest filing):**

| Measure | Count |
|---|---|
| Unique suppliers | 213 |
| Unique customers (named entities) | 280 |
| Supplier–customer relationships | 391 (342 Tier A) |
| Relationship-years in the latest filings | 921 |
| Relationships with a usable revenue percentage | 391 (all, by definition of the tier) |
| Customers resolved to a listed ticker | 200 relationships, 95 distinct tickers (51%) |
| Median share of supplier revenue | 16.5% |
| Relationships at or above 25% / 50% of revenue | 111 / 32 |
| Customers with 3 or more dependents / 5 or more | 16 / 6 |

**Most-depended-on customers:** Walmart 22 dependents, McKesson 12, Amazon 12, Cardinal Health 12, Cencora 8, Home Depot 7, General Motors 4, Verizon 4, Lowe's 4, PACCAR 4.

**Industries (supplier SIC groups):** pharmaceuticals 86 relationships, electronic equipment 55, transport equipment 36, oil and gas 30, business services 20, instruments 19, investment/real estate 19, food 15.

## 4. Accuracy

### 4.1 Method
Reviewers judged each claim ("supplier S says customer C was P% of revenue in fiscal year Y") against the filing text as **correct** (specific named customer, right percent, year and base), **incorrect**, **ambiguous**, or **unverified** (looks right, no text found). **Both reviewers were AI models, not human domain experts.** The primary reviewer was Claude (this session). The second reviewer was a separate Claude subagent that never saw the first reviewer's labels. Labels are in `exposure_pilot/data/` (`review_labels_*.csv`, `holdout_labels_*.csv`) so a human can audit any item.

### 4.2 First sample (100 items, original extraction rules)
Stratified from 837 latest-year named relationships: 80 from the "clean" pool, 10 receivable-based, 10 segment-level.

| Reviewer | Correct | Incorrect | Ambiguous | Unverified | Precision of the clean pool |
|---|---|---|---|---|---|
| Primary (all 100) | 51 | 26 | 8 | 15 | 57% (strict) to 68% |
| Blind (all 100) | 59 | 28 | 11 | 2 | about 62% |

Agreement: 82% exact, Cohen's kappa 0.71, and **100% on every item where both reviewers were decisive (77 of 77)**. The disagreements are almost all about the "unverified" bucket.

**Error classes among the incorrect and ambiguous items:**

| Class | Count (of 34) | Example |
|---|---|---|
| Anonymous label passed as a name | 16 | "Dealer C", "Purchaser C", "Large Customer2" |
| Category, geography or market group, not a customer | 5 | "Generics Customers", "U.S. Market", "Service Providers" |
| Two customers merged / group with subcontractors / managed fund | 4 | "Ferguson Enterprises And Core And Main" |
| Supplier concentration presented as customer | 2 | "Third Party Vendors" |
| Segment share shown as total-company share | 1 | Target at 9.8% of one segment |
| Garbage member | 2 | "Consolidated Total" |
| Other (not verifiable, XBRL-only name, spurious segment flag) | 4 | |

This is mostly a *label-filtering* problem, not a data-extraction problem, and it is fixable with rules.

### 4.3 Holdout after new rules (60 fresh items, never used to write the rules)

| Tier | n | Primary reviewer | Blind reviewer | Notes |
|---|---|---|---|---|
| **A** (text-confirmed) | 30 | 26 of 29 verifiable correct = **90%** (CI 74–96%) | 27 of 30 = **90%** (CI 74–97%) | Strict (both say correct): 87% |
| **B** (ticker, no text confirmation) | 15 | 7 of 7 (8 unverified) | 13 of 15 = 87% (CI 62–96%) | Names exist only in XBRL, not prose |
| **C** (unresolved, unconfirmed) | 15 | 3 of 9 = 33% | 9 of 15 = 60% | **Exclude** |

Both reviewers flagged the **same 9 incorrect items**: "Lease Agreements", "Manufacturing Light", "Veteran Education Benefits", "GPO Members", "Top Ten Directories", "Large Defense Primary Contractor1", "One Lender", "Customera", and one filer sign error ("Ares Energy" extracted as −20% where the filing says +20%). All are category or anonymous labels or a sign, so rule-fixable. A rule to take absolute values and a larger category stoplist should move Tier A to roughly 95%; that needs a fresh sample to confirm.

**Caveats:** the holdout comes from the same universe, so it measures precision, not recall; reviewers are AI; the 8 to 15 "unverified" items per sample mean true precision lies in a range; the new rules were written after seeing the first sample, but the holdout was drawn afterward from items not previously reviewed.

### 4.4 Missing information and ambiguous cases
- **XBRL-only names.** In some filings the customer is named only in the XBRL label while the prose says "Customer A" (e.g., Intel's Dell, Lenovo and HP; Onto's TSMC). The data are filer-reported but cannot be text-confirmed. These sit in Tier B and should be labeled as such.
- **Customer groups.** Walmart *and affiliates*, "Boeing and subcontractors", "Genentech and Roche Group". The percentage covers the group.
- **Basis.** About 27% of named facts are shares of *receivables* or another non-revenue base, and 14% are segment-level. They are filtered out of Tiers A/B; showing them would mislabel exposure.
- **Percent below the 10% threshold** is sometimes disclosed (e.g., 6.7%) but is not reliably reported, so absence does not mean "under 10%".

## 5. Multi-year tracking

Of 213 suppliers, 205 had prior 10-Ks fetched (820 filings, up to four per company); each filing reports up to three fiscal years, giving fiscal years **2019 to 2026**.

| Measure | Result |
|---|---|
| Relationships tracked | 391 |
| Observed for 2 or more fiscal years | 88.0% |
| 3 or more years / 5 or more years | 78.3% / 54.7% |
| 3 or more consecutive / 5 or more consecutive | 76.7% / 51.7% |
| Pairs with an internal gap (missing a year between observed years) | 7.8% |
| Same pair-year reported in two filings (1,111 pair-years): identical | 92% (93.5% after removing collisions) |
| Within 0.5 percentage points | 95% |
| Differ by more than 1 point | 42 of 1,060 clean pair-years |
| Year-over-year change: median / share above 10 points | 2.0 points / 8.5% |
| Chains with more than one label spelling | 21 (5.4%) |
| Earlier customers an exact-name key would fail to relink | 3 of 144 (2%) |

**Interpretation:** tracking works. Year-to-year reports agree, label drift is small (resolving names to tickers handles most of it), and the observed changes look economically plausible. Three issues remain:
1. **Left censoring by the 10% rule.** If a customer falls under 10% it vanishes; we cannot tell 8% from 0%. This matters for trend charts.
2. **Member collisions.** 81 pair-years (20 suppliers, e.g., a university with multiple "Title IV" categories) map several different metrics onto one key. The key must include the benchmark/member, not only the customer name.
3. **Disagreements in a few filings** (e.g., Republic Airways to United: 30% vs 97%) come from different bases within the same filer's tagging; these need a per-fact basis field, which the data already carries.

## 6. Recall (what we are missing)

The 101 relationships from the earlier event study were found independently by text search for 34 large named customers. Of the **92 that the supplier itself disclosed and whose supplier was in this pilot's universe, only 46 (50%) appear in Tier A/B.**

| Why a relationship was missed (46) | Count |
|---|---|
| Filer tags *other* customers in XBRL but not this one (the name lives in prose) | 38 |
| Filer has no customer-concentration facts in XBRL at all | 7 |
| Found but excluded by a quality rule (segment-level) | 1 |

For 40 of the 46, the filing text does name the customer with a percentage. A hybrid trick (match an anonymous XBRL percent to the percentage printed next to a name) recovered about 19, but several were coincidences or aggregates (e.g., Take-Two's top five customers combined at 80.6%), so it is not reliable. **A prose-based extractor is required for full coverage.**

*The benchmark is biased toward big-name customers, which is exactly the "who depends on Walmart/Apple/Home Depot" use case, so the 50% figure matters.*

## 7. Other risks
- **Disclosure is selective.** Companies need disclose only customers over 10% of revenue and often anonymize them. Large suppliers (Apple, Microsoft) name few customers, so "who are X's customers" is weaker than "who depends on X".
- **Customers vs. distributors.** Many named "customers" are wholesalers (McKesson, Cardinal) or retailers, not end customers. State this on screen.
- **Resolution.** 49% of relationships have customers that are private, foreign or unmatched; they stay as named strings.
- **Survivorship.** The universe is built from companies that filed recently; delisted companies' history is missing.
- **Discovery bias.** Text-search candidates favor firms that discuss concentration; coverage of firms outside that pool is unknown.
- **Reviewers are AI.** A human audit of a subset is advisable before publishing accuracy numbers.

## 8. Decision criteria and next steps

**Pass/fail against criteria set before building:**

| Criterion | Target | Pilot | Status |
|---|---|---|---|
| Tier A precision | 90% or higher | 90% (CI about 74–96%) | **Met** |
| 3+ year tracking | 70% or higher | 78% | **Met** |
| Cross-filing consistency | 90% or higher | 93.5% | **Met** |
| Recall vs. independent benchmark | 80% or higher | about 50% | **Not met** |
| Customers with 3+ dependents | 50 or more | 16 | **Not met** |

**Recommended next iteration (before any interface):**
1. **Add a prose extractor** for named customers with percentages (the method used in the event study), validated against the XBRL facts; target recall of 80% or higher on the benchmark.
2. **Harden label rules** (category stoplist, absolute value, anonymous patterns) and re-measure on a new 60-item sample; target 95% precision for Tier A.
3. **Widen the universe** beyond the concentration-phrasing pool (all 10-K filers via date-sliced search or the SEC's financial-statement notes data sets). Ask for explicit permission before downloading the large files.
4. **Fix the key** to include benchmark/member and resolve names to tickers with a fuller alias table.
5. **Human audit** of about 50 items, to replace the AI-only review.

**What the interface should and should not claim once built:** every figure links to its filing quote; each customer page shows a coverage note ("named customers disclosed by filers we cover; undisclosed customers not shown"); revenue-at-risk is first-order arithmetic on disclosed shares only, never a price forecast; confidence tier shown beside each relationship.

## 9. Reproducing the pilot

```bash
export SEC_CONTACT_EMAIL=you@example.com
python exposure_pilot/scripts/01_discover.py          # candidate universe (SEC full-text search)
python exposure_pilot/scripts/02_extract_all.py exposure_pilot/data/candidates.csv exposure_pilot/data/extract_latest.jsonl 1
python exposure_pilot/scripts/03_resolve.py           # customer names -> tickers
python exposure_pilot/scripts/05_quality.py           # label rules and tiers
python exposure_pilot/scripts/04_sample.py            # first review sample (run before 05 to reproduce)
python exposure_pilot/scripts/06_holdout.py           # holdout sample
python exposure_pilot/scripts/07_history_list.py      # prior 10-Ks, then 02_extract_all.py on history_candidates.csv
python exposure_pilot/scripts/08_panel.py             # coverage and tracking metrics
```
Raw filings (about 800 MB) and intermediate extraction files are not committed; scripts re-download them. Review labels, packets, tiered relationship tables and metrics are committed.
