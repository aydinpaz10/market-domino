import pandas as pd, numpy as np, statsmodels.formula.api as smf
pd.set_option("display.width",220)
ev = pd.read_csv("data/events_prelim.csv"); ev["cl"] = ev.announcer + "_" + ev.reaction_day
print("rows", len(ev), "| after_disclosure:", ev.after_disclosure.value_counts().to_dict(), "| dup (announcer,day,reactor):", ev.duplicated(["announcer","reaction_day","reactor"]).sum())
for m, g in ev.groupby("mode"):
    for y in ("reactor_AR0","reactor_CAR1_5"):
        f = smf.ols(f"{y} ~ announcer_AR0", g).fit(cov_type="cluster", cov_kwds={"groups": g.cl})
        print(f"{m:20s} {y:15s} n={len(g):3d} clusters={g.cl.nunique():3d} slope={f.params['announcer_AR0']:+.3f} t={f.tvalues['announcer_AR0']:+.2f} p={f.pvalues['announcer_AR0']:.3f}")
# placebo: shuffle announcer shocks within pair-mode, 2000 reps, delayed outcome
rng = np.random.default_rng(0)
for m, g in ev.groupby("mode"):
    obs = np.corrcoef(g.announcer_AR0, g.reactor_CAR1_5)[0,1]; sims=[]
    for _ in range(2000):
        s = g.groupby("pair").announcer_AR0.transform(lambda x: rng.permutation(x.values)); sims.append(np.corrcoef(s, g.reactor_CAR1_5)[0,1])
    print(f"placebo (shuffle shocks within pair) {m}: obs r={obs:+.2f}, two-sided p={(np.abs(sims)>=abs(obs)).mean():.3f}")
sup = ev[ev["mode"]=="supplier->customer"].sort_values("announcer_AR0", key=abs, ascending=False).drop_duplicates("pair").head(4)
print(sup[["pair","announced","accepted","reaction_day","announcer_AR0","reactor_AR0","reactor_CAR1_5","after_disclosure"]].round(4).to_string(index=False))
