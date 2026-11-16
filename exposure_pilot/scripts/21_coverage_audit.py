"""Coverage audit: for each probe company, what does the product show today, and why."""
import json, re, pandas as pd
D = "exposure_pilot/data/"; W = "web/public/data/"
probe = pd.read_csv(D + "probe_companies.csv").fillna("")
comp = {c["t"]: c for c in json.load(open(W + "companies.json"))}
leads = json.load(open(W + "candidates.json")); cand = pd.read_csv(D + "candidates_all.csv", dtype={"cik": str})
universe = set(cand.ticker); sec = json.load(open(D + "company_tickers.json")); sec_t = {v["ticker"] for v in sec.values()}
lead_cust = {}; lead_sup = {}
for l in leads:
    if l["customerTicker"]: lead_cust.setdefault(l["customerTicker"], set()).add(l["supplier"])
    lead_sup.setdefault(l["supplier"], set()).add(l["customer"])
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
lead_names = {}
for l in leads: lead_names.setdefault(norm(l["customer"]), set()).add(l["supplier"])
rows = []
for r in probe.itertuples():
    c = comp.get(r.ticker); keys = [norm(r.name)] + [norm(a) for a in r.aliases.split("|") if a]
    lead_name_hits = set().union(*[lead_names.get(k, set()) for k in keys]) if keys else set()
    ver_cust = c["d"] if c else 0; ver_sup = c["c"] if c else 0
    nlead = len(lead_cust.get(r.ticker, set()) | lead_name_hits) + len(lead_sup.get(r.ticker, set()))
    if ver_cust or ver_sup: state = "verified_relationships"
    elif nlead: state = "leads_only"
    elif r.ticker in universe: state = "filer_processed_no_named_customers"
    elif r.ticker in sec_t: state = "not_in_universe"
    else: state = "no_sec_ticker"
    rows.append(dict(ticker=r.ticker, name=r.name, verified_as_customer=ver_cust, verified_as_supplier=ver_sup, lead_rows=nlead, in_index=bool(c), in_universe=r.ticker in universe, state=state))
a = pd.DataFrame(rows); a.to_csv(D + "coverage_audit_probe.csv", index=False)
print("probe companies:", len(a)); print(a.state.value_counts().to_string())
print("\nfound by product search today (any verified relationship):", int((a.state == "verified_relationships").sum()), f"({(a.state == 'verified_relationships').mean():.0%})")
print("in search index at all:", int(a.in_index.sum()), "| not in index (search returns nothing):", int((~a.in_index).sum()))
print("verified as CUSTOMER (someone depends on them):", int((a.verified_as_customer > 0).sum()), "| as SUPPLIER:", int((a.verified_as_supplier > 0).sum()))
print("\nlargest filers processed with no named customer:", a[a.state == "filer_processed_no_named_customers"].ticker.tolist()[:40])
print("not in universe:", a[a.state == "not_in_universe"].ticker.tolist())
