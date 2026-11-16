"""Resolve customer names to tickers, label relationship quality, and write the relationship table."""
import json, re, sys, pandas as pd
SRC = sys.argv[1] if len(sys.argv) > 1 else "exposure_pilot/data/extract_latest.jsonl"; OUT = sys.argv[2] if len(sys.argv) > 2 else "exposure_pilot/data/relationships_latest.csv"
tick = json.load(open("exposure_pilot/data/company_tickers.json")); SUF = re.compile(r"\b(inc|incorporated|corp|corporation|company|co|ltd|limited|llc|lp|plc|holdings|group|the|sa|ag|nv|de|cv|sab)\b")
def norm(s): s = s.lower().replace("&", " and ").replace("'", ""); s = re.sub(r"[^a-z0-9 ]+", " ", s); s = SUF.sub(" ", s); return re.sub(r"\s+", " ", s).strip()
by_title = {}; by_compact = {}
for v in tick.values(): by_title.setdefault(norm(v["title"]), []).append(v["ticker"]); by_compact.setdefault(norm(v["title"]).replace(" ", ""), []).append(v["ticker"])
ALIAS = {"apple": "AAPL", "microsoft": "MSFT", "amazon": "AMZN", "amazon com": "AMZN", "amazon web services": "AMZN", "google": "GOOGL", "alphabet": "GOOGL", "meta platforms": "META", "facebook": "META", "walmart": "WMT", "wal mart": "WMT", "wal mart stores": "WMT", "sams club": "WMT",
 "home depot": "HD", "lowes": "LOW", "lowes companies": "LOW", "costco": "COST", "costco wholesale": "COST", "target": "TGT", "cisco": "CSCO", "cisco systems": "CSCO", "dell": "DELL", "dell technologies": "DELL", "hp": "HPQ", "hp inc": "HPQ", "hewlett packard enterprise": "HPE", "lockheed martin": "LMT",
 "boeing": "BA", "general motors": "GM", "ford motor": "F", "ford": "F", "tesla": "TSLA", "verizon": "VZ", "verizon communications": "VZ", "verizon wireless": "VZ", "at and t": "T", "t mobile": "TMUS", "t mobile us": "TMUS", "cvs health": "CVS", "cvs": "CVS", "mckesson": "MCK", "cardinal health": "CAH",
 "cencora": "COR", "amerisourcebergen": "COR", "nvidia": "NVDA", "intel": "INTC", "advanced micro devices": "AMD", "amd": "AMD", "qualcomm": "QCOM", "broadcom": "AVGO", "micron technology": "MU", "micron": "MU", "taiwan semiconductor manufacturing": "TSM", "tsmc": "TSM", "oracle": "ORCL", "ibm": "IBM",
 "international business machines": "IBM", "pepsico": "PEP", "kroger": "KR", "best buy": "BBY", "dollar general": "DG", "deere": "DE", "john deere": "DE", "northrop grumman": "NOC", "raytheon": "RTX", "rtx": "RTX", "general electric": "GE", "ge aerospace": "GE", "united parcel service": "UPS", "fedex": "FDX",
 "johnson and johnson": "JNJ", "pfizer": "PFE", "abbvie": "ABBV", "merck": "MRK", "unitedhealth": "UNH", "comcast": "CMCSA", "disney": "DIS", "walt disney": "DIS", "netflix": "NFLX", "salesforce": "CRM", "sony": None, "samsung": None, "foxconn": None, "hon hai": None, "luxshare": None}
ALIAS_C = {k.replace(' ', ''): v for k, v in ALIAS.items()}
def resolve(words):
    n = norm(words)
    if n in ALIAS: return (ALIAS[n], "alias") if ALIAS[n] else (None, "foreign_or_private")
    if n in ALIAS_C: return (ALIAS_C[n], "alias") if ALIAS_C[n] else (None, "foreign_or_private")
    if n in by_title and len(by_title[n]) == 1: return by_title[n][0], "exact"
    nc = n.replace(" ", "")
    if nc in by_compact and len(set(by_compact[nc])) == 1: return by_compact[nc][0], "exact"
    c = [t for k, ts in by_title.items() if len(n) >= 6 and k.startswith(n + " ") for t in ts]
    if len(set(c)) == 1: return c[0], "prefix"
    return None, "none"
rows = []
for l in open(SRC):
    r = json.loads(l)
    for x in r["rows"]:
        if x["kind"] != "customer": continue
        t, mt = resolve(x["name_words"]) if x["entity_type"] == "named" else (None, "n/a")
        rev = bool(x["benchmark"] and re.search(r"Revenue|Sales", x["benchmark"])) and "Receivable" not in (x["benchmark"] or "")
        rows.append(dict(supplier=r["ticker"], supplier_name=r["name"], sic=r["sic"], adsh=r["adsh"], filed=r["filed"], cik=r["cik"], customer_member=x["member_local"], customer_name=x["name_words"], entity_type=x["entity_type"],
                         customer_ticker=t, match=mt, percent=x["percent"], scale_flag=x["scale_flag"], benchmark=x["benchmark"], revenue_basis=rev, segment_level=bool(x["extra_dims"]), extra_dims="|".join(x["extra_dims"]),
                         period_start=x["start"], period_end=x["end"], verify=x.get("verify", ""), evidence=x.get("evidence", "")))
df = pd.DataFrame(rows); df["fy_end"] = df.period_end.str[:4]; df["days"] = (pd.to_datetime(df.period_end) - pd.to_datetime(df.period_start)).dt.days
df.to_csv(OUT, index=False); print(len(df), "customer facts written to", OUT)
