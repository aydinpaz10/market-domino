# Human audit checkpoint

`human_audit_sheet.csv` has 60 items sampled across everything the public site can show: verified (v1 core), verified name-matched (XBRL), verified read-from-text, documented (no percentage), and unverified leads. Each row has the claim, the filing excerpt and a link to the SEC filing.

Fill in `YOUR_VERDICT` with `correct`, `incorrect` or `unsure`, optional notes, then run:

```bash
.venv/bin/python exposure_pilot/scripts/30_ingest_human_review.py
```

That prints precision per stratum with confidence intervals and writes `human_audit_results.json`. All accuracy figures in the product so far come from two AI reviewers (one blind); this sheet is the human check that is still pending.
