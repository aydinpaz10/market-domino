"""Export static JSON for the Next.js app (web/public/data). Verified core, lower-confidence candidates and event-study aggregates stay in separate files."""
import json, re, pathlib, pandas as pd
OUT = pathlib.Path("web/public/data"); (OUT / "company").mkdir(parents=True, exist_ok=True)
core = pd.read_csv("exposure_pilot/app_data/exposure_core.csv"); core["evidence"] = core.evidence.fillna(""); core["confirmed"] = core.tier.eq("A_resolved_confirmed")
cand = pd.read_csv("exposure_pilot/app_data/exposure_candidates.csv"); cand["evidence"] = cand.evidence.fillna("")
fix = lambda x: re.sub(r"\s+", " ", str(x)).strip()
LAST = int(core.filing_fy.max())

def series_rows(g):
    return [dict(fy=int(r.fy), pct=round(float(r.percent), 2), confirmed=bool(r.confirmed), evidence=fix(r.evidence)) for r in g.sort_values("fy").itertuples()]

pairs = []
for (s, c), g in core.sort_values("fy").groupby(["supplier", "customer_ticker"]):
    last = g.iloc[-1]; sr = series_rows(g)
    pairs.append(dict(supplier=s, supplierName=last.supplier_name, industry=last.industry, customer=c, customerName=last.customer, latestFy=int(last.fy), latestPct=sr[-1]["pct"], firstFy=sr[0]["fy"], firstPct=sr[0]["pct"],
                      years=len(sr), confirmed=bool(last.confirmed), filingUrl=last.filing_url, filingFy=int(last.filing_fy), notInNewest=bool(last.fy < last.filing_fy), series=sr))

OVERRIDE = {"MCK": "McKesson", "AMZN": "Amazon", "COR": "Cencora", "CAH": "Cardinal Health", "WMT": "Walmart", "HD": "The Home Depot", "LOW": "Lowe's", "XOM": "ExxonMobil", "PCAR": "PACCAR", "RTX": "RTX", "NVDA": "NVIDIA", "GM": "General Motors", "F": "Ford",
            "AAPL": "Apple", "MSFT": "Microsoft", "GOOGL": "Alphabet", "META": "Meta", "TGT": "Target", "COST": "Costco", "VZ": "Verizon", "T": "AT&T", "TMUS": "T-Mobile", "NOC": "Northrop Grumman", "LMT": "Lockheed Martin", "BA": "Boeing", "CVS": "CVS Health", "KR": "Kroger",
            "PFE": "Pfizer", "GILD": "Gilead Sciences", "CVX": "Chevron", "ORCL": "Oracle", "INTC": "Intel", "CSCO": "Cisco", "HPQ": "HP", "DELL": "Dell Technologies", "UNH": "UnitedHealth", "ELV": "Elevance Health", "HUM": "Humana", "CNC": "Centene", "BIIB": "Biogen", "MRK": "Merck", "JNJ": "Johnson & Johnson", "ABBV": "AbbVie", "BWA": "BorgWarner", "BLK": "BlackRock", "CTS": "CTS", "CTRE": "CareTrust REIT", "AMKR": "Amkor Technology", "ANIP": "ANI Pharmaceuticals", "IPW": "iPower", "PSNL": "Personalis", "IVFH": "Innovative Food Holdings"}
SUFFIX = re.compile(r"(?:,?\s+(?:inc|incorporated|corp|corporation|co|company|ltd|limited|llc|lp|plc|l\.p\.|n\.v\.|s\.a\.)\.?)+$|\s*/[A-Za-z]+/?\s*$", re.I)
def short(t, legal):
    if t in OVERRIDE: return OVERRIDE[t]
    n = re.sub(r"\s+", " ", str(legal)).strip(); prev = None
    while prev != n: prev = n; n = SUFFIX.sub("", n).strip(" ,")
    n = re.sub(r"\bCom$", ".com", n); n = " ".join({"Reit": "REIT", "Sa": "SA", "Usa": "USA", "Us": "US", "Llc": "LLC", "Lp": "LP", "Nv": "NV", "Ab": "AB", "Ag": "AG"}.get(w, w) for w in n.split()); return n or legal
names, ind = {}, {}
for p in pairs:
    names[p["supplier"]] = p["supplierName"]; ind[p["supplier"]] = p["industry"]
for p in pairs: names.setdefault(p["customer"], p["customerName"])
legal = dict(names); names = {t: short(t, v) for t, v in legal.items()}
tickers = sorted(names)

def slim(p, role):  # noqa  # what the other side looks like from the company's perspective
    o = p["supplier"] if role == "dependents" else p["customer"]
    return dict(ticker=o, name=names[o], legalName=legal[o], industry=ind.get(o), latestFy=p["latestFy"], latestPct=p["latestPct"], firstFy=p["firstFy"], firstPct=p["firstPct"], years=p["years"],
                confirmed=p["confirmed"], filingUrl=p["filingUrl"], notInNewest=p["notInNewest"], series=p["series"])

companies = []
for t in tickers:
    dep = [slim(p, "dependents") for p in pairs if p["customer"] == t]   # suppliers that depend on t
    cus = [slim(p, "customers") for p in pairs if p["supplier"] == t]    # customers t depends on
    dep.sort(key=lambda x: -x["latestPct"]); cus.sort(key=lambda x: -x["latestPct"])
    json.dump(dict(ticker=t, name=names[t], legalName=legal[t], industry=ind.get(t), dependents=dep, customers=cus), open(OUT / "company" / f"{t}.json", "w"), separators=(",", ":"))
    companies.append(dict(t=t, n=names[t], l=legal[t], i=ind.get(t), d=len(dep), c=len(cus), top=max([x["latestPct"] for x in dep + cus] or [0])))
json.dump(companies, open(OUT / "companies.json", "w"), separators=(",", ":"))

for p in pairs: p["supplierName"] = names[p["supplier"]]; p["customerName"] = names[p["customer"]]
scr = [{k: v for k, v in p.items() if k not in ("series",)} | dict(trend=[[x["fy"], x["pct"]] for x in p["series"]]) for p in pairs]
json.dump(scr, open(OUT / "pairs.json", "w"), separators=(",", ":"))

# lower-confidence candidates: separate file, never merged with the verified pairs
cj = [dict(supplier=r.supplier, supplierName=r.supplier_name, customer=(r.customer if isinstance(r.customer, str) else str(r.customer)), customerTicker=(r.customer_ticker if isinstance(r.customer_ticker, str) else None), fy=int(r.fy), pct=round(float(r.percent), 2),
           method=r.method, measuredPrecision=r.measured_precision, evidence=fix(r.evidence), filingUrl=r.filing_url) for r in cand.sort_values(["fy", "percent"], ascending=False).itertuples()]
json.dump(cj, open(OUT / "candidates.json", "w"), separators=(",", ":"))

# event study: aggregate results + the SEC-quoted supply links (no per-event price-derived data)
R = json.load(open("app_data/results.json")); nm = json.load(open("app_data/names.json")); ep = pd.read_csv("app_data/pairs.csv")
tested = set(pd.read_csv("app_data/events.csv").pair)
links = [dict(supplier=r.supplier, customer=r.customer, supplierName=nm.get(r.supplier, r.supplier), customerName=nm.get(r.customer, r.customer), filingDate=r.filing_date, period=str(r.period), quote=fix(r.evidence_quote), url=r.url, sourceFiler=r.source_filer, tested=r.pair in tested) for r in ep.itertuples()]
json.dump(dict(results=R, links=links), open(OUT / "research.json", "w"), separators=(",", ":"))

meta = dict(suppliers=int(core.supplier.nunique()), customers=int(core.customer_ticker.nunique()), relationships=len(pairs), pairYears=len(core), filings=int(core.filing_url.nunique()), textConfirmed=int(sum(p["confirmed"] for p in pairs)),
            companies=len(companies), candidateRows=len(cj), candidateSuppliers=int(cand.supplier.nunique()), eventStudyLinks=len(links), medianPct=round(float(pd.Series([p["latestPct"] for p in pairs]).median()), 1),
            notInNewest=int(sum(p["notInNewest"] for p in pairs)), over25=int(sum(p["latestPct"] >= 25 for p in pairs)), fyRange=[int(core.fy.min()), int(core.fy.max())], dataThrough="10-K filings filed June 2025 to November 2026",
            industries=sorted(set(i for i in ind.values() if i)))
json.dump(meta, open(OUT / "meta.json", "w"), indent=1)
print(meta["suppliers"], "suppliers;", meta["customers"], "customers;", meta["relationships"], "relationships;", meta["companies"], "company pages;", meta["candidateRows"], "candidate rows;", len(links), "event-study links")
