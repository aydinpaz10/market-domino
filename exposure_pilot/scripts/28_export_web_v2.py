"""Web export v2. Reads the FROZEN v1 verified core plus, only where the validation gate passed, the v2 additions.
Verified percentage relationships, documented (no percentage) relationships and unverified leads go to separate files.
Also builds the all-listed-companies search index with aliases and a research status per company."""
import json, re, pathlib, sys, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import resolve_v2 as R2
D = "exposure_pilot/data/"; A = "exposure_pilot/app_data/"; OUT = pathlib.Path("web/public/data")
import shutil; shutil.rmtree(OUT / "company", ignore_errors=True); (OUT / "company").mkdir(parents=True, exist_ok=True)
gate = json.load(open(D + "release_gate.json")) if pathlib.Path(D + "release_gate.json").exists() else dict(include_v2_verified=False, include_documented=False, include_v2_leads=False)
fix = lambda x: re.sub(r"\s+", " ", str(x)).strip()

# ---------- verified pairs (v1 frozen + gated v2)
core = pd.read_csv(A + "exposure_core.csv"); core["source"] = "v1"
if gate.get("include_v2_verified"): core = pd.concat([core, pd.read_csv(A + "exposure_v2_new.csv").assign(source="v2")], ignore_index=True)
if gate.get("include_v2_text"): core = pd.concat([core, pd.read_csv(A + "exposure_v2_text.csv").assign(source="v2t")], ignore_index=True)
core["evidence"] = core.evidence.fillna(""); core["confirmed"] = core.tier.eq("A_resolved_confirmed")
def series_rows(g): return [dict(fy=int(r.fy), pct=round(float(r.percent), 2), confirmed=bool(r.confirmed), evidence=fix(r.evidence)) for r in g.sort_values("fy").itertuples()]
pairs = []
for (s, c), g in core.sort_values("fy").groupby(["supplier", "customer_ticker"]):
    last = g.iloc[-1]; sr = series_rows(g)
    pairs.append(dict(supplier=s, supplierName=last.supplier_name, industry=last.industry, customer=c, customerName=last.customer, latestFy=int(last.fy), latestPct=sr[-1]["pct"], firstFy=sr[0]["fy"], firstPct=sr[0]["pct"], years=len(sr),
                      confirmed=bool(last.confirmed), filingUrl=last.filing_url, filingFy=int(last.filing_fy), notInNewest=bool(last.fy < last.filing_fy), series=sr, source=last.source, nameInFiling=fix(last.name_in_filing), resolution=str(last.resolution)))
# ---------- names
exch = json.load(open(D + "company_tickers_exchange.json")); ex = [dict(zip(exch["fields"], r)) for r in exch["data"]]
FUND = re.compile(r"\b(ETF|ETN|Fund|ProShares|iShares|SPDR|Invesco|Vanguard|Direxion|WisdomTree|Index)\b", re.I)
exlisted = {r["ticker"]: r for r in ex if r["exchange"] in ("Nasdaq", "NYSE", "CBOE") and not FUND.search(r["name"] or "")}
OV = {"MCK": "McKesson", "AMZN": "Amazon", "COR": "Cencora", "CAH": "Cardinal Health", "WMT": "Walmart", "HD": "The Home Depot", "LOW": "Lowe's", "XOM": "ExxonMobil", "PCAR": "PACCAR", "RTX": "RTX", "NVDA": "NVIDIA", "GM": "General Motors", "F": "Ford", "AAPL": "Apple", "MSFT": "Microsoft", "GOOGL": "Alphabet", "GOOG": "Alphabet (Class C)", "META": "Meta", "TGT": "Target", "COST": "Costco", "VZ": "Verizon", "T": "AT&T", "TMUS": "T-Mobile", "NOC": "Northrop Grumman", "LMT": "Lockheed Martin", "BA": "Boeing", "CVS": "CVS Health", "KR": "Kroger", "PFE": "Pfizer", "GILD": "Gilead Sciences", "CVX": "Chevron", "ORCL": "Oracle", "INTC": "Intel", "CSCO": "Cisco", "HPQ": "HP", "DELL": "Dell Technologies", "UNH": "UnitedHealth", "ELV": "Elevance Health", "HUM": "Humana", "CNC": "Centene", "BIIB": "Biogen", "MRK": "Merck", "JNJ": "Johnson & Johnson", "ABBV": "AbbVie", "BWA": "BorgWarner", "BLK": "BlackRock", "CTS": "CTS", "CTRE": "CareTrust REIT", "AMKR": "Amkor Technology", "ANIP": "ANI Pharmaceuticals", "IPW": "iPower", "PSNL": "Personalis", "IVFH": "Innovative Food Holdings", "TSLA": "Tesla", "NFLX": "Netflix", "AMD": "AMD", "AVGO": "Broadcom", "CRM": "Salesforce", "IBM": "IBM", "KO": "Coca-Cola", "PEP": "PepsiCo", "PG": "Procter & Gamble", "MCD": "McDonald's", "NKE": "Nike", "SBUX": "Starbucks", "DIS": "Disney", "V": "Visa", "MA": "Mastercard", "JPM": "JPMorgan Chase", "BAC": "Bank of America", "WFC": "Wells Fargo", "GS": "Goldman Sachs", "UPS": "UPS", "FDX": "FedEx", "GE": "GE Aerospace", "HON": "Honeywell", "CAT": "Caterpillar", "DE": "Deere", "COP": "ConocoPhillips", "SHEL": "Shell", "BP": "BP", "TM": "Toyota", "PBR": "Petrobras"}
SUFFIX = re.compile(r"(?:,?\s+(?:inc|incorporated|corp|corporation|co|company|ltd|limited|llc|lp|plc|l\.p\.|n\.v\.|s\.a\.|/[a-z]+/?)\.?)+$|\s*/[A-Za-z]+/?\s*$", re.I)
def pretty(raw):
    n = re.sub(r"\s+", " ", str(raw)).strip()
    if n.isupper() and len(n) > 4: n = n.title()
    n = re.sub(r"'S\b", "'s", n); return n
def short(t, legal):
    if t in OV: return OV[t]
    n = pretty(legal); prev = None
    while prev != n: prev = n; n = SUFFIX.sub("", n).strip(" ,")
    n = re.sub(r"\bCom$", ".com", n); n = " ".join({"Reit": "REIT", "Sa": "SA", "Usa": "USA", "Us": "US", "Llc": "LLC", "Lp": "LP", "Nv": "NV", "Ab": "AB", "Ag": "AG"}.get(w, w) for w in n.split()); return n or pretty(legal)
legal, ind = {}, {}
for p in pairs:
    legal[p["supplier"]] = p["supplierName"]; ind[p["supplier"]] = p["industry"]; legal.setdefault(p["customer"], p["customerName"])
for t, r in exlisted.items(): legal.setdefault(t, pretty(r["name"]))
# ---------- documented (no percentage) relationships: gated, separate, never used by calculators
doc = pd.read_csv(D + "documented_candidates.csv", dtype={"cik": str}) if gate.get("include_documented") else pd.DataFrame(columns=["supplier", "supplier_name", "customer_name", "customer_ticker", "cue", "fy", "evidence", "cik", "adsh"])
vp = {(p["supplier"], p["customer"]) for p in pairs}; doc = doc[[(s, c) not in vp for s, c in zip(doc.supplier, doc.customer_ticker)]]
for r in doc.itertuples():
    legal.setdefault(r.supplier, pretty(r.supplier_name)); legal.setdefault(r.customer_ticker, pretty(r.customer_name))
names = {t: short(t, v) for t, v in legal.items()}
docs = [dict(supplier=r.supplier, supplierName=names[r.supplier], customer=r.customer_ticker, customerName=names[r.customer_ticker], nameInFiling=fix(r.customer_name), cue=r.cue, fy=int(r.fy), evidence=fix(r.evidence),
             filingUrl=f"https://www.sec.gov/Archives/edgar/data/{int(r.cik)}/{str(r.adsh).replace('-', '')}/") for r in doc.itertuples()]
json.dump(docs, open(OUT / "documented.json", "w"), separators=(",", ":"))

# ---------- processed filers, disclosure facts
import glob
import glob
cand = pd.concat([pd.read_csv(f, dtype={"cik": str}) for f in ["exposure_pilot/data/candidates_all.csv"] + sorted(glob.glob(D + "candidates_expand*.csv"))]).drop_duplicates("adsh")
proc_cik = {str(c).lstrip("0") for c in cand.cik}                                   # SEC filer IDs whose own latest annual report we read
cik_of = {t: str(r["cik"]).lstrip("0") for t, r in exlisted.items()}
fx = pd.read_csv(D + "relationships_v2_all.csv", usecols=["cik", "entity_type"], dtype=str); fx["cik"] = fx.cik.str.lstrip("0"); nfact = fx.groupby(["cik", "entity_type"]).size().unstack(fill_value=0)
nolookup = {json.loads(l)["ticker"] for l in open(D + "expand2_lookup.jsonl") if not json.loads(l).get("found")} if pathlib.Path(D + "expand2_lookup.jsonl").exists() else set()
def screened(t): return cik_of.get(t) in proc_cik
def own_status(t):
    c = cik_of.get(t)
    if c not in proc_cik: return "not_researched"
    named = int(nfact.loc[c, "named"]) if c in nfact.index and "named" in nfact.columns else 0; anon = int(nfact.loc[c, "anonymous"]) if c in nfact.index and "anonymous" in nfact.columns else 0
    return "insufficient" if (named + anon) > 0 else "none_found"
def edge(p, role):
    o = p["supplier"] if role == "dependents" else p["customer"]
    return dict(ticker=o, name=names[o], legalName=legal[o], industry=ind.get(o), latestFy=p["latestFy"], latestPct=p["latestPct"], firstFy=p["firstFy"], firstPct=p["firstPct"], years=p["years"], confirmed=p["confirmed"], filingUrl=p["filingUrl"],
                notInNewest=p["notInNewest"], series=p["series"], source=p["source"], nameInFiling=p["nameInFiling"], resolution=p["resolution"])
def dedge(d, role):
    o = d["supplier"] if role == "dependents" else d["customer"]
    return dict(ticker=o, name=names[o], legalName=legal[o], cue=d["cue"], fy=d["fy"], evidence=d["evidence"], filingUrl=d["filingUrl"], nameInFiling=d["nameInFiling"])

# ---------- index (all listed companies + every covered ticker) with status
ALIAS = {}
for k, v in R2.EXTRA.items(): ALIAS.setdefault(v, set()).add(k)
probe = pd.read_csv(D + "probe_companies.csv").fillna("")
for r in probe.itertuples():
    for a in [x for x in r.aliases.split("|") if x] + [r.name]: ALIAS.setdefault(r.ticker, set()).add(re.sub(r"[^a-z0-9 ]+", "", a.lower().replace("&", "and")).strip())
every = sorted(set(exlisted) | set(legal))
index, covered = [], []
for t in every:
    dep = [edge(p, "dependents") for p in pairs if p["customer"] == t]; cus = [edge(p, "customers") for p in pairs if p["supplier"] == t]
    ddep = [dedge(d, "dependents") for d in docs if d["customer"] == t]; dcus = [dedge(d, "customers") for d in docs if d["supplier"] == t]
    dep.sort(key=lambda x: -x["latestPct"]); cus.sort(key=lambda x: -x["latestPct"])
    own = own_status(t); sup_st = "verified" if cus else "documented" if dcus else own; cust_st = "verified" if dep else "documented" if ddep else "searched_none"
    top = "verified" if (dep or cus) else "documented" if (ddep or dcus) else ("insufficient" if own == "insufficient" else "none_found" if own == "none_found" else "not_researched")
    n = names.get(t) or short(t, legal[t])
    index.append(dict(t=t, n=n, l=legal[t], i=ind.get(t), d=len(dep), c=len(cus), dd=len(ddep), dc=len(dcus), top=max([x["latestPct"] for x in dep + cus] or [0]), st=top, ss=sup_st, cs=cust_st, p=1 if screened(t) else 0, a=sorted(ALIAS.get(t, []))))
    if dep or cus or ddep or dcus:
        covered.append(t); json.dump(dict(ticker=t, name=n, legalName=legal[t], industry=ind.get(t), dependents=dep, customers=cus, documented=dict(asCustomer=ddep, asSupplier=dcus), status=dict(asSupplier=sup_st, asCustomer=cust_st)), open(OUT / "company" / f"{t}.json", "w"), separators=(",", ":"))
# internal research universe (every listed company, with screening status); NOT published
uni = pd.DataFrame([dict(ticker=x["t"], name=x["l"], status=x["st"], screened=x["p"], no_us_annual_report_in_window=int(x["t"] in nolookup), verified_relationships=x["d"] + x["c"], documented_relationships=x["dd"] + x["dc"], dependents=x["d"], customers=x["c"], doc_as_customer=x["dd"], doc_as_supplier=x["dc"]) for x in index])
uni.to_csv(D + "universe_status.csv", index=False)
public = [x for x in index if (x["d"] + x["c"] + x["dd"] + x["dc"]) > 0]          # searchable = at least one verified OR documented relationship
json.dump(public, open(OUT / "index.json", "w"), separators=(",", ":"))
json.dump(public, open(OUT / "companies.json", "w"), separators=(",", ":"))
for p in pairs: p["supplierName"] = names[p["supplier"]]; p["customerName"] = names[p["customer"]]
json.dump([{k: v for k, v in p.items() if k != "series"} | dict(trend=[[x["fy"], x["pct"]] for x in p["series"]]) for p in pairs], open(OUT / "pairs.json", "w"), separators=(",", ":"))

# ---------- unverified leads (v1 leads + gated v2 leads), deduplicated against verified pairs
cand_l = pd.read_csv(A + "exposure_candidates.csv"); cand_l["evidence"] = cand_l.evidence.fillna("")
cj = [dict(supplier=r.supplier, supplierName=r.supplier_name, customer=str(r.customer), customerTicker=(r.customer_ticker if isinstance(r.customer_ticker, str) else None), fy=int(r.fy), pct=round(float(r.percent), 2), method=r.method, measuredPrecision=r.measured_precision, evidence=fix(r.evidence), filingUrl=r.filing_url)
      for r in cand_l.sort_values(["fy", "percent"], ascending=False).itertuples() if (r.supplier, r.customer_ticker) not in vp and (r.supplier, r.customer_ticker) not in {(d["supplier"], d["customer"]) for d in docs}]
if gate.get("include_v2_leads"):
    l2 = pd.read_csv(D + "leads_v2.csv", dtype={"cik": str}); have = {(x["supplier"], x["customerTicker"]) for x in cj}
    for r in l2.sort_values(["fy", "percent"], ascending=False).itertuples():
        if (r.supplier, r.customer_ticker) in vp or (r.supplier, r.customer_ticker) in have or (r.supplier, r.customer_ticker) in {(d["supplier"], d["customer"]) for d in docs}: continue
        cj.append(dict(supplier=r.supplier, supplierName=pretty(r.supplier_name), customer=names.get(r.customer_ticker, r.customer_name), customerTicker=r.customer_ticker, fy=int(r.fy), pct=round(float(r.percent), 2), method="Read from filing text, listed company (v2 rules)",
                       measuredPrecision=gate.get("leads_precision_label", "about 85% (reviewed)"), evidence=fix(r.evidence), filingUrl=f"https://www.sec.gov/Archives/edgar/data/{int(r.cik)}/{str(r.adsh).replace('-', '')}/"))
json.dump(cj, open(OUT / "candidates.json", "w"), separators=(",", ":"))

# ---------- event study aggregates (unchanged)
R = json.load(open("app_data/results.json")); nm = json.load(open("app_data/names.json")); ep = pd.read_csv("app_data/pairs.csv"); tested = set(pd.read_csv("app_data/events.csv").pair)
links = [dict(supplier=r.supplier, customer=r.customer, supplierName=nm.get(r.supplier, r.supplier), customerName=nm.get(r.customer, r.customer), filingDate=r.filing_date, period=str(r.period), quote=fix(r.evidence_quote), url=r.url, sourceFiler=r.source_filer, tested=r.pair in tested) for r in ep.itertuples()]
json.dump(dict(results=R, links=links), open(OUT / "research.json", "w"), separators=(",", ":"))
st = pd.Series([x["st"] for x in index]).value_counts().to_dict(); screened = int(sum(x["p"] for x in index))
vsup = {p["supplier"] for p in pairs}; vcus = {p["customer"] for p in pairs}; vco = vsup | vcus
dsup = {d["supplier"] for d in docs}; dcus = {d["customer"] for d in docs}; dco = dsup | dcus
uni_f = uni.assign(cik=uni.ticker.map(cik_of)); n_filers = int(uni_f.cik.nunique()); n_screened_f = int(uni_f[uni_f.screened == 1].cik.nunique())
meta = dict(
    # --- verified percentage relationships (supplier-customer pairs)
    relationships=len(pairs), pairYears=len(core), suppliers=len(vsup), customers=len(vcus), verifiedCompanies=len(vco), companiesInBothRoles=len(vsup & vcus),
    filings=int(core.filing_url.nunique()), textConfirmed=int(sum(p["confirmed"] for p in pairs)), v2Included=bool(gate.get("include_v2_verified")), v2Pairs=int(sum(p["source"] == "v2" for p in pairs)), textReadPairs=int(sum(p["source"] == "v2t" for p in pairs)),
    medianPct=round(float(pd.Series([p["latestPct"] for p in pairs]).median()), 1), notInNewest=int(sum(p["notInNewest"] for p in pairs)), over25=int(sum(p["latestPct"] >= 25 for p in pairs)),
    fyRange=[int(core.fy.min()), int(core.fy.max())], dataThrough="10-K filings filed June 2025 to November 2026", industries=sorted(set(i for i in ind.values() if i)),
    # --- documented named-customer relationships (no percentage)
    documented=len(docs), documentedSuppliers=len(dsup), documentedCustomers=len(dcus), documentedCompanies=len(dco), documentedOnlyCompanies=len(dco - vco),
    # --- unverified leads (never searchable, never used in calculations)
    candidateRows=len(cj), leadPairs=len({(x["supplier"], x["customerTicker"] or x["customer"]) for x in cj}), candidateSuppliers=int(pd.Series([x["supplier"] for x in cj]).nunique()),
    # --- search and screening. Companies are counted as unique SEC filers, not tickers (one filer can have several share-class tickers).
    searchable=len(public), indexCompanies=len(public), companies=len(public), screened=n_screened_f, listedUniverse=n_filers, annualReportsRead=int(len(cand)), filingsSearched=int(len(cand)),
    eventStudyLinks=len(links), statusCounts={k: v for k, v in st.items() if k in ("verified", "documented")}, gate=gate)
json.dump(meta, open(OUT / "meta.json", "w"), indent=1)
print("verified pairs", len(pairs), "| documented", len(docs), "| leads rows", len(cj), "| SEARCHABLE", len(public), "| screened filers", n_screened_f, "of", n_filers, "| annual reports read", len(cand))
