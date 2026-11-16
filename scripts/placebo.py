import numpy as np, pandas as pd
src = open("scripts/build_events2.py").read().split("rows = []")[0].replace('px = yf.download(tk, start="2018-01-01", progress=False, auto_adjust=True)["Close"]; px = px.dropna(axis=1, how="all"); px.to_csv("data/prices2.csv")', 'px = pd.read_csv("data/prices2.csv", index_col=0, parse_dates=True)')
exec(src)
rng = np.random.default_rng(42); firms = list(ret.columns); linked = set(zip(P.supplier, P.customer)) | set(zip(P.customer, P.supplier)); out = []
alle = {t: np.array(v) for t, v in own.items()}
def near_own(t, i, lo, hi): return any(lo <= j - i <= hi for j in own.get(t, []))
K = 6
for _, p in P.iterrows():
    if p.supplier not in ret or p.customer not in ret: continue
    for i in own.get(p.supplier, []):
        if dates[i] <= pd.Timestamp(p.first_public_disclosure) or dates[i] < pd.Timestamp("2019-06-01") or i + 11 >= len(dates): continue
        a = ar(p.supplier, i, "ff3")
        if a is None: continue
        # (b) random-reactor placebo: same event day, random unlinked firm
        for _ in range(K):
            r = firms[rng.integers(len(firms))]
            if r in (p.supplier,) or (p.supplier, r) in linked or near_own(r, i, 0, 5): continue
            o = ar(r, i, "ff3")
            if o is not None: out.append(dict(kind="random_reactor", shock_z=a[0][0]/a[1], r_d1_5=o[0][1:6].sum(), date=dates[i].date()))
        # (a) random-day placebo: random day where neither firm announces in [-1, 10]
        for _ in range(K):
            j = int(rng.integers(300, len(dates) - 12))
            if near_own(p.supplier, j, -1, 10) or near_own(p.customer, j, -1, 10): continue
            a2, o2 = ar(p.supplier, j, "ff3"), ar(p.customer, j, "ff3")
            if a2 is not None and o2 is not None: out.append(dict(kind="random_day", shock_z=a2[0][0]/a2[1], r_d1_5=o2[0][1:6].sum(), date=dates[j].date()))
pd.DataFrame(out).to_csv("data/placebo_events.csv", index=False); print(pd.DataFrame(out).kind.value_counts())
