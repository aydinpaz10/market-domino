# Coverage expansion: diagnosis, targets, results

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
