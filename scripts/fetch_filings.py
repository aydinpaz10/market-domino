"""Download latest 10-K (and filing metadata) for a list of tickers from SEC EDGAR."""
import json, re, sys, time, pathlib, requests
import os
UA = {"User-Agent": "MarketDominoResearch " + os.environ["SEC_CONTACT_EMAIL"]}  # SEC requires a contact; keep it out of the repo
RAW = pathlib.Path("data/raw"); RAW.mkdir(parents=True, exist_ok=True)
def get(url):
    time.sleep(0.2)
    r = requests.get(url, headers=UA, timeout=60); r.raise_for_status(); return r
tick = get("https://www.sec.gov/files/company_tickers.json").json()
cik_by_t = {v["ticker"]: str(v["cik_str"]).zfill(10) for v in tick.values()}
meta = []
for t in sys.argv[1:]:
    cik = cik_by_t.get(t)
    if not cik: print("no cik", t); continue
    sub = get(f"https://data.sec.gov/submissions/CIK{cik}.json").json()
    f = sub["filings"]["recent"]
    for i, form in enumerate(f["form"]):
        if form == "10-K":
            acc = f["accessionNumber"][i]; doc = f["primaryDocument"][i]
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-','')}/{doc}"
            html = get(url).text
            text = re.sub(r"<[^>]+>", " ", html); text = re.sub(r"&#?\w+;", " ", text); text = re.sub(r"\s+", " ", text)
            (RAW / f"{t}_10K.txt").write_text(text)
            meta.append(dict(ticker=t, company=sub["name"], cik=cik, form=form, filing_date=f["filingDate"][i],
                             report_date=f["reportDate"][i], accession=acc, url=url))
            print(t, f["filingDate"][i], url); break
json.dump(meta, open("data/filings_meta.json", "w"), indent=1)
