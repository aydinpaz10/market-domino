"""Audit every public relationship: directionality, percentages, fiscal years and SEC citations. Hard failures exit non-zero.
Usage: 35_audit_public_data.py [--network]   (--network also fetches every distinct SEC filing URL, rate-limited, to confirm it resolves)"""
import json, re, sys, glob, os, time, collections, pandas as pd
W = "web/public/data/"; D = "exposure_pilot/data/"; rd = lambda f: json.load(open(W + f))
pairs, docs, leads, idx, research = rd("pairs.json"), rd("documented.json"), rd("candidates.json"), rd("index.json"), rd("research.json")
cand = pd.concat([pd.read_csv(f, dtype=str) for f in [D + "candidates_all.csv"] + sorted(glob.glob(D + "candidates_expand*.csv"))]).drop_duplicates("adsh")
cik_of = {r.ticker: r.cik.lstrip("0") for r in cand.itertuples()}
urlcik = lambda u: (re.search(r"/data/(\d+)/", u) or [None, None])[1]
SEC = re.compile(r"^https://www\.sec\.gov/Archives/edgar/data/\d+/\d{18}/?(?:[\w.\-]+)?$")
fail, warn = [], []; F = lambda m: fail.append(m); Wn = lambda m: warn.append(m)
# ---- A. directionality: the filing cited belongs to the SUPPLIER (the company disclosing the customer)
for p in pairs:
    sup = p["supplier"]; cik = cik_of.get(sup)
    if not SEC.match(p["filingUrl"]): F(f"bad SEC url {sup}>{p['customer']}")
    if cik and urlcik(p["filingUrl"]) != cik: F(f"verified {sup}>{p['customer']}: filing CIK {urlcik(p['filingUrl'])} is not the supplier's CIK {cik}")
    if not cik: Wn(f"no CIK known for supplier {sup}")
    if p["supplier"] == p["customer"]: F(f"self relationship {sup}")
for d in docs:
    cik = cik_of.get(d["supplier"])
    if not SEC.match(d["filingUrl"]): F(f"bad SEC url documented {d['supplier']}>{d['customer']}")
    if cik and urlcik(d["filingUrl"]) != cik: F(f"documented {d['supplier']}>{d['customer']}: filing CIK mismatch")
for l in leads:
    cik = cik_of.get(l["supplier"])
    if cik and urlcik(l["filingUrl"]) != cik: F(f"lead {l['supplier']}>{l['customerTicker'] or l['customer']}: filing CIK mismatch")
# the per-year series (with evidence) live in the company files; pairs.json only carries a compact trend
for p in pairs:
    c = rd(f"company/{p['customer']}.json"); e = next((x for x in c["dependents"] if x["ticker"] == p["supplier"]), None)
    if e is None: F(f"pair {p['supplier']}>{p['customer']} missing from the customer's company file"); p["series"] = []
    else: p["series"] = e["series"]
vp = {(p["supplier"], p["customer"]) for p in pairs}
rev = [(a, b) for a, b in vp if (b, a) in vp and a < b]
for a, b in rev: Wn(f"reverse pair present in both directions: {a}<->{b} (inspect)")
# a vendor/supplier word immediately before the customer name in the evidence suggests direction confusion
VEND = re.compile(r"(vendors?|suppliers?|sourced from|purchases? from|manufactured by)\W+(?:\w+\W+){0,3}$", re.I)
for p in pairs:
    for s in p["series"]:
        ev = s["evidence"]; names = [x for x in (p.get("nameInFiling") or "", p["customerName"]) if len(x) >= 4]
        for n in names:
            i = ev.lower().find(n.lower()[:14])
            if i > 0 and VEND.search(ev[max(0, i - 60): i]) and not re.search(r"suppliers?\s+to\s+(?:\w+\W+){0,2}$", ev[max(0, i - 40): i], re.I): Wn(f"direction hint (vendor wording before name) {p['supplier']}>{p['customer']} FY{s['fy']}"); break
# ---- B. percentages
SY = collections.defaultdict(float)
for p in pairs:
    if not 5 <= p["latestPct"] <= 100: F(f"pct out of range {p['supplier']}>{p['customer']}: {p['latestPct']}")
    for s in p["series"]:
        if not 5 <= s["pct"] <= 100: F(f"pct out of range {p['supplier']}>{p['customer']} FY{s['fy']}: {s['pct']}")
        SY[(p["supplier"], s["fy"])] += s["pct"]
        if s["confirmed"]:
            forms = {f"{s['pct']:.1f}", f"{s['pct']:.1f}".rstrip("0").rstrip("."), str(round(s["pct"]))}
            if not any(re.search(rf"(?<![\d.]){re.escape(f)}(?:\.0+)?\s?(?:%|percent)", s["evidence"]) for f in forms): F(f"confirmed point lacks its percentage in evidence {p['supplier']}>{p['customer']} FY{s['fy']}")
    if p["series"] and (p["latestPct"] != p["series"][-1]["pct"] or p["latestFy"] != p["series"][-1]["fy"]): F(f"latest != last series point {p['supplier']}>{p['customer']}")
over = {k: v for k, v in SY.items() if v > 100.5}
for (s, fy), v in sorted(over.items(), key=lambda x: -x[1]): Wn(f"disclosed customers of {s} sum to {v:.0f}% in FY{fy} (over 100: check aggregates/duplicates)")
# ---- C. fiscal years
for p in pairs:
    fys = [s["fy"] for s in p["series"]]
    if fys != sorted(set(fys)): F(f"series not strictly ascending {p['supplier']}>{p['customer']}")
    if p["latestFy"] > p["filingFy"]: F(f"latest FY {p['latestFy']} after filing FY {p['filingFy']} {p['supplier']}>{p['customer']}")
    if p["latestFy"] < p["filingFy"] - 3: F(f"latest FY too old relative to filing {p['supplier']}>{p['customer']}")
    if p["notInNewest"] != (p["latestFy"] < p["filingFy"]): F(f"notInNewest flag inconsistent {p['supplier']}>{p['customer']}")
    acc_year = 2000 + int(re.search(r"/(\d{10})(\d{2})(\d{6})/", p["filingUrl"]).group(2)); 
    if not (p["filingFy"] - 1 <= acc_year <= p["filingFy"] + 2): Wn(f"accession year {acc_year} vs filing FY {p['filingFy']} {p['supplier']}>{p['customer']}")
for d in docs:
    if not (2023 <= d["fy"] <= 2026): F(f"documented FY out of range {d['supplier']}>{d['customer']} {d['fy']}")
# ---- D. event study null preserved
R = research["results"]["primary"]
if not (R["p"] > 0.05 and R["ci_lo_bp"] < 0 < R["ci_hi_bp"]): F("event-study primary result is no longer a null result (p>0.05 and CI spanning 0 expected)")
if abs(R["slope_bp"] - (-1.1483188286259147)) > 1e-9: F("event-study primary slope changed from the preserved value")
# ---- E. search/leads separation
searchable = {x["t"] for x in idx}; ev = {p["supplier"] for p in pairs} | {p["customer"] for p in pairs} | {d["supplier"] for d in docs} | {d["customer"] for d in docs}
if searchable != ev: F(f"searchable set differs from companies with evidence: {len(searchable ^ ev)} differences")
# ---- F. network: every distinct SEC filing URL resolves
if "--network" in sys.argv:
    import requests; UA = {"User-Agent": "MarketDominoAudit " + os.environ["SEC_CONTACT_EMAIL"]}
    urls = sorted({p["filingUrl"] for p in pairs} | {d["filingUrl"] for d in docs} | {l["filingUrl"] for l in leads} | {k["url"] for k in research["links"]}); bad = []
    for u in urls:
        ok = False
        for _ in range(3):
            try: r = requests.get(u, headers=UA, timeout=30); ok = r.status_code == 200; time.sleep(0.2)
            except Exception: time.sleep(1)
            if ok: break
            time.sleep(1)
        if not ok: bad.append(u)
    print(f"network: {len(urls)} distinct SEC URLs checked, {len(bad)} unreachable"); [F(f"unreachable SEC url {u}") for u in bad]
print(f"AUDIT: {len(pairs)} verified, {len(docs)} documented, {len(leads)} lead rows | failures {len(fail)} | warnings {len(warn)}")
for m in fail[:40]: print("  FAIL:", m)
for m in warn[:40]: print("  warn:", m)
json.dump(dict(failures=fail, warnings=warn), open("docs/data_audit_result.json", "w"), indent=1); sys.exit(1 if fail else 0)
