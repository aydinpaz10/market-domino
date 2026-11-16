"""Build the v2 candidate tables WITHOUT touching the frozen v1 verified core (exposure_pilot/app_data/exposure_core.csv):
  relationships_v2_all.csv       all XBRL customer facts re-tiered with resolver v2
  v2_new_verified_candidates.csv XBRL pairs that are verified-quality only because resolver v2 resolved the customer (need holdout validation)
  leads_v2.csv                   percent rows read from prose (unverified leads), resolver v2
  documented_candidates.csv      named customer relationships with NO percentage (documented-only)"""
import sys, re, json, io, contextlib, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import resolve_v2 as R2
from fyfix import fy_label
D = "exposure_pilot/data/"; EXP = len(sys.argv) > 1 and sys.argv[1] == "with_expand"
import glob
EXTR = sorted(glob.glob(D + "extract_expand*.jsonl")); PROSE = [D + "prose3_latest.jsonl"] + sorted(glob.glob(D + "prose3_expand*.jsonl"))
THRESH = re.compile(r"(less than|fewer than|under|below)\s+(?:approximately\s+)?\d+(?:\.\d+)?\s?%", re.I)
ACQ = re.compile(r"total assets|excluded from[^.]{0,90}internal control|was acquired by the company", re.I)
DIST = re.compile(r"distributors?\s+who\s+sell|who\s+sell\s+[^.]{0,80}\bto\b|custod|wallets?|private keys?|\bshops?\b|\btiktok\b", re.I)
BASISRX = re.compile(r"(?:percentage of|% of)\s+(?:our\s+)?(?:U\.?S\.?|domestic|product|segment)\s+(?:gross\s+)?(?:net\s+)?(?:revenues?|sales)", re.I)
VENDOR250 = re.compile(r"\b(vendors?|suppliers?|brand partners?|manufactured by|licensors?)\b", re.I)
# ---- quality rules from 05b (reused, not duplicated)
sys.argv = ["x", "in", "out"]; G = {"pd": pd, "re": re, "sys": sys}
exec(open("exposure_pilot/scripts/05b_quality_v5.py").read().split("d = pd.read_csv(IN")[0], G); flags = G["flags"]
v = pd.read_csv(D + "relationships_v5.csv", dtype={"cik": str})
if EXP:
    import subprocess, os
    for ef in EXTR:
        raw = ef.replace("extract_", "relationships_").replace(".jsonl", "_raw.csv")
        subprocess.run([sys.executable, "exposure_pilot/scripts/03_resolve.py", ef, raw], check=True, env={**os.environ, "SEC_CONTACT_EMAIL": "x"})
        v = pd.concat([v, pd.read_csv(raw, dtype={"cik": str})], ignore_index=True)
v["customer_name"] = v.customer_name.astype(str).str.replace(r"\.?Member$", "", regex=True).str.strip()
need = v.entity_type.eq("named") & v.customer_ticker.isna()
res = [R2.resolve2(n) if m else (None, "") for n, m in zip(v.customer_name, need)]
v["v2_ticker"] = [r[0] for r in res]; v["v2_how"] = [r[1] for r in res]
v["resolved_by_v2"] = need & v.v2_ticker.notna(); v.loc[v.resolved_by_v2, "customer_ticker"] = v.v2_ticker; v.loc[v.resolved_by_v2, "match"] = "v2_" + v.v2_how
v["flags"] = v.apply(flags, axis=1); v["entity_key"] = v.customer_ticker.where(v.customer_ticker.notna(), "name:" + v.customer_name.str.lower().str.replace(r"[^a-z0-9]", "", regex=True))
ok = (v.entity_type == "named") & (v["flags"] == "") & v.revenue_basis & ~v.segment_level.astype(bool) & v.days.between(340, 380); conf = v.verify == "confirmed"; resd = v.customer_ticker.notna()
v["tier"] = "excluded"; v.loc[ok & conf & resd, "tier"] = "A_resolved_confirmed"; v.loc[ok & conf & ~resd, "tier"] = "A2_named_confirmed"; v.loc[ok & ~conf & resd, "tier"] = "B_resolved_unconfirmed"; v.loc[ok & ~conf & ~resd, "tier"] = "C_unverified"
v.to_csv(D + "relationships_v2_all.csv", index=False)
core = pd.read_csv("exposure_pilot/app_data/exposure_core.csv"); core_pairs = set(zip(core.supplier, core.customer_ticker))
ver = v[v.tier.isin(["A_resolved_confirmed", "B_resolved_unconfirmed"]) & v.customer_ticker.notna()].copy()
EXCLUDE = {("DUOL", "AAPL"), ("DUOL", "GOOGL"),      # app-store payment processing, not customers (carried over from v1)
           ("ASMB", "GILD"),                         # holdout review: the text match was a coincidental "100%" in a tax sentence
           ("ADCT", "COR")}                          # holdout review: percentage is of PRODUCT revenue only, not total revenue
new = ver[[(s, c) not in core_pairs and (s, c) not in EXCLUDE for s, c in zip(ver.supplier, ver.customer_ticker)]].copy()
HOLD = pd.read_csv(D + "holdback_unverified.csv") if __import__("os").path.exists(D + "holdback_unverified.csv") else pd.DataFrame(columns=["supplier", "customer_ticker", "set"])
HOLD_PAIRS = set(zip(HOLD.supplier, HOLD.customer_ticker))   # pairs two reviewers could not audit from the evidence shown: not published as verified
new = new[[(a, b) not in HOLD_PAIRS for a, b in zip(new.supplier, new.customer_ticker)]].copy()
new = new[new.tier == "A_resolved_confirmed"].copy()   # text-confirmed only: XBRL-only (tier B) rows cannot be audited from text
_ev = new.evidence.fillna("")
new = new[~(_ev.map(lambda e: bool(BASISRX.search(e))) | _ev.map(lambda e: bool(THRESH.search(e))))].copy()           # percentage of U.S./product/segment revenue, or a "less than X%" threshold
new = new[[not any(n in str(sn).upper() and t == tk for n, t in [("KATAPULT", "W")]) for sn, tk in zip(new.supplier_name, new.customer_ticker)]].copy()   # holdout: "other than Wayfair" threshold wording
new["resolution"] = new.match.fillna("")
new["fy_end"] = [fy_label(pe, int(f)) for pe, f in zip(new.period_end, new.fy_end)]
new.to_csv(D + "v2_new_verified_candidates.csv", index=False)
print("XBRL: v1 core pairs", len(core_pairs), "| v2 verified-quality pairs", len(set(zip(ver.supplier, ver.customer_ticker))), "| NEW pairs (candidates for validation):", len(set(zip(new.supplier, new.customer_ticker))), "| rows", len(new))
print("  new by how resolved:", new.resolution.value_counts().head(6).to_dict(), "| newly resolved rows overall:", int(v.resolved_by_v2.sum()))

# ---- prose rows (percent + documented)
GEO = re.compile(r"\b(North|South|East|West|Western|Eastern|Northern|Southern|American|Americas?|North America|South America|Latin America|EMEA|APAC|Asia|Europe|Africa|Middle East|Pacific|China|India|Germany|Russia|Japan|Korea|Canada|Mexico|Brazil|Israel|Kingdom|States|U\.?K\.?|U\.?S\.?A?\.?|International|Domestic|Region|Country|Countries|Medicare|Medicaid|EBITDA|Segment|Acquisitions?|Market|PBM|BOP|Government|Federal|State|City|County|Department|Ministry|Customer|Distributor|Revenue)\b", re.I)
def year_ok(p, period):
    py = int(str(period)[:4]); mo = int(str(period)[5:7]); ry = p.get("ref_year"); dates = p.get("dates") or []; ys = p.get("years") or []
    if ry: return ry == py or (mo <= 2 and ry == py - 1)
    if dates: return max(dates) == py
    if ys: return max(ys) == py or (mo <= 2 and max(ys) == py - 1)
    return True
def selfname(n, sup):
    a = re.sub(r"[^a-z]", "", n.lower().replace("inc", "").replace("corporation", "")); b = re.sub(r"[^a-z]", "", str(sup).lower()); return len(a) >= 4 and (a in b or b.startswith(a))
files = PROSE if EXP else [D + "prose3_latest.jsonl"]
verified_pairs = core_pairs | set(zip(new.supplier, new.customer_ticker)); cikmap = {}
pct_rows, doc_rows = [], []
for fp in files:
    for line in open(fp):
        r = json.loads(line); cikmap[r["adsh"]] = r["cik"]
        for p in r["pct"]:
            n = p["name"]; t, how = R2.resolve2(n); pc = p["percent"]
            if not t or pc < 5 or pc > 100 or GEO.search(n) or p["govt"] or not year_ok(p, r["period"]) or selfname(n, r["name"]) or t == r["ticker"]: continue
            if p["mode"] not in ("single", "respectively", "appositive", "reverse", "multi_year_matched", "dollar_then_percent"): continue
            if (r["ticker"], t) in verified_pairs: continue
            pct_rows.append(dict(supplier=r["ticker"], supplier_name=r["name"], adsh=r["adsh"], cik=r["cik"], customer_name=n, customer_ticker=t, resolution=how, percent=pc, fy=fy_label(r["period"], int(str(r["period"])[:4])), mode=p["mode"], evidence=p["evidence"]))
        for d in r["doc"]:
            n = d["name"]; t, how = R2.resolve2(n)
            if not t or t == r["ticker"] or GEO.search(n) or selfname(n, r["name"]): continue
            doc_rows.append(dict(supplier=r["ticker"], supplier_name=r["name"], adsh=r["adsh"], cik=r["cik"], customer_name=n, customer_ticker=t, resolution=how, cue=d["cue"], fy=fy_label(r["period"], int(str(r["period"])[:4])), evidence=d["evidence"], source="prose"))
leads = pd.DataFrame(pct_rows).drop_duplicates(["supplier", "customer_ticker", "fy"])
VENDOR = re.compile(r"\b(vendors?|suppliers?|brand partners?|manufactured by|licensors?)\b", re.I)
def vendor_context(ev, name):
    i = ev.lower().find(str(name).lower()[:12]); w = ev[max(0, i - 90): i + 110] if i >= 0 else ev[:200]
    return bool(VENDOR.search(w))
def vendor_context(ev, name, w=250):
    i = ev.lower().find(str(name).lower()[:12]); win = ev[max(0, i - w): i + w] if i >= 0 else ev
    return bool(VENDOR250.search(win))
leads["vendor_ctx"] = [vendor_context(e, n) or bool(ACQ.search(e)) or bool(THRESH.search(e)) or bool(BASISRX.search(e)) for e, n in zip(leads.evidence, leads.customer_name)]
leads_all = leads.copy(); leads = leads[~leads.vendor_ctx].drop(columns="vendor_ctx"); leads = leads[[(a, b) not in HOLD_PAIRS for a, b in zip(leads.supplier, leads.customer_ticker)]]; leads.to_csv(D + "leads_v2.csv", index=False)
leads.to_csv(D + "v2_text_verified.csv", index=False); print("prose percent rows dropped for vendor/supplier context:", int(leads_all.vendor_ctx.sum()))
doc = pd.DataFrame(doc_rows); doc = doc[[(s, c) not in verified_pairs for s, c in zip(doc.supplier, doc.customer_ticker)]]
lp = set(zip(leads.supplier, leads.customer_ticker)); doc = doc[[(s, c) not in lp for s, c in zip(doc.supplier, doc.customer_ticker)]]
EXCL_DOC = [("ARMLOGI", "AMZN"), ("ATERIAN", "WMT"), ("INGEVITY", "FRO"), ("SAFE PRO", "CIA"), ("BIT DIGITAL", "WYFI"), ("ENB FINANCIAL", "MA"), ("ENB FINANCIAL", "V"), ("TEMPUS", "CODX"), ("CHEETAH", "GOOGL"),
            ("TELOS", "DOW"), ("ONCONETIX", "AAPL"), ("ONCONETIX", "AMZN"), ("ONCONETIX", "DIS"), ("ONCONETIX", "NFLX"), ("OKLO", "FANG"), ("ARMLOGI", "W"), ("JELD-WEN", "SGGEF"), ("MOBILEYE", "LYFTX")]
bad = {(a, b) for a, b in EXCL_DOC}
doc = doc[[not any(n in str(sn).upper() and t == tk for n, t in bad) for sn, tk in zip(doc.supplier_name, doc.customer_ticker)]]   # specific errors found in the holdout reviews
doc = doc[[not DIST.search(str(e)) for e in doc.evidence]]
doc = doc.sort_values("cue", ascending=False).drop_duplicates(["supplier", "customer_ticker"]); doc.to_csv(D + "documented_candidates.csv", index=False)
print("prose percent leads:", len(leads), "pairs", len(set(zip(leads.supplier, leads.customer_ticker))), "| dollar_then_percent rows:", int((leads["mode"] == "dollar_then_percent").sum()))
print("documented (no %): pairs", len(doc), "suppliers", doc.supplier.nunique(), "customers", doc.customer_ticker.nunique(), "| by cue:", doc.cue.value_counts().to_dict())
