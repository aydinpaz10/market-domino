"""For each pair, check every 10-K since 2017 for a named-customer disclosure -> first public disclosure date (contiguous run to present)."""
import os, re, json, time, pathlib, requests, pandas as pd
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
H = pathlib.Path("data/hist"); H.mkdir(exist_ok=True)
def get(u, js=False):
    time.sleep(0.25); r = requests.get(u, headers=UA, timeout=90); r.raise_for_status(); return r.json() if js else r.text
pairs = pd.read_csv("data/pairs_phase2.csv"); pairs = pairs[pairs.source_filer == pairs.supplier]  # buyer-disclosed pairs are not history-checked (left untested)
tick = get("https://www.sec.gov/files/company_tickers.json", True); cik = {v["ticker"]: str(v["cik_str"]).zfill(10) for v in tick.values()}
CUSTRE = {"WMT":r"Walmart|Wal-Mart","TGT":r"Target Corporation|Target Corp|\bTarget\b","COST":r"Costco","HD":r"Home Depot","LOW":r"Lowe.?s","AMZN":r"Amazon","AAPL":r"\bApple\b","MSFT":r"Microsoft",
 "GOOGL":r"Alphabet|Google","TSLA":r"Tesla","GM":r"General Motors","F":r"Ford Motor|\bFord\b","BA":r"Boeing","LMT":r"Lockheed|Sikorsky","RTX":r"Raytheon|RTX","NOC":r"Northrop","CSCO":r"Cisco",
 "ORCL":r"Oracle","NVDA":r"NVIDIA","CVS":r"CVS","MCK":r"McKesson","CAH":r"Cardinal Health","KR":r"Kroger","BBY":r"Best Buy","DG":r"Dollar General","VZ":r"Verizon","DE":r"Deere","TSM":r"Taiwan Semiconductor|TSMC",
 "QCOM":r"Qualcomm","INTC":r"\bIntel\b","MU":r"Micron","CRWV":r"CoreWeave"}
KEY = re.compile(r"accounted|represent|comprised|contributed|exceed|more than 10|10% or more|largest|significant|major|top customer|key customer|sold to|sales to|customers?", re.I)
def disclosed(t, c):
    for m in re.finditer(CUSTRE[c], t):
        w = t[max(0,m.start()-200): m.end()+200]
        if re.search(r"\d+(\.\d+)?\s?(%|percent)", w) and KEY.search(w): return True
    return False
res = []
for s in sorted(set(pairs.supplier)):
    if s not in cik: print("no cik", s); continue
    try: f = get(f"https://data.sec.gov/submissions/CIK{cik[s]}.json", True)["filings"]["recent"]
    except Exception as e: print("sub fail", s, e); continue
    docs = [(f["filingDate"][i], f["accessionNumber"][i], f["primaryDocument"][i]) for i, fm in enumerate(f["form"]) if fm == "10-K" and f["filingDate"][i] >= "2017-01-01"]
    for fd, acc, doc in docs:
        p = H / f"{s}_{acc}.txt"
        if not p.exists():
            try:
                tx = re.sub(r"<[^>]+>", " ", get(f"https://www.sec.gov/Archives/edgar/data/{int(cik[s])}/{acc.replace('-','')}/{doc}")); tx = re.sub(r"&#?\w+;", " ", tx); p.write_text(re.sub(r"\s+", " ", tx))
            except Exception as e: print("dl fail", s, acc, e); continue
        t = p.read_text()
        for c in pairs[pairs.supplier == s].customer: res.append(dict(supplier=s, customer=c, filing_date=fd, accession=acc, disclosed=disclosed(t, c)))
    print(s, len(docs), flush=True)
r = pd.DataFrame(res); r.to_csv("data/backverify_all.csv", index=False)
first = []
for (s, c), g in r.sort_values("filing_date").groupby(["supplier","customer"]):
    g = g.reset_index(drop=True); run = None
    for i in range(len(g)-1, -1, -1):
        if g.loc[i, "disclosed"]: run = g.loc[i, "filing_date"]
        else: break
    first.append(dict(supplier=s, customer=c, first_public_disclosure=run, n_10k=len(g), n_disclosed=int(g.disclosed.sum())))
pd.DataFrame(first).to_csv("data/first_disclosure.csv", index=False); print("done", len(first))
