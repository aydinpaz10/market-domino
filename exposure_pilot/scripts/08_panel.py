"""Coverage metrics and multi-year tracking evaluation for the exposure pilot."""
import json, difflib, pandas as pd, numpy as np
d = pd.read_csv("exposure_pilot/data/relationships_all.csv", dtype={"cik": str}); d["fy"] = (pd.to_datetime(d.period_end) + pd.Timedelta(days=10)).dt.to_period("M").astype(str).str[:4].astype(int)
d["sic2"] = pd.to_numeric(d.sic, errors="coerce").floordiv(100)
usable = d[d.tier != "excluded"].copy(); latest_filed = d.groupby("supplier").filed.max()
lat = usable[usable.filed == usable.supplier.map(latest_filed)]; ab = lat[lat.tier.str[0].isin(["A", "B"])]
M = {}
# ---- coverage (latest filing, tiers A+B) ----
pairs_ab = ab.drop_duplicates(["supplier", "entity_key"]); M["coverage"] = dict(
    filings_processed=int(d[d.filed >= "2025-06-01"].adsh.nunique()), suppliers_AB=int(ab.supplier.nunique()), customers_AB=int(ab.entity_key.nunique()), pairs_AB=int(len(pairs_ab)), pair_years_AB_latest_filing=int(len(ab)),
    pairs_A=int(lat[lat.tier.str.startswith("A")].drop_duplicates(["supplier", "entity_key"]).shape[0]), customers_resolved_to_ticker=int(pairs_ab.customer_ticker.notna().sum()), distinct_resolved_tickers=int(pairs_ab.customer_ticker.nunique()),
    pct_pairs_resolved=round(float(pairs_ab.customer_ticker.notna().mean()) * 100, 1), median_pct_of_revenue=float(pairs_ab.percent.median()), pairs_over_25pct=int((pairs_ab.percent >= 25).sum()), pairs_over_50pct=int((pairs_ab.percent >= 50).sum()))
dep = pairs_ab.groupby("entity_key").agg(n_dependents=("supplier", "nunique"), label=("customer_name", "first")).sort_values("n_dependents", ascending=False)
M["customers_with_ge3_dependents"] = int((dep.n_dependents >= 3).sum()); M["customers_with_ge5_dependents"] = int((dep.n_dependents >= 5).sum()); M["top_customers"] = dep.head(20).reset_index().to_dict("records")
M["sic2_top"] = pairs_ab.sic2.value_counts().head(12).astype("Int64").to_dict()
# ---- panel for pairs present in the latest filing ----
keys = set(zip(ab.supplier, ab.entity_key)); panel = usable[[(s, k) in keys for s, k in zip(usable.supplier, usable.entity_key)]].copy()
g = panel.groupby(["supplier", "entity_key"]); yrs = g.fy.nunique(); span = g.fy.agg(lambda x: x.max() - x.min() + 1)
def longest_run(x):
    x = sorted(set(x)); best = cur = 1
    for a, b in zip(x, x[1:]): cur = cur + 1 if b == a + 1 else 1; best = max(best, cur)
    return best
run = g.fy.agg(longest_run); filings_per_pair = g.adsh.nunique()
M["panel"] = dict(pairs=int(len(yrs)), years_observed_dist={int(k): int(v) for k, v in yrs.value_counts().sort_index().items()}, share_ge2_years=round(float((yrs >= 2).mean()) * 100, 1), share_ge3_years=round(float((yrs >= 3).mean()) * 100, 1), share_ge5_years=round(float((yrs >= 5).mean()) * 100, 1),
                  share_ge3_consecutive=round(float((run >= 3).mean()) * 100, 1), share_ge5_consecutive=round(float((run >= 5).mean()) * 100, 1), share_with_internal_gap=round(float(((span > yrs) & (yrs >= 2)).sum() / max(1, (yrs >= 2).sum())) * 100, 1),
                  share_seen_in_ge2_filings=round(float((filings_per_pair >= 2).mean()) * 100, 1), fy_min=int(panel.fy.min()), fy_max=int(panel.fy.max()), suppliers_with_history_filings=int(d[d.filed < d.supplier.map(latest_filed)].supplier.nunique()))
# ---- consistency: same pair-year reported in 2+ filings ----
x = panel.groupby(["supplier", "entity_key", "fy"]).filter(lambda t: t.adsh.nunique() >= 2); c = x.groupby(["supplier", "entity_key", "fy"]).percent.agg(["min", "max", "count"]); c["diff"] = c["max"] - c["min"]
M["consistency"] = dict(pair_years_in_2plus_filings=int(len(c)), identical=int((c["diff"] < 0.05).sum()), within_0_5pp=int((c["diff"] <= 0.5).sum()), differ_over_1pp=int((c["diff"] > 1).sum()), mean_abs_diff_pp=round(float(c["diff"].mean()), 3), max_diff_pp=round(float(c["diff"].max()), 1))
M["consistency_examples"] = c[c["diff"] > 1].sort_values("diff", ascending=False).head(8).reset_index().to_dict("records")
# ---- entity drift: label variants per chain, and fuzzy re-links an exact key would miss ----
var = panel.groupby(["supplier", "entity_key"]).customer_name.nunique(); M["drift"] = dict(chains_with_multiple_label_variants=int((var > 1).sum()), share=round(float((var > 1).mean()) * 100, 1))
miss = 0; tot = 0; ex = []
for s, grp in usable[usable.supplier.isin(set(ab.supplier))].groupby("supplier"):
    latest_keys = set(grp[grp.filed == latest_filed[s]].entity_key); old = grp[grp.filed < latest_filed[s]]
    for k in set(old.entity_key) - latest_keys:
        tot += 1; best = max(((difflib.SequenceMatcher(None, str(k).replace("name:", ""), str(l).replace("name:", "")).ratio(), l) for l in latest_keys), default=(0, None))
        if best[0] >= 0.8: miss += 1; ex.append((s, k, best[1], round(best[0], 2)))
M["drift"].update(prior_only_customers=tot, probable_same_entity_missed_by_exact_key=miss, examples=ex[:6])
# ---- year-over-year changes ----
pp = panel.drop_duplicates(["supplier", "entity_key", "fy"]).sort_values(["supplier", "entity_key", "fy"]); pp["chg"] = pp.groupby(["supplier", "entity_key"]).percent.diff(); pp["gap"] = pp.groupby(["supplier", "entity_key"]).fy.diff(); yo = pp[pp.gap == 1].chg.abs()
M["yoy"] = dict(n=int(len(yo)), median_abs_change_pp=round(float(yo.median()), 2), share_over_10pp=round(float((yo > 10).mean()) * 100, 1))
json.dump(M, open("exposure_pilot/data/pilot_metrics.json", "w"), indent=1, default=str); print(json.dumps(M, indent=1, default=str)[:6000])
