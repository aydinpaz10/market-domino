import json, numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
ev = pd.read_csv("data/events2.csv"); rng = np.random.default_rng(7)
SEMI = set("AMAT LRCX KLAC TER ENTG MKSI ONTO FORM COHU ACLS UCTT ICHR AMKR WOLF ON MCHP ADI TXN NXPI MPWR SWKS QRVO CRUS SYNA SLAB LSCC RMBS CRDO ALAB AAOI LITE COHR CIEN ANET AVGO MRVL AMD INTC NVDA MU SMCI QCOM TSM SITM FN NTAP STX WDC CRWV".split())
def fit(g, y, x="shock_z"):
    X = sm.add_constant(g[x].values); m = sm.OLS(g[y].values, X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(g["date"])[0]})
    return m.params[1], m.tvalues[1], m.pvalues[1]
def boot(g, y, x="shock_z", B=3000):
    d = {k: v for k, v in g.groupby("date")}; keys = list(d); out = []
    for _ in range(B):
        s = pd.concat([d[k] for k in rng.choice(keys, len(keys))]); out.append(np.polyfit(s[x], s[y], 1)[0])
    return np.percentile(out, [2.5, 97.5])
def sel(mode, win, spec="ff3", excl=True):
    g = ev[(ev["mode"] == mode) & (ev.spec == spec)].copy(); y = f"r_{win}"
    if excl: g = g[~g[f"c_{win}"]]
    return g.dropna(subset=["shock_z", y]), y
print("=== PRIMARY (pre-specified): supplier shock -> customer CAR[1,5], FF3, clustered by date ===")
g, y = sel("s2c", "d1_5"); b, t, p = fit(g, y); lo, hi = boot(g, y)
print(f"n={len(g)} events, {g.pair.nunique()} pairs, {len(set(g.announcer)|set(g.reactor))} firms, {g.date.nunique()} dates")
R = dict(primary=dict(n=int(len(g)), pairs=int(g.pair.nunique()), firms=len(set(g.announcer)|set(g.reactor)), dates=int(g.date.nunique()), slope_bp=float(b*1e4), t=float(t), p=float(p), ci_lo_bp=float(lo*1e4), ci_hi_bp=float(hi*1e4)))
print(f"slope per +1 sd supplier shock = {b*1e4:+.1f} bp of customer CAR[1,5]; t={t:+.2f}; p={p:.3f}; 95% bootstrap CI [{lo*1e4:+.1f}, {hi*1e4:+.1f}] bp")
print("\n=== SECONDARY FAMILY (8 tests, Holm-corrected) ===")
fam = []
for mode in ("s2c", "c2s"):
    for win in ("d0", "d1", "d1_5", "d1_10"):
        g, y = sel(mode, win); b, t, p = fit(g, y); fam.append(dict(mode=mode, window=win, n=len(g), slope_bp=b*1e4, t=t, p=p))
F = pd.DataFrame(fam); F["p_holm"] = multipletests(F.p, method="holm")[1]; print(F.round(4).to_string(index=False)); R["family"] = F.to_dict("records")
print("\n=== EXPLORATORY (not corrected; do not over-read) ===")
g0, y = sel("s2c", "d1_5")
def line(tag, g):
    if len(g) < 30: print(f"{tag:45s} n={len(g)} too small"); return
    b, t, p = fit(g, y); print(f"{tag:45s} n={len(g):4d} slope={b*1e4:+7.1f}bp t={t:+.2f} p={p:.3f}")
line("FF3 baseline", g0)
gs, _ = sel("s2c", "d1_5", "ff3_smh"); line("FF3+SMH", gs)
line("no contamination exclusion", sel("s2c", "d1_5", excl=False)[0])
g1 = g0.copy(); lo_, hi_ = g1.shock_z.quantile([.01, .99]); g1["shock_z"] = g1.shock_z.clip(lo_, hi_); line("winsorized shocks 1/99", g1)
line("raw shock (not standardized)", g0.assign(shock_z=g0["shock"])) if False else None
b_, t_, p_ = fit(g0, y, "shock"); print(f"{'raw (unstandardized) shock':45s} n={len(g0):4d} slope={b_*1e4:+7.1f}bp-per-unit t={t_:+.2f} p={p_:.3f}")
line("semis (both firms)", g0[g0.announcer.isin(SEMI) & g0.reactor.isin(SEMI)]); line("non-semis (neither firm)", g0[~g0.announcer.isin(SEMI) & ~g0.reactor.isin(SEMI)])
line("|shock_z| > 1.5", g0[g0.shock_z.abs() > 1.5]); line("positive shocks only", g0[g0.shock_z > 0]); line("negative shocks only", g0[g0.shock_z < 0])
print("\n=== PLACEBOS (primary spec) ===")
pl = pd.read_csv("data/placebo_events.csv"); obs = fit(g0, y)[0]
for kind in ("random_reactor", "random_day"):
    q = pl[pl.kind == kind]; sl = []
    for _ in range(1000):
        s = q.sample(len(g0), replace=True, random_state=int(rng.integers(1e9))); sl.append(np.polyfit(s.shock_z, s.r_d1_5, 1)[0])
    sl = np.array(sl); print(f"{kind:15s}: placebo slope mean={sl.mean()*1e4:+.1f}bp sd={sl.std()*1e4:.1f}bp | observed={obs*1e4:+.1f}bp | two-sided empirical p={(np.abs(sl-sl.mean()) >= abs(obs-sl.mean())).mean():.3f}"); R.setdefault("placebo", {})[kind] = float((np.abs(sl-sl.mean()) >= abs(obs-sl.mean())).mean())

R["n_events_total"] = int((ev.spec == "ff3").sum()); json.dump(R, open("app_data/results.json", "w"), indent=1)
