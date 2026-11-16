"""Discover named-customer disclosures across industries with SEC full-text search, then verify in the filing text."""
import os, re, json, time, pathlib, requests
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
CUST = {"WMT":["Walmart","Wal-Mart"],"TGT":["Target Corporation"],"COST":["Costco"],"HD":["Home Depot"],"LOW":["Lowe's"],"AMZN":["Amazon"],"AAPL":["Apple Inc"],
 "MSFT":["Microsoft"],"GOOGL":["Alphabet","Google"],"META":["Meta Platforms"],"TSLA":["Tesla"],"GM":["General Motors"],"F":["Ford Motor"],"BA":["Boeing"],
 "LMT":["Lockheed Martin"],"RTX":["Raytheon","RTX Corporation"],"NOC":["Northrop Grumman"],"DELL":["Dell Technologies"],"HPQ":["HP Inc"],"CSCO":["Cisco"],
 "ORCL":["Oracle"],"INTC":["Intel Corporation"],"NVDA":["NVIDIA"],"AMD":["Advanced Micro Devices"],"CVS":["CVS Health"],"MCK":["McKesson"],"CAH":["Cardinal Health"],
 "KR":["Kroger"],"BBY":["Best Buy"],"DG":["Dollar General"],"VZ":["Verizon"],"T":["AT&T"],"GE":["General Electric"],"DE":["Deere"],"CAT":["Caterpillar"]}
CACHE = pathlib.Path("data/fts"); CACHE.mkdir(parents=True, exist_ok=True)
def get(u, **k):
    time.sleep(0.25); r = requests.get(u, headers=UA, timeout=90, **k); r.raise_for_status(); return r
KEY = re.compile(r"accounted for|% of (?:our |total |net |consolidated )?(?:revenue|net revenue|net sales|sales)|more than 10%|10% or more|largest customer|significant customers?|major customers?|top customers?|each exceed|contributed", re.I)
out = []
for tick, names in CUST.items():
    q = " ".join(f'"{n}"' for n in names[:1]) + ' "accounted for" "customer"'
    url = "https://efts.sec.gov/LATEST/search-index?q=" + requests.utils.quote(q) + "&forms=10-K&dateRange=custom&startdt=2025-06-01&enddt=2026-11-14"
    try: hits = get(url).json()["hits"]["hits"][:30]
    except Exception as e: print("fts fail", tick, e); continue
    for h in hits:
        s = h["_source"]; acc, doc = h["_id"].split(":"); m = re.search(r"\(([A-Z.\-]+)\)", s["display_names"][0])
        if not m or m.group(1) == tick: continue
        ft = m.group(1); path = CACHE / f"{ft}_{acc}.txt"
        if not path.exists():
            try:
                html = get(f"https://www.sec.gov/Archives/edgar/data/{int(s['ciks'][0])}/{acc.replace('-','')}/{doc}").text
            except Exception as e: print("dl fail", ft, e); continue
            tx = re.sub(r"<[^>]+>", " ", html); tx = re.sub(r"&#?\w+;", " ", tx); path.write_text(re.sub(r"\s+", " ", tx))
        t = path.read_text(); pat = "|".join(re.escape(n) for n in names); last=-9999
        for mm in re.finditer(pat, t):
            w = t[max(0,mm.start()-260): mm.end()+260]
            if mm.start()-last>3000 and re.search(r"\d+(\.\d+)?\s?(%|percent)", w) and KEY.search(w):
                out.append(dict(supplier=ft, customer=tick, filer=s["display_names"][0], filing_date=s["file_date"], period=s["period_ending"], accession=acc,
                                url=f"https://www.sec.gov/Archives/edgar/data/{int(s['ciks'][0])}/{acc.replace('-','')}/{doc}", window=w)); last = mm.start(); break
    print(tick, len(hits), "hits; cumulative candidates", len(out), flush=True)
json.dump(out, open("data/fts_candidates.json", "w"), indent=1)
