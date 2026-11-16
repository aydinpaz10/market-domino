"""List up to 4 prior 10-K filings for every supplier that has a Tier A/B relationship in its latest 10-K."""
import os, time, json, requests, pandas as pd
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
d = pd.read_csv("exposure_pilot/data/relationships_v4.csv", dtype={"cik": str}); s = d[d.tier.str[0].isin(["A", "B"])].drop_duplicates("cik")
cand = pd.read_csv("exposure_pilot/data/candidates.csv", dtype={"cik": str}).set_index("cik"); rows = []
for i, r in enumerate(s.itertuples()):
    cik10 = str(r.cik).zfill(10)
    try: j = requests.get(f"https://data.sec.gov/submissions/CIK{cik10}.json", headers=UA, timeout=60).json()["filings"]["recent"]
    except Exception: time.sleep(2); continue
    time.sleep(0.2); latest = r.filed
    prior = [(j["filingDate"][k], j["accessionNumber"][k], j["primaryDocument"][k], j["reportDate"][k]) for k, f in enumerate(j["form"]) if f == "10-K" and j["filingDate"][k] < latest]
    for fd, acc, doc, rd in sorted(prior, reverse=True)[:4]:
        rows.append(dict(ticker=r.supplier, name=r.supplier_name, sic=r.sic, filed=fd, period=rd, adsh=acc, cik=r.cik, doc=doc, n_queries=1))
    if i % 100 == 0: print(i, len(rows), flush=True)
pd.DataFrame(rows).to_csv("exposure_pilot/data/history_candidates.csv", index=False); print(len(s), "suppliers,", len(rows), "prior filings")
