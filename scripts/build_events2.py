"""Phase 2 event dataset: FF3 (and FF3+SMH) abnormal returns around earnings announcements along verified supply links.
Look-ahead rule: only events with reaction day AFTER the pair's first public 10-K disclosure date (contiguous run to present)."""
import json, numpy as np, pandas as pd, yfinance as yf
from zoneinfo import ZoneInfo
pairs = pd.read_csv("data/pairs_phase2.csv"); fd = pd.read_csv("data/first_disclosure.csv"); E = json.load(open("data/earnings_8k_all.json"))
fd = fd.dropna(subset=["first_public_disclosure"]); P = pairs.merge(fd, on=["supplier","customer"])
fac = pd.read_csv("data/factors_daily.csv", index_col=0, parse_dates=True)
tk = sorted((set(P.supplier) | set(P.customer)) - {"AVNS","ISSC","QRVO"})
import os
if os.path.exists("data/prices2.csv"): px = pd.read_csv("data/prices2.csv", index_col=0, parse_dates=True)  # cached for exact reproducibility; delete to refresh
else: px = yf.download(tk, start="2018-01-01", progress=False, auto_adjust=True)["Close"].dropna(axis=1, how="all"); px.to_csv("data/prices2.csv")
ret = px.pct_change(); idx = fac.index.intersection(ret.index); ret = ret.loc[idx]; fac = fac.loc[idx]
FF = ["Mkt-RF","SMB","HML"]; XA = fac[FF].values; XB = fac[FF+["SMH"]].fillna(0).values; RF = fac["RF"].values; dates = idx
def react_day(acc):
    t = pd.Timestamp(acc).tz_convert(ZoneInfo("America/New_York")); d = t.normalize().tz_localize(None)
    p = dates.searchsorted(d, side="right" if t.hour >= 16 else "left"); return p if p < len(dates) else None
own = {t: sorted({react_day(e["accepted"]) for e in v} - {None}) for t, v in E.items()}
cache = {}
def ar(stock, i, spec):
    key = (stock, i, spec)
    if key in cache: return cache[key]
    X = XA if spec == "ff3" else XB; y = ret[stock].values - RF; lo, hi = max(0, i-250), i-30; res = None
    if hi - lo >= 120:
        yy, xx = y[lo:hi], np.column_stack([np.ones(hi-lo), X[lo:hi]]); ok = ~np.isnan(yy) & ~np.isnan(xx).any(1)
        if ok.sum() >= 100:
            b = np.linalg.lstsq(xx[ok], yy[ok], rcond=None)[0]; sd = np.std(yy[ok] - xx[ok] @ b, ddof=4)
            fut = y[i:i+11] - np.column_stack([np.ones(len(y[i:i+11])), X[i:i+11]]) @ b
            if len(fut) == 11 and not np.isnan(fut[:6]).any(): res = (fut, sd)
    cache[key] = res; return res
rows = []
for _, p in P.iterrows():
    if p.supplier not in ret or p.customer not in ret: continue
    for who, other, mode in ((p.supplier, p.customer, "s2c"), (p.customer, p.supplier, "c2s")):
        for i in own.get(who, []):
            if dates[i] <= pd.Timestamp(p.first_public_disclosure) or dates[i] < pd.Timestamp("2019-06-01") or i + 11 >= len(dates): continue
            for spec in ("ff3", "ff3_smh"):
                a, o = ar(who, i, spec), ar(other, i, spec)
                if a is None or o is None: continue
                contam = {w: any(0 <= j - i <= w1 for j in own.get(other, [])) for w, w1 in (("d0",0),("d1",1),("d1_5",5),("d1_10",10))}
                rows.append(dict(pair=f"{p.supplier}>{p.customer}", mode=mode, spec=spec, announcer=who, reactor=other, date=dates[i].date(), shock=a[0][0], shock_z=a[0][0]/a[1],
                                 r_d0=o[0][0], r_d1=o[0][1], r_d1_5=o[0][1:6].sum(), r_d1_10=o[0][1:11].sum(), c_d0=contam["d0"], c_d1=contam["d1"], c_d1_5=contam["d1_5"], c_d1_10=contam["d1_10"]))
ev = pd.DataFrame(rows); ev.to_csv("data/events2.csv", index=False)
print(len(ev), "event rows;", ev[ev.spec=="ff3"].pair.nunique(), "pairs;", len(set(ev.announcer)|set(ev.reactor)), "firms"); print(ev[ev.spec=="ff3"].groupby("mode").size())
