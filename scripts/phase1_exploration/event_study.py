"""Phase 1 preliminary event study: earnings-announcement spillovers along verified supply links."""
import json, numpy as np, pandas as pd, yfinance as yf
from zoneinfo import ZoneInfo
E = json.load(open("data/earnings_8k.json")); pairs = pd.read_csv("data/pairs_verified.csv")
tk = ["CRWV","MSFT","CRUS","AAPL","SWKS","KLAC","TSM","LRCX","MU","NVDA","SPY"]
px = yf.download(tk, start="2019-01-01", progress=False, auto_adjust=True)["Close"]; ret = px.pct_change().dropna(how="all")
px.to_csv("data/prices_close.csv")
# earnings timestamps -> reaction day (first trading day whose close reflects the news)
def react_day(acc):
    t = pd.Timestamp(acc).tz_convert(ZoneInfo("America/New_York")); d = t.normalize().tz_localize(None)
    idx = ret.index; after = t.hour >= 16
    pos = idx.searchsorted(d, side="right" if after else "left")
    return idx[pos] if pos < len(idx) else None
def abn(stock, d, w0, w1):
    r = ret[[stock,"SPY"]].dropna(); i = r.index.get_loc(d)
    est = r.iloc[max(0,i-250):i-30]
    if len(est) < 120: return None
    b, a = np.polyfit(est["SPY"], est[stock], 1)
    ar = r[stock] - (a + b*r["SPY"])
    return ar.iloc[i+w0:i+w1+1].sum()
rows=[]
for _, p in pairs.iterrows():
    s, c = p.supplier, p.customer
    if s not in ret or c not in ret: continue          # skips private/foreign names (OpenAI)
    for who, other, mode in ((s,c,"supplier->customer"),(c,s,"customer->supplier")):
        if who not in E: continue
        for ev in E[who]:
            d = react_day(ev["accepted"])
            if d is None or d < pd.Timestamp("2021-01-01") or d not in ret.index: continue
            try:
                shock = abn(who,d,0,0); same = abn(other,d,0,0); delay = abn(other,d,1,5)
            except Exception: continue
            if None in (shock,same,delay): continue
            rows.append(dict(pair=f"{s}->{c}", mode=mode, announcer=who, reactor=other, announced=ev["filed"], accepted=ev["accepted"],
                             reaction_day=d.date(), announcer_AR0=shock, reactor_AR0=same, reactor_CAR1_5=delay,
                             after_disclosure=str(d.date()) >= p.filing_date))
ev = pd.DataFrame(rows); ev.to_csv("data/events_prelim.csv", index=False)
print(len(ev), "events;", ev.pair.nunique(), "pairs"); print(ev.groupby("mode").size())
big = ev[ev.announcer_AR0.abs() > 0.03]; print("events with |announcer AR|>3%:", len(big))
for m, g in ev.groupby("mode"):
    if len(g) > 5:
        c0 = np.corrcoef(g.announcer_AR0, g.reactor_AR0)[0,1]; c1 = np.corrcoef(g.announcer_AR0, g.reactor_CAR1_5)[0,1]
        print(f"{m}: n={len(g)}  corr(announcer AR0, reactor AR0)={c0:.2f}  corr(announcer AR0, reactor CAR[1,5])={c1:.2f}")
print(ev.groupby("pair").size())
