"""EXTENDED discovery (iteration 2): new query wordings; keeps only filers not already in candidates.csv.
Candidate universe: 10-K filings whose text mentions customer-concentration disclosures (SEC full-text search).
Each query is split into date slices so no slice exceeds the search engine's result cap. Filings are ranked by how many queries they match."""
import os, re, time, json, collections, requests, pandas as pd
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}
QUERIES = ['"accounted for" "% of our net revenue" "customer"', '"accounted for" "% of our net revenues"', '"sales to" "accounted for" "% of net sales"', '"our largest customer" "accounted for"',
           '"two customers" "accounted for" "revenue"', '"three customers" "accounted for"', '"top customers" "% of our revenue"', '"represented" "% of total revenue" "customer"',
           '"major customers" "10%" "revenue"', '"loss of" "largest customer" "material adverse effect"', '"revenue from" "customer" "% of our total revenue"', '"customer" "accounted for" "% of consolidated"']
SLICES = [("2025-06-01", "2025-09-30"), ("2025-10-01", "2025-12-31"), ("2026-01-01", "2026-02-28"), ("2026-03-01", "2026-03-31"), ("2026-04-01", "2026-06-30"), ("2026-07-01", "2026-11-14")]
def page(q, s, e, frm):
    p = dict(q=q, forms="10-K", dateRange="custom", startdt=s, enddt=e); p.update({"from": frm} if frm else {})
    for _ in range(3):
        try: r = requests.get("https://efts.sec.gov/LATEST/search-index", params=p, headers=UA, timeout=60); time.sleep(0.3); r.raise_for_status(); return r.json()["hits"]
        except Exception: time.sleep(2)
    return {"hits": [], "total": {"value": 0}}
hits = collections.defaultdict(lambda: dict(q=set()))
for qi, q in enumerate(QUERIES):
    n0 = len(hits)
    for s, e in SLICES:
        frm = 0
        while frm < 10000:
            h = page(q, s, e, frm)
            if not h["hits"]: break
            for x in h["hits"]:
                src = x["_source"]; acc, doc = x["_id"].split(":"); m = re.search(r"\(([A-Z][A-Z.\-]*)\)", src["display_names"][0])
                if not m: continue
                d = hits[acc]; d.update(adsh=acc, doc=doc, ticker=m.group(1), cik=src["ciks"][0], name=re.sub(r"\s*\(.*", "", src["display_names"][0]).strip(), filed=src["file_date"], period=src["period_ending"], sic=(src.get("sics") or [""])[0]); d["q"].add(qi)
            frm += 100
            if len(h["hits"]) < 100: break
    print(f"query {qi}: +{len(hits)-n0} new filings (total {len(hits)})", flush=True)
df = pd.DataFrame([{**{k: v for k, v in d.items() if k != "q"}, "n_queries": len(d["q"])} for d in hits.values()])
df = df.sort_values(["cik", "filed"]).drop_duplicates("cik", keep="last").sort_values(["n_queries", "filed"], ascending=[False, False])
old = set(pd.read_csv("exposure_pilot/data/candidates.csv", dtype={"cik": str}).cik); df = df[~df.cik.isin(old)]
df.to_csv("exposure_pilot/data/candidates_ext.csv", index=False); print(len(df), "unique filers;", df.n_queries.value_counts().sort_index().to_dict())
