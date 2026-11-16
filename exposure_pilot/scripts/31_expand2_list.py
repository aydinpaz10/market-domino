"""Find the latest 10-K (filed since 2025-06-01) for every Nasdaq/NYSE operating company not yet processed. Light SEC submissions lookups only; no filing downloads.
Resumable. Output: data/candidates_expand2.csv (the filings to fetch) and data/expand2_lookup.jsonl (one line per company: found / no 10-K in window)."""
import os, re, sys, json, pathlib, threading, concurrent.futures as cf, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
D = "exposure_pilot/data/"; since = "2025-06-01"
ex = json.load(open(D + "company_tickers_exchange.json")); rows = [dict(zip(ex["fields"], r)) for r in ex["data"]]
FUND = re.compile(r"\b(ETF|ETN|Fund|ProShares|iShares|SPDR|Invesco|Vanguard|Direxion|WisdomTree|Index)\b", re.I)
have = set(pd.read_csv(D + "candidates_all.csv").ticker) | set(pd.read_csv(D + "candidates_expand1.csv").ticker)
todo = [r for r in rows if r["exchange"] in ("Nasdaq", "NYSE") and not FUND.search(r["name"] or "") and r["ticker"] not in have]
out = pathlib.Path(D + "expand2_lookup.jsonl"); done = {json.loads(l)["ticker"] for l in out.read_text().splitlines()} if out.exists() else set(); todo = [r for r in todo if r["ticker"] not in done]
print(len(todo), "companies to look up", flush=True); lock = threading.Lock(); n = [0]
def work(r):
    cik = str(r["cik"]).zfill(10); resp = X.throttled_get(f"https://data.sec.gov/submissions/CIK{cik}.json"); rec = dict(ticker=r["ticker"], cik=cik, name=r["name"], exchange=r["exchange"], found=False)
    if resp is not None:
        try:
            j = resp.json(); f = j["filings"]["recent"]; rec["sic"] = j.get("sic", "")
            for i, form in enumerate(f["form"]):
                if form == "10-K" and f["filingDate"][i] >= since:
                    rec.update(found=True, adsh=f["accessionNumber"][i], doc=f["primaryDocument"][i], filed=f["filingDate"][i], period=f["reportDate"][i]); break
            if not rec["found"]: rec["forms"] = sorted({x for x in f["form"][:80]})[:6]
        except Exception as e: rec["error"] = str(e)[:60]
    else: rec["error"] = "fetch_failed"
    with lock:
        with out.open("a") as fh: fh.write(json.dumps(rec) + "\n")
        n[0] += 1
        if n[0] % 200 == 0: print(n[0], flush=True)
with cf.ThreadPoolExecutor(4) as pool: list(pool.map(work, todo))
L = [json.loads(l) for l in out.read_text().splitlines()]; f = pd.DataFrame([x for x in L if x.get("found")])
f["n_queries"] = 1; f[["adsh", "doc", "ticker", "cik", "name", "filed", "period", "sic", "n_queries"]].to_csv(D + "candidates_expand2.csv", index=False)
print("looked up", len(L), "| with a 10-K filed since", since, ":", len(f), "| no 10-K in window:", sum(1 for x in L if not x.get("found")), flush=True); print("finished")
