"""Entity resolver v2: customer/supplier name -> listed ticker.
Adds: affiliate/suffix stripping, subsidiary and brand aliases (Optum -> UNH), multi-entity detection, CamelCase/space repair, and an alias table
built from the probe companies. Every result carries HOW it matched so the product can show it and reviews can audit it."""
import json, re, sys
sys.path.insert(0, "exposure_pilot/scripts")
import resolve_lib as V1
import pandas as pd

SEC = {v["ticker"] for v in json.load(open("exposure_pilot/data/company_tickers.json")).values()}
SUF = V1.SUF
def norm(s):
    s = str(s).lower().replace("&", " and ").replace("’", "").replace("'", "").replace("/", " ")
    s = re.sub(r"(?<=[a-z])(?=(?:of|and)\b)", " ", s) if False else s
    s = re.sub(r"\baffiliates?of\b", "affiliates of", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s); return re.sub(r"\s+", " ", SUF.sub(" ", s)).strip()
STRIP = [r"^(certain )?affiliates? of ", r"^subsidiaries of ", r"^other than .*", r"\b(and|including) (its|their|certain) (affiliates?|subsidiaries|subsidiary|related entit\w+)\b.*$", r"\band affiliates?\b.*$", r"\bformerly\b.*$", r"\bf k a\b.*$", r"\b(corporate|worldwide|north america|usa|us|international)$", r"\bvendor and .*$", r"\bseller$", r"\bsubcontractors?$"]
def clean(name):
    n = norm(name)
    for rx in STRIP: n = re.sub(rx, "", n).strip()
    return n

# brand / subsidiary / spelling aliases -> ticker  (only added when the ticker exists in the SEC file)
EXTRA = {"optum": "UNH", "optum rx": "UNH", "optum specialty pharmacy": "UNH", "united health care": "UNH", "unitedhealthcare": "UNH", "unitedhealth group": "UNH", "caremark": "CVS", "cvs caremark": "CVS", "aetna": "CVS", "express scripts": "CI",
         "sams club": "WMT", "wal mart": "WMT", "walmart": "WMT", "wal mart stores": "WMT", "amazon": "AMZN", "amazon web services": "AMZN", "aws": "AMZN", "google": "GOOGL", "google llc": "GOOGL", "youtube": "GOOGL", "alphabet": "GOOGL", "facebook": "META", "instagram": "META",
         "raytheon technologies": "RTX", "raytheon": "RTX", "pratt whitney": "RTX", "collins aerospace": "RTX", "hewlett packard": "HPQ", "hewlettpackard": "HPQ", "hewlett packard enterprise": "HPE", "toyota": "TM", "toyota motor": "TM", "honda": "HMC", "honda motor": "HMC",
         "shell": "SHEL", "royal dutch shell": "SHEL", "shell trading us": "SHEL", "shell trading": "SHEL", "bp america": "BP", "bp": "BP", "bp products north america": "BP", "petrobras": "PBR", "petroleo brasileiro": "PBR", "charter communications": "CHTR", "charter": "CHTR",
         "at and t": "T", "att": "T", "at and t wireless": "T", "verizon wireless": "VZ", "t mobile": "TMUS", "sprint": "TMUS", "comcast": "CMCSA", "xfinity": "CMCSA", "nbcuniversal": "CMCSA", "disney": "DIS", "walt disney": "DIS", "espn": "DIS",
         "mckesson": "MCK", "mc kesson": "MCK", "cardinal health": "CAH", "amerisourcebergen": "COR", "amerisource bergen": "COR", "ameri source bergen": "COR", "cencora": "COR", "walgreens": "WBA", "walgreens boots alliance": "WBA", "walgreen": "WBA",
         "general motors": "GM", "gm": "GM", "ford": "F", "ford motor": "F", "fiat chrysler": "STLA", "stellantis": "STLA", "chrysler": "STLA", "tesla": "TSLA", "boeing": "BA", "lockheed martin": "LMT", "northrop grumman": "NOC", "general dynamics": "GD", "l3harris": "LHX",
         "exxon mobil": "XOM", "exxonmobil": "XOM", "exxon": "XOM", "exxon mobile": "XOM", "chevron": "CVX", "conocophillips": "COP", "phillips 66": "PSX", "marathon petroleum": "MPC", "valero": "VLO", "home depot": "HD", "lowes": "LOW", "costco": "COST", "target": "TGT", "kroger": "KR",
         "best buy": "BBY", "apple": "AAPL", "microsoft": "MSFT", "nvidia": "NVDA", "intel": "INTC", "cisco": "CSCO", "dell": "DELL", "dell technologies": "DELL", "ibm": "IBM", "oracle": "ORCL", "qualcomm": "QCOM", "broadcom": "AVGO", "micron": "MU", "micron technology": "MU",
         "taiwan semiconductor manufacturing": "TSM", "tsmc": "TSM", "pepsico": "PEP", "pepsi": "PEP", "coca cola": "KO", "coca cola company": "KO", "procter and gamble": "PG", "johnson and johnson": "JNJ", "pfizer": "PFE", "merck": "MRK", "abbvie": "ABBV", "eli lilly": "LLY", "lilly": "LLY",
         "amgen": "AMGN", "gilead": "GILD", "gilead sciences": "GILD", "bristol myers squibb": "BMY", "bristol myers": "BMY", "medtronic": "MDT", "abbott": "ABT", "abbott laboratories": "ABT", "humana": "HUM", "elevance health": "ELV", "anthem": "ELV", "centene": "CNC", "cigna": "CI",
         "ups": "UPS", "united parcel service": "UPS", "fedex": "FDX", "federal express": "FDX", "deere": "DE", "john deere": "DE", "caterpillar": "CAT", "honeywell": "HON", "general electric": "GE", "ge aerospace": "GE", "ge vernova": "GEV", "visa": "V", "mastercard": "MA", "paypal": "PYPL", "uber": "UBER", "airbnb": "ABNB",
         "mcdonalds": "MCD", "starbucks": "SBUX", "nike": "NKE", "tjx": "TJX", "tj maxx": "TJX", "ross stores": "ROST", "macys": "M", "kohls": "KSS", "dollar general": "DG", "dollar tree": "DLTR", "sysco": "SYY", "us foods": "USFD", "tyson foods": "TSN", "kraft heinz": "KHC", "mondelez": "MDLZ", "general mills": "GIS",
         "united airlines": "UAL", "delta air lines": "DAL", "american airlines": "AAL", "southwest airlines": "LUV", "salesforce": "CRM", "adobe": "ADBE", "netflix": "NFLX", "spotify": "SPOT", "super micro computer": "SMCI", "coreweave": "CRWV", "applied materials": "AMAT", "lam research": "LRCX", "kla": "KLAC", "texas instruments": "TXN"}
EXTRA_C = {k.replace(" ", ""): v for k, v in EXTRA.items()}
def _ok(t): return t if t in SEC else None
AND_SPLIT = re.compile(r"\s+and\s+")

AFFIL = re.compile(r"^(?:and )?(?:its |their |certain )?(?:affiliates?|affiliated (?:companies|entities)|subsidiar(?:y|ies)|related entit(?:y|ies))$")
BENIGN = set("stores store wireless affiliates affiliate subsidiaries subsidiary group holdings usa us north america americas retail health healthcare services enterprise enterprises pharma pharmaceuticals sams club motor motors company corporation technologies systems space plasma biologics specialty pharmacy insurance rx".split())
def _exact(n):
    for key in (n, n.replace(" ", "")):
        if key in EXTRA and _ok(EXTRA[key]): return EXTRA[key], "alias"
        if key in EXTRA_C and _ok(EXTRA_C[key]): return EXTRA_C[key], "alias"
    t, how = V1.resolve(n)
    if t and how in ("exact", "alias"): return t, how
    nc = n.replace(" ", "")
    if nc in V1.by_compact and len(set(V1.by_compact[nc])) == 1: return V1.by_compact[nc][0], "exact"
    return None, "none"

def resolve2(name):
    """-> (ticker or None, how). how in: alias | exact | prefix | aggregate | none | empty. Precision first: aggregates and unknown remainders never resolve."""
    raw = str(name)
    if re.search(r"[a-z]\.[A-Z]", raw) or re.search(r"\b(subcontractors?|other than|agreement|vendor|seller)\b", raw, re.I) and not re.search(r"\bamazon vendor", raw, re.I): return None, "aggregate"
    if raw.strip().lower() in ("shell company", "shell"): return (None, "ambiguous")
    n0 = norm(raw)
    if not n0: return None, "empty"
    t, how = _exact(n0)
    if t: return t, how
    if " and " in n0:
        left, _, right = n0.partition(" and ")
        if AFFIL.match(right.strip()) or AFFIL.match("and " + right.strip()): n0 = left.strip()
        else: return None, "aggregate"
        t, how = _exact(n0)
        if t: return t, how
    n = clean(n0)
    if not n: return None, "empty"
    t, how = _exact(n)
    if t: return t, how
    toks = n.split()
    for k in range(len(toks) - 1, 0, -1):       # unique known name followed only by benign words ("walmart stores", "humana insurance")
        pre = " ".join(toks[:k]); rest = toks[k:]
        t, how = _exact(pre)
        if t and all(w in BENIGN for w in rest): return t, "prefix"
    return None, "none"

if __name__ == "__main__":
    v = pd.read_csv("exposure_pilot/data/relationships_v5.csv"); n = v[(v.entity_type == "named")].copy()
    un = n[n.customer_ticker.isna()].drop_duplicates("customer_name").copy()
    res = [resolve2(x) for x in un.customer_name]; un["t2"] = [r[0] for r in res]; un["how"] = [r[1] for r in res]
    print("distinct unresolved names:", len(un), "| newly resolved:", int(un.t2.notna().sum()), "| multi_entity flagged:", int((un.how == "multi_entity").sum()))
    print(un.how.value_counts().to_dict()); print(un[un.t2.notna()][["customer_name", "t2", "how"]].head(40).to_string())
