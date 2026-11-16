"""Unify XBRL (v5 tiers) and prose rows into one relationship table; compute coverage + recall against the independent event-study pairs."""
import sys, re, json, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); from resolve_lib import resolve
D = "exposure_pilot/data/"
CORP = re.compile(r"\b(Inc|Incorporated|Corp|Corporation|Company|Co|LLC|Ltd|Limited|LP|PLC|Holdings|Group|SA|AG|NV|GmbH|Energy|Technologies|Pharmaceuticals|Therapeutics|Motors|Airlines|Stores|Foods|Health|Bank)\b", re.I)
GEO = re.compile(r"\b(North|South|East|West|Western|Eastern|Northern|Southern|American|Americas?|North America|South America|Latin America|Americas|EMEA|APAC|Asia|Europe|Africa|Middle East|Pacific|China|India|Germany|Russia|Japan|Korea|Canada|Mexico|Brazil|Israel|Kingdom|States|U\.?K\.?|U\.?S\.?A?\.?|International|Domestic|Region|Country|Countries|Medicare|Medicaid|EBITDA|Segment|Acquisitions?|Market|PBM|BOP|Government|Federal|State|City|County|Department|Ministry|Customer|Distributor|Revenue)\b", re.I)
x = pd.read_csv(D + "relationships_v5.csv", dtype={"cik": str}); x = x[x.tier.isin(["A_resolved_confirmed", "A2_named_confirmed", "B_resolved_unconfirmed"])].copy()
x["source"] = "xbrl"; x["mode"] = "xbrl"; x["fy"] = x.fy_end.astype(int)
xk = x[["supplier", "supplier_name", "adsh", "customer_name", "customer_ticker", "entity_key", "percent", "fy", "source", "mode", "tier", "evidence"]]
def norm_self(n, sup):
    a = re.sub(r"[^a-z]", "", n.lower().replace("inc", "").replace("corporation", "")); b = re.sub(r"[^a-z]", "", str(sup).lower()); return len(a) >= 4 and (a in b or b.startswith(a))
def year_ok(p, period):
    """Statement year must match the filing's fiscal period: explicit 'ended <date>, YYYY' must equal the period-end year; plain years may be period year or (for Q1-ended years) one less."""
    py = int(str(period)[:4]); mo = int(str(period)[5:7]); dates = p.get("dates") or []; ys = p.get("years") or []
    ry = p.get("ref_year")
    if ry: return ry == py or (mo <= 2 and ry == py - 1)
    if dates: return max(dates) == py
    if ys: return max(ys) == py or (mo <= 2 and max(ys) == py - 1)
    return True
rows = []
for l in open(D + "prose_latest.jsonl"):
    r = json.loads(l)
    for p in r["rows"]:
        n = p["name"]; t, mt = resolve(n); pc = p["percent"]
        if pc < 5 or pc > 100 or re.fullmatch(r"(?i)(inc|corp|llc|ltd|co|company|corporation|the)\.?", n) or GEO.search(n) or p["govt"] or not year_ok(p, r["period"]) or norm_self(n, r["name"]): continue
        if t: tier = "P_A_resolved" if p["mode"] in ("single", "respectively", "appositive", "reverse", "multi_year_matched") else "P_B_resolved_ambiguous"
        elif CORP.search(n) and p["mode"] in ("single", "respectively", "appositive", "reverse", "multi_year_matched"): tier = "P_U_named_unresolved"
        else: continue
        key = t if t else "name:" + re.sub(r"[^a-z0-9]", "", n.lower())
        rows.append(dict(supplier=r["ticker"], supplier_name=r["name"], adsh=r["adsh"], customer_name=n, customer_ticker=t, entity_key=key, percent=pc, fy=int(str(r["period"])[:4]), source="prose", mode=p["mode"], tier=tier, evidence=p["evidence"]))
pr = pd.DataFrame(rows)
u = pd.concat([xk, pr], ignore_index=True)
# prose row corroborated by an XBRL row for the same supplier/customer/year (percent within 1pp) -> keep XBRL, mark corroborated
xi = {(a, b, c): d for a, b, c, d in zip(xk.supplier, xk.entity_key, xk.fy, xk.percent)}
u["xbrl_agrees"] = [(s, k, f) in xi and abs(xi[(s, k, f)] - p) <= 1.0 for s, k, f, p in zip(u.supplier, u.entity_key, u.fy, u.percent)]
u["dup_of_xbrl"] = (u.source == "prose") & pd.Series([(s, k, f) in xi for s, k, f in zip(u.supplier, u.entity_key, u.fy)], index=u.index)
u.to_csv(D + "relationships_unified.csv", index=False)
v = u[~u.dup_of_xbrl]
print("unified rows", len(v)); print(v.groupby(["source", "tier"]).agg(rows=("percent", "size"), suppliers=("supplier", "nunique"), pairs=("entity_key", lambda s: len(set(zip(v.loc[s.index, "supplier"], s))))))
print("unique suppliers", v.supplier.nunique(), "| unique customers (all)", v.entity_key.nunique(), "| unique pairs", len(set(zip(v.supplier, v.entity_key))))
r = v[v.customer_ticker.notna()]; pairs = set(zip(r.supplier, r.customer_ticker))
print("resolved pairs", len(pairs), "| resolved customers", r.customer_ticker.nunique(), "| tickers as customers w/ 3+ suppliers", int((r.groupby("customer_ticker").supplier.nunique() >= 3).sum()), "| 5+", int((r.groupby("customer_ticker").supplier.nunique() >= 5).sum()))
ev = pd.read_csv("data/pairs_phase2.csv")[["supplier", "customer"]].drop_duplicates(); P = set(zip(ev.supplier, ev.customer))
cand = set(pd.read_csv(D + "candidates_all.csv").ticker); inU = {p for p in P if p[0] in cand}
hi = v[v.tier.isin(["A_resolved_confirmed", "B_resolved_unconfirmed", "P_A_resolved"]) & v.customer_ticker.notna()]; hs = set(zip(hi.supplier, hi.customer_ticker))
print("event-study pairs", len(P), "| supplier in universe", len(inU), "| recalled (high-tier resolved)", len(P & hs), "| any tier", len(P & pairs), "| recall of in-universe:", round(len(P & hs) / len(inU), 3), round(len(P & pairs) / len(inU), 3))
