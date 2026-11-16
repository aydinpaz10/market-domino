# Coverage expansion: diagnosis, targets, results

> **Point-in-time report.** Sections 1 to 6 describe the first coverage phase and section 7 the second. Current, reconciled numbers: [STATS.md](STATS.md). **Correction:** section 7 originally counted *tickers*; counting unique SEC filers (share classes of one company counted once) gives 4,171 screened of 5,679 listed companies, and 327 companies with verified relationships (209 suppliers + 130 customers, 12 in both roles).

*Phase goal: make the product useful for searches on major public companies, without padding it with unreliable or anonymous relationships.*

## 1. Why searches came back empty

An audit of 156 well-known public companies (`exposure_pilot/data/probe_companies.csv`: mega-cap tech, retail, consumer, autos, aerospace, pharma, energy, telecom, media, finance) showed three separate causes. Script: `exposure_pilot/scripts/21_coverage_audit.py`.

| Cause | Evidence |
|---|---|
| **Search only knew companies with a verified relationship.** | Only 65 of 156 probe companies (42%) were in the search index at all. The other 91, including Meta, Netflix, AMD, JPMorgan, returned "no result". No distinction was made between "researched, nothing found" and "never looked". |
| **Entity resolution dropped real relationships.** | 67% of named customers in the structured data never resolved to a ticker. 29 probe companies were hiding in the unresolved pile ("Walmart Inc And Its Affiliates" ×27, "Affiliatesof CVS Health", "Optum Rx", "Ameri Source Bergen", "Toyota Motor Corporation"). |
| **Extraction misses.** | Scanning all cached filings for probe companies near a percentage found 412 likely customer statements. Only 34% were captured by the old pipeline (verified or lead). Of the 272 missed: about 38% looked extractable as a per-customer percentage (patterns the prose reader lacked), 25% were documented customers with no percentage, and the rest were correctly not percentage relationships (receivables, thresholds, suppliers rather than customers, aggregates). Script: `20_mention_scan.py`. |

Companies that are large (Meta, Netflix, Visa, Disney) usually do not name customers in their own 10-Ks, so "no verified relationships" is often the honest answer. The product now says so instead of showing nothing.

## 2. Targets and results

| Target | Before | After | Met? |
|---|---|---|---|
| Every listed company returns an answer (relationships or a status) | 42% of probe set | **100%** of 155 listed probe companies, 7,291 searchable companies | **Yes** |
| Search finds companies by ticker, full name and alias | not tested | **376 of 376** automated checks (156 companies; Google, Facebook, Coke, Wal-Mart, Booking.com...) | **Yes** |
| Probe companies with verified or documented relationships | 42% (verified only) | **61%** (82 verified, 13 documented) | Partly (target 70%) |
| Capture of likely customer statements (412) | 23% verified, 34% incl. leads | **37% verified, 39% incl. documented** | No (target 65%) |
| Independent supply links found (100, event-study set) | 50% verified (core) | **67% verified, 70% with documented** | Improved |
| Precision of anything shown as verified | 90–100% (small samples) | See section 4: 88–94% on new tiers, honest small-sample caveats | Borderline, disclosed |
| Documented relationships kept separate and never in calculations | n/a | Separate file, page, UI section; automated tests assert it | **Yes** |

The two unmet coverage targets are real limits of the data: most large companies do not disclose named customers with revenue shares, and at ~10% disclosure thresholds many supplier-customer links never appear in a filing. The remaining gap is mostly filings we have not processed (see section 6).

## 3. What was built

- **Resolver v2** (`resolve_v2.py`): affiliates, subsidiaries, brand and spelling variants (Optum to UnitedHealth, Caremark and Aetna to CVS, AmeriSource Bergen to Cencora), aggregate and ambiguity refusal, benign-remainder rule for prefixes. Every match records *how* it matched, and the UI shows "Named in the filing as ... matched to ...".
- **Prose extractor v3** (`prose_extract3.py`): percentage rows with dollar amounts in between, single-customer "aggregate" phrasing, vendor-direction guard, plus a separate **documented-relationship extractor** for named customers with no percentage ("our customers include ...", "X, our largest customer") with guards against biographies, prospects, marketplaces, payment cards and customers of a subsidiary.
- **Customer-centric discovery** (`22_customer_discovery.py`): full-text search for 156 major companies named as customers. It found 2,943 filers; only **316 were new** (75 MB, downloaded with your approval). Universe: 3,786 annual reports.
- **Fiscal-year label fix** (`fyfix.py`): a 52/53-week year ending January 1 to 7 is labeled with the prior year (found by the blind reviewer; affected 4 pair-years in 3 suppliers of the frozen core, now corrected).
- **Search index of 7,291 listed companies** with aliases and statuses (verified / documented / limited disclosure / none found / not yet researched), a status page for companies without relationships, a documented-links page, and a "name matched" note on evidence.
- **Release gate** (`release_gate.json`): new tiers enter the product only after passing their holdout.

## 4. Validation (independent holdouts, two reviewers)

Every sample excluded all previously reviewed pairs. Reviewer 1 was me; reviewer 2 was a separate agent that saw only a packet with no tier or method and could not see my labels. Disagreements were resolved conservatively (an "incorrect" from either reviewer wins; correct vs unverified becomes unverified). Raw labels: `v8_*` and `v9_*` in `exposure_pilot/data/`; merged table `v8v9_review_merged.csv`.

| Tier | First holdout (before fixes) | Fresh holdout (after fixes) | Decision |
|---|---|---|---|
| New verified, name matched (XBRL, text-confirmed) | 26/32 = 81% | 7/8 = 88% | Included, **text-confirmed rows only**. Five errors in the first sample were a fiscal-year label bug (fixed), a product-revenue-only basis, app-store payment processing and a coincidental "100%" match (the last three excluded by name). XBRL-only rows are excluded because reviewers cannot audit them from text (12 of 16 had no excerpt). |
| New verified, read from text | 26/30 = 87% | 24/24 = 100% (pooled 93%) | Included as "Verified · read from text" with a vendor-direction guard. |
| Documented (no percentage) | 47/58 = 81% | 44/50 = 88% (95% CI 76 to 94%) | Included in a separate tier; excluded the specific errors found. |

**Caveats, stated plainly.** Both reviewers are AI models. The fresh samples are small (8, 24 and 50 items), so the confidence intervals are wide. The fixes after the first holdout were designed from its errors, so only the fresh samples count as out-of-sample. Known remaining error classes in documented links: a name that matches a different listed company (for example "Frontline"), a platform mentioned as a sales channel, and a customer of an affiliate described in the filing. Four of 218 reviewed rows had a wrong ticker.

### Human review checkpoint (pending)

`exposure_pilot/human_review/human_audit_sheet.csv` holds 60 items stratified across verified (core, name-matched, read-from-text), documented and leads, each with the excerpt and SEC link. Fill the verdict column and run `exposure_pilot/scripts/30_ingest_human_review.py` to get precision per tier. Until that is done, the Method page says the audit is pending.

## 5. What did not change

The verified v1 core (`exposure_core.csv`, 222 relationships) is frozen; its only change is the fiscal-year label correction for 4 pair-years. The event study, research outputs, previous review samples and every data-integrity check are preserved and extended (`npm run test:data`, `node scripts/check-search.mjs`).

## 6. What remains, and the decision for you

| Item | Detail |
|---|---|
| **4,127 listed companies are "not yet researched"** | We have not processed their own filings. Processing every remaining Nasdaq and NYSE operating company would be about 3,100 filings, roughly 740 MB, around 25 minutes at the SEC's fair-use rate. Expected yield for verified percentages is low (they did not match our concentration queries), but it would turn "not yet researched" into "researched: none found" or "documented" for most of them. **Not run: needs your approval.** |
| Human audit | 60-item sheet ready. |
| Recall ceiling | Large companies rarely name customers, so their relationships live in other companies' filings. More recall needs a wider supplier universe, not a better extractor. |

---

## 7. Phase 2: screen the whole universe, publish only what has evidence

**Product rule (changed on request):** search, autocomplete and the explorer list a company only if Market Domino holds **at least one verified relationship or one documented named-customer relationship** involving it, as supplier or as customer. The complete listed universe is kept internally (`exposure_pilot/data/universe_status.csv`, never published) for research. Unverified leads never make a company searchable, and leads that duplicate a verified or documented pair are removed from the leads page. The earlier "status pages" for companies without evidence were removed.

A company can be searchable because *other* companies disclose it. Walmart is searchable through 41 suppliers that name it as a major customer, although Walmart's own filings name no customers with revenue shares; the page says so.

### What was screened

| | Count |
|---|---|
| Listed companies in the research universe (Nasdaq and NYSE operating companies, counted as unique SEC filers; 7,290 tickers) | 5,679 |
| **Screened** (the company's own latest annual report was read, unique filers; 5,280 tickers) | **4,171** (73%) |
| Not screened | 1,508 filers (the 1,919 tickers with no US 10-K since June 2025 include foreign private issuers, funds and shells) |
| Annual reports read in total | 4,801 |
| Screened but with no relationship evidence (internal only, not searchable) | 4,171 screened minus those with evidence (see STATS.md) |
| **Searchable** (verified or documented relationship exists) | **429** (327 verified, 102 documented-only) |
| Searchable only through other companies' filings (own report not read) | 49 |

Expansion run: 4,131 submissions lookups to find each unprocessed company's latest 10-K, then about 1,000 unique annual reports downloaded (about 300 MB), after deduplicating by SEC filer ID. **The first pass counted 2,212 filings because share classes, warrants and preferreds of the same company each looked like a separate filer; those duplicates inflated the sample and were removed.** Documented relationships grew from 106 to 127 and verified pairs stayed near 321 (new pairs +13, offset by pairs held back or removed by the new guards). Most newly screened companies simply disclose no named customers.

### Validation of the expansion

Holdout v10 (101 rows, two reviewers) on relationships from the newly screened companies: 77%, 73% and 80% precision before fixes (new XBRL pairs, text-read pairs, documented). The errors fell into classes that were then guarded: percentages of *U.S. gross revenue* or product revenue only, acquired companies mistaken for customers, "less than 10%" thresholds, vendors mistaken for customers (retailers' brands), customers of a distributor, custodians and sales platforms. After the guards, every relationship the new filings contribute (12 verified XBRL pairs, 4 text-read, 19 documented) was individually reviewed: **32 of 32 correct by two-reviewer consensus**, plus 3 more reviewed by one reviewer. The guards were written from those same items, so this is a complete audit of the added data, not an out-of-sample estimate. Pairs two reviewers could not audit from the evidence shown (28) are **held back** from the verified tiers (`holdback_unverified.csv`).

### Tests (all pass)

- `node scripts/check-data.mjs`: 321 verified pairs; every text-confirmed point's excerpt contains its figure; every searchable company has verified or documented evidence; company files match the index exactly; leads-only companies are not searchable; documented rows carry no percentage and never duplicate verified pairs; the internal universe file is not published; Walmart, Amazon and Home Depot are searchable through suppliers.
- `node scripts/check-search.mjs`: 389 checks. The 95 probe companies with evidence are found by ticker, full name and alias; the 61 without evidence are correctly absent; exact ticker and exact company name rank first (`WMT`, `walmart`, `ford` returns Ford, `T` returns AT&T); nonsense queries return nothing.
