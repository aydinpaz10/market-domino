"""Phase 2 pair list: curated from reviewed candidates. Evidence = verbatim window from the cited 10-K."""
import json, re, pandas as pd, pathlib
fts = json.load(open("data/fts_candidates.json")); disc = json.load(open("data/candidates.json")); meta = {m["ticker"]: m for m in json.load(open("data/filings_meta.json"))}
NAMES = {"WMT":"Walmart|Wal-Mart","TGT":"Target Corporation","COST":"Costco","HD":"Home Depot","LOW":"Lowe's","AMZN":"Amazon","AAPL":"Apple","MSFT":"Microsoft","GOOGL":"Alphabet|Google","TSLA":"Tesla","GM":"General Motors","F":"Ford Motor","BA":"Boeing","LMT":"Lockheed Martin","RTX":"Raytheon|RTX Corporation","NOC":"Northrop Grumman","CSCO":"Cisco","ORCL":"Oracle","NVDA":"NVIDIA","CVS":"CVS Health","MCK":"McKesson","CAH":"Cardinal Health","KR":"Kroger","BBY":"Best Buy","DG":"Dollar General","VZ":"Verizon","DE":"Deere|John Deere","TSM":"Taiwan Semiconductor|TSMC","QCOM":"Qualcomm","INTC":"Intel","MU":"Micron","MSFT2":"Microsoft"}
INC = """SYM>WMT MSN>WMT MSN>AMZN PLUG>WMT MZTI>WMT LCUT>WMT LCUT>AMZN LCUT>COST PBH>WMT PBH>AMZN HBB>WMT COKE>WMT COKE>KR MAT>WMT MAT>TGT MAT>AMZN JAKK>TGT JAKK>WMT PEP>WMT CALM>WMT BGS>WMT
HELE>TGT JBSS>TGT EPC>WMT MWYN>COST CELH>COST FRPT>WMT FRPT>COST GFF>HD HLMN>HD HLMN>LOW FBIN>HD FBIN>LOW MAS>HD UFPI>HD UFPI>LOW JELD>HD MBC>HD AWI>HD AWI>LOW SMG>HD SMG>LOW WHR>LOW SWK>HD SWK>LOW
TTWO>MSFT TTWO>AAPL TTWO>GOOGL LVO>TSLA PAMT>GM PAMT>F STRT>GM STRT>F LEA>GM LEA>F ULH>GM PHIN>GM DAN>F ISSC>LMT DCO>BA DCO>RTX FEIM>LMT FEIM>BA FEIM>NOC CVU>RTX CVU>LMT MRCY>RTX MRCY>LMT AIRI>RTX AIRI>LMT SODI>RTX
FN>CSCO FN>NVDA FN>AMZN AAOI>MSFT AAOI>ORCL CRWV>MSFT CAH>CVS MCK>CVS BHC>MCK BHC>CAH GILD>MCK GILD>CAH AVNS>MCK VITL>KR TBCH>BBY SONO>BBY WERN>DG RBBN>VZ MEC>DE TWI>DE
SITM>AAPL QRVO>AAPL SWKS>AAPL CRUS>AAPL AMKR>AAPL AMKR>QCOM QCOM>AAPL ENTG>TSM KLAC>TSM FORM>INTC RMBS>MU""".split()
rows=[]
for k in INC:
    s,c = k.split(">")
    cand = [x for x in fts if x["supplier"]==s and x["customer"]==c]
    if cand:
        x = max(cand, key=lambda z: z["period"]); w = x["window"]
        rows.append(dict(supplier=s, customer=c, filing_date=x["filing_date"], period=x["period"], accession=x["accession"], url=x["url"], evidence_quote=w)); continue
    cand = [x for x in fts if x["supplier"]==s and re.search(NAMES[c], x["window"])]
    if cand:
        x = max(cand, key=lambda z: z["period"]); rows.append(dict(supplier=s, customer=c, filing_date=x["filing_date"], period=x["period"], accession=x["accession"], url=x["url"], evidence_quote=x["window"])); continue
    d = disc.get(k)
    if d and s in meta:
        m = meta[s]; rows.append(dict(supplier=s, customer=c, filing_date=m["filing_date"], period=m["report_date"], accession=m["accession"], url=m["url"], evidence_quote=d[0])); continue
    print("MISSING evidence", k)
# earlier Phase 1 pairs not rediscovered by regex
old = pd.read_csv("data/pairs_verified.csv")
for _, r in old.iterrows():
    if r.supplier in ("LRCX","TSM","MU","NVDA") and r.customer != "OPENAI":
        rows.append(dict(supplier=r.supplier, customer=r.customer, filing_date=r.filing_date, period=r.report_date, accession=r.accession, url=r.url, evidence_quote=r.evidence_quote))
# Buyer-disclosed pairs: the filer is the BUYER, so direction is the reverse of the filer. (Fixed a Phase 2 coding error: CRWV>NVDA duplicated NVDA>CRWV
# backwards, and SCSC>CSCO had Cisco as the customer although ScanSource lists Cisco as its supplier.)
x = [c for c in fts if c["supplier"] == "SCSC" and c["customer"] == "CSCO"]
if x:
    x = max(x, key=lambda z: z["period"]); rows.append(dict(supplier="CSCO", customer="SCSC", filing_date=x["filing_date"], period=x["period"], accession=x["accession"], url=x["url"], evidence_quote=x["window"]))
BUYER_FILER = {"NVDA>CRWV": "CRWV", "TSM>NVDA": "NVDA", "MU>NVDA": "NVDA", "CSCO>SCSC": "SCSC"}
df = pd.DataFrame(rows).drop_duplicates(["supplier","customer"])
df["source_filer"] = [BUYER_FILER.get(f"{a}>{b}", a) for a, b in zip(df.supplier, df.customer)]
df.to_csv("data/pairs_phase2.csv", index=False)
print(len(df), "pairs;", len(set(df.supplier)|set(df.customer)), "distinct firms")
