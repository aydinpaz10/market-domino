"""Earnings-release (8-K Item 2.02) timestamps from SEC EDGAR for given tickers."""
import json, sys, time, requests
import os
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}  # SEC requires a contact; keep it out of the repo
def get(u):
    time.sleep(0.2); r = requests.get(u, headers=UA, timeout=60); r.raise_for_status(); return r.json()
tick = get("https://www.sec.gov/files/company_tickers.json")
cik = {v["ticker"]: str(v["cik_str"]).zfill(10) for v in tick.values()}
out = {}
for t in sys.argv[1:]:
    s = get(f"https://data.sec.gov/submissions/CIK{cik[t]}.json"); f = s["filings"]["recent"]; rows = []
    for i, form in enumerate(f["form"]):
        if form == "8-K" and "2.02" in f["items"][i].split(","):
            rows.append(dict(filed=f["filingDate"][i], accepted=f["acceptanceDateTime"][i], acc=f["accessionNumber"][i]))
    out[t] = rows; print(t, len(rows), rows[-1]["filed"] if rows else None, "->", rows[0]["filed"] if rows else None)
json.dump(out, open("data/earnings_8k.json", "w"), indent=1)
