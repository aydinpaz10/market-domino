import json, pandas as pd, numpy as np, statsmodels.formula.api as smf
ev = pd.read_csv("data/events_prelim.csv", parse_dates=["reaction_day"]); E = json.load(open("data/earnings_8k.json"))
px = pd.read_csv("data/prices_close.csv", index_col=0, parse_dates=True); days = px.index
from zoneinfo import ZoneInfo
def rday(acc):
    t = pd.Timestamp(acc).tz_convert(ZoneInfo("America/New_York")); d = t.normalize().tz_localize(None)
    p = days.searchsorted(d, side="right" if t.hour>=16 else "left"); return days[p] if p < len(days) else None
own = {k: [rday(e["accepted"]) for e in v] for k, v in E.items()}   # own earnings reaction days (SEC filers only)
def contaminated(r):
    if r.reactor not in own: return False                          # TSM reports on 6-K; not covered -> flagged separately
    i = days.get_loc(r.reaction_day); win = days[i+1:i+6]
    return any(d in set(win) for d in own[r.reactor] if d is not None)
ev["contam"] = ev.apply(contaminated, axis=1); ev["cl"] = ev.announcer + "_" + ev.reaction_day.dt.strftime("%Y-%m-%d")
print("contaminated events:", ev.contam.sum(), "of", len(ev), "(TSM-as-reactor not checkable)")
def fit(g, tag):
    if len(g) < 12: print(tag, "n too small", len(g)); return
    f = smf.ols("reactor_CAR1_5 ~ announcer_AR0", g).fit(cov_type="cluster", cov_kwds={"groups": g.cl})
    print(f"{tag:55s} n={len(g):3d} slope={f.params['announcer_AR0']:+.3f} t={f.tvalues['announcer_AR0']:+.2f} p={f.pvalues['announcer_AR0']:.3f}")
s = ev[ev["mode"]=="supplier->customer"]
fit(s, "supplier->customer, all"); fit(s[~s.contam], "  excl. own-earnings contamination")
fit(s[s.after_disclosure], "  strict look-ahead (after cited 10-K date)")
fit(s[~s.contam & (s.reactor!="TSM")], "  excl. contamination and TSM")
for p, g in s.groupby("pair"): fit(g, f"  pair {p}")
print(ev[ev.contam].groupby("pair").size().to_dict())
