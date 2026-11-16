"""Earnings-release (8-K Item 2.02) timestamps for every firm in the Phase 2 pair list that files 8-Ks."""
import os, json, time, requests, pandas as pd
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
def get(u):
    time.sleep(0.25); r = requests.get(u, headers=UA, timeout=60); r.raise_for_status(); return r.json()
pairs = pd.read_csv("data/pairs_phase2.csv"); tick = get("https://www.sec.gov/files/company_tickers.json")
cik = {v["ticker"]: str(v["cik_str"]).zfill(10) for v in tick.values()}; out = {}
for t in sorted(set(pairs.supplier) | set(pairs.customer)):
    if t not in cik: print("no cik", t); continue
    try: s = get(f"https://data.sec.gov/submissions/CIK{cik[t]}.json")
    except Exception as e: print("fail", t, e); continue
    f = s["filings"]["recent"]; rows = [dict(filed=f["filingDate"][i], accepted=f["acceptanceDateTime"][i]) for i, fm in enumerate(f["form"]) if fm == "8-K" and "2.02" in f["items"][i].split(",")]
    out[t] = [r for r in rows if r["filed"] >= "2018-01-01"]
json.dump(out, open("data/earnings_8k_all.json", "w")); print(len(out), "firms;", sum(len(v) for v in out.values()), "earnings events")
