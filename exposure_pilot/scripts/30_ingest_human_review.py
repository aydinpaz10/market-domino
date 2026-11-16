"""Ingest the human audit sheet (exposure_pilot/human_review/human_audit_sheet.csv, filled in by a person) and report precision per stratum.
Writes exposure_pilot/human_review/human_audit_results.json, which the release gate and Method page can cite. Usage: 30_ingest_human_review.py [filled.csv]"""
import sys, json, pandas as pd
f = sys.argv[1] if len(sys.argv) > 1 else "exposure_pilot/human_review/human_audit_sheet.csv"
d = pd.read_csv(f); col = [c for c in d.columns if c.startswith("YOUR_VERDICT")][0]; d["v"] = d[col].astype(str).str.strip().str.lower()
done = d[d.v.isin(["correct", "incorrect", "unsure"])]
if done.empty: print("No verdicts filled in yet. Fill the YOUR_VERDICT column with correct / incorrect / unsure."); sys.exit(0)
def w(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; den = 1 + z * z / n; c = p + z * z / (2 * n); a = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** .5); return round((c - a) / den, 3), round((c + a) / den, 3)
res = {}
for s, g in done.groupby("stratum"):
    dec = g[g.v != "unsure"]; k = int((dec.v == "correct").sum()); n = len(dec); lo, hi = w(k, n); res[s] = dict(correct=k, decisive=n, unsure=int((g.v == "unsure").sum()), precision=round(k / n, 3) if n else None, ci95=[lo, hi])
    print(f"{s}: {k}/{n} correct" + (f" ({k / n:.0%}, 95% CI {lo:.0%}-{hi:.0%})" if n else "") + f", unsure {int((g.v == 'unsure').sum())}")
json.dump(dict(reviewed=int(len(done)), by_stratum=res), open("exposure_pilot/human_review/human_audit_results.json", "w"), indent=1)
