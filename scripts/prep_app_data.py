"""Build compact data files for the Streamlit app."""
import os, json, time, requests, numpy as np, pandas as pd
src = open("scripts/build_events2.py").read().split("rows = []")[0]  # reuse model + data loading (prices are cached)
exec(src)
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
names = {v["ticker"]: v["title"].title() for v in requests.get("https://www.sec.gov/files/company_tickers.json", headers=UA, timeout=60).json().values()}
names.update({"TSM": "Taiwan Semiconductor (TSMC)", "BA": "Boeing", "RTX": "RTX Corp", "GM": "General Motors", "F": "Ford Motor", "AAPL": "Apple", "MSFT": "Microsoft", "GOOGL": "Alphabet (Google)", "AMZN": "Amazon", "TGT": "Target", "WMT": "Walmart", "HD": "Home Depot", "LOW": "Lowe's", "COST": "Costco", "CVS": "CVS Health", "MCK": "McKesson", "CAH": "Cardinal Health", "KR": "Kroger", "BBY": "Best Buy", "DG": "Dollar General", "VZ": "Verizon", "DE": "Deere", "NVDA": "NVIDIA", "CSCO": "Cisco", "ORCL": "Oracle", "TSLA": "Tesla", "MU": "Micron", "INTC": "Intel", "QCOM": "Qualcomm", "CRWV": "CoreWeave"})
import re
names.update({"PEP": "PepsiCo", "CVU": "CPI Aerostructures", "UFPI": "UFP Industries", "FORM": "FormFactor", "TTWO": "Take-Two Interactive", "JBSS": "John B. Sanfilippo & Son", "TWI": "Titan International"})
names.update({"AVNS": "Avanos Medical", "ISSC": "Innovative Solutions & Support", "QRVO": "Qorvo"})
def clean(n): return re.sub(r"\s*[/\\][A-Za-z\\/ ]{0,6}[/\\]?\s*$", "", n).strip()
_pp = pd.read_csv("data/pairs_phase2.csv"); _used = set(_pp.supplier) | set(_pp.customer)
json.dump({k: clean(v) for k, v in names.items() if k in _used}, open("app_data/names.json", "w"), indent=0)
pr = pd.read_csv("data/pairs_phase2.csv"); fdis = pd.read_csv("data/first_disclosure.csv"); pr = pr.merge(fdis[["supplier","customer","first_public_disclosure"]], on=["supplier","customer"], how="left")
ev = pd.read_csv("data/events2.csv"); e = ev[ev.spec == "ff3"]; cnt = e[e["mode"]=="s2c"].groupby("pair").size()
pr["pair"] = pr.supplier + ">" + pr.customer; pr["n_events"] = pr.pair.map(cnt).fillna(0).astype(int); pr["evidence_quote"] = pr.evidence_quote.str.replace(r"\s+", " ", regex=True)
pr.to_csv("app_data/pairs.csv", index=False)
# abnormal-return paths, days -5..+10, for every FF3 event
rows = []
for r in e.itertuples():
    i = dates.get_loc(pd.Timestamp(r.date))
    if i < 280 or i + 11 > len(dates): continue
    out = {}
    for who in (r.announcer, r.reactor):
        y = ret[who].values - RF; lo, hi = max(0, i-250), i-30; yy, xx = y[lo:hi], np.column_stack([np.ones(hi-lo), XA[lo:hi]]); ok = ~np.isnan(yy) & ~np.isnan(xx).any(1)
        b = np.linalg.lstsq(xx[ok], yy[ok], rcond=None)[0]; seg = slice(i-5, i+11); out[who] = y[seg] - np.column_stack([np.ones(16), XA[seg]]) @ b
    for k, d in enumerate(range(-5, 11)): rows.append((r.pair, r.mode, str(r.date), d, out[r.announcer][k], out[r.reactor][k]))
pd.DataFrame(rows, columns=["pair","mode","date","day","announcer_ar","reactor_ar"]).to_csv("app_data/paths.csv.gz", index=False, compression="gzip")
e[["pair","mode","announcer","reactor","date","shock","shock_z","r_d0","r_d1","r_d1_5","r_d1_10","c_d1_5"]].to_csv("app_data/events.csv", index=False)
print(len(pr), "pairs;", len(rows)//16, "event paths")
