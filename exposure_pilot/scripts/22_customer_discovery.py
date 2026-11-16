"""Customer-centric discovery: for each probe company, which 10-K filers mention it as a customer-like source of revenue? (SEC full-text search; JSON results only, no filing downloads.)"""
import os, re, time, json, requests, pandas as pd
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
probe = pd.read_csv("exposure_pilot/data/probe_companies.csv").fillna("")
known = pd.read_csv("exposure_pilot/data/candidates_all.csv", dtype={"cik": str}); known_cik = set(known.cik.str.lstrip("0")); known_adsh = set(known.adsh)
def search(q, frm=0):
    p = dict(q=q, forms="10-K", dateRange="custom", startdt="2025-06-01", enddt="2026-11-15"); p["from"] = frm
    for _ in range(3):
        try: r = requests.get("https://efts.sec.gov/LATEST/search-index", params=p, headers=UA, timeout=60); time.sleep(0.25); r.raise_for_status(); return r.json()["hits"]
        except Exception: time.sleep(2)
    return {"hits": [], "total": {"value": 0}}
rows = {}
for r in probe.itertuples():
    terms = [r.name] + [a for a in r.aliases.split("|") if a and len(a) >= 5 and a != r.name][:1]
    for t in terms:
        for pages in range(2):
            h = search(f'"{t}" "accounted for" "% of" customer', pages * 100)
            for x in h["hits"]:
                s = x["_source"]; acc, doc = x["_id"].split(":"); m = re.search(r"\(([A-Z][A-Z.\-]*)\)", s["display_names"][0])
                if not m: continue
                d = rows.setdefault(acc, dict(adsh=acc, doc=doc, ticker=m.group(1), cik=s["ciks"][0], name=re.sub(r"\s*\(.*", "", s["display_names"][0]).strip(), filed=s["file_date"], period=s["period_ending"], sic=(s.get("sics") or [""])[0], probes=set()))
                d["probes"].add(r.ticker)
            if len(h["hits"]) < 100: break
    print(r.ticker, len(rows), flush=True)
df = pd.DataFrame([{**{k: v for k, v in d.items() if k != "probes"}, "probes": "|".join(sorted(d["probes"]))} for d in rows.values()])
df["already_cached"] = df.adsh.isin(known_adsh) | df.cik.str.lstrip("0").isin(known_cik)
df.to_csv("exposure_pilot/data/discovery_customer_centric.csv", index=False)
new = df[~df.already_cached].drop_duplicates("cik")
print("filings found:", len(df), "| distinct filers:", df.cik.nunique(), "| NEW filers not in current universe:", len(new))
