"""Filter prose rows, resolve names, merge with XBRL tiers, and measure recall against the independent event-study pairs."""
import sys, json, re, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); from resolve_lib import resolve, norm
GEO = re.compile(r"\b(North America|South America|Latin America|Americas|EMEA|APAC|Asia|Europe|Africa|Middle East|Pacific|China|India|Germany|Russia|Japan|Korea|Canada|Mexico|Brazil|Israel|Kingdom|States|U\.?K\.?|U\.?S\.?A?\.?|International|Domestic|Region|Country|Countries|Medicare|Medicaid|EBITDA|Segment|Acquisitions?|Market|PBM|BOP|Inc\.?|Corp\.?|Company|Corporation|Government|Federal|State|City|County|Department|Ministry)\b", re.I)
ONLY_SUFFIX = re.compile(r"^(inc|corp|llc|ltd|co|company|corporation|the)\.?$", re.I)
rows = []
for l in open("exposure_pilot/data/prose_latest.jsonl"):
    r = json.loads(l)
    for x in r["rows"]:
        t, mt = resolve(x["name"])
        nm = x["name"]
        bad = ONLY_SUFFIX.match(nm) or (GEO.search(nm) and not t) or x["percent"] > 100 or x["percent"] < 1
        rows.append(dict(supplier=r["ticker"], supplier_name=r["name"], adsh=r["adsh"], filed=r["filed"], period=r["period"], customer_name=nm, customer_ticker=t, match=mt,
                         percent=x["percent"], mode=x["mode"], govt=x["govt"], bad_name=bool(bad), evidence=x["evidence"]))
d = pd.DataFrame(rows); d["resolved"] = d.customer_ticker.notna()
d.to_csv("exposure_pilot/data/prose_rows.csv", index=False)
g = d[~d.bad_name]
print("prose rows", len(d), "after name filter", len(g), "resolved", int(g.resolved.sum()), "| suppliers", g.supplier.nunique(), "resolved-suppliers", g[g.resolved].supplier.nunique())
print(g.groupby("mode").agg(n=("percent", "size"), resolved=("resolved", "sum")))
# recall vs event-study pairs (supplier,customer)
pairs = pd.read_csv("data/pairs_phase2.csv")[["supplier", "customer"]].drop_duplicates()
xb = pd.read_csv("exposure_pilot/data/relationships_v4.csv"); xb = xb[xb.tier.isin(["A_confirmed", "B_resolved_unconfirmed"])]
xset = set(zip(xb.supplier, xb.customer_ticker)); pset = set(zip(g[g.resolved].supplier, g[g.resolved].customer_ticker))
P = set(zip(pairs.supplier, pairs.customer))
print("event-study pairs", len(P), "| XBRL tier A/B hit", len(P & xset), "| prose-resolved hit", len(P & pset), "| union", len(P & (xset | pset)))
print("union relationships (resolved only):", len(xset | pset), "xbrl", len(xset), "prose", len(pset), "prose-only", len(pset - xset))
print("missed:", sorted(P - (xset | pset)))
