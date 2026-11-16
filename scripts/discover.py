import re, pathlib, json, collections
CUST = {"AAPL":r"Apple Inc|\bApple\b","MSFT":r"Microsoft","AMZN":r"Amazon","GOOGL":r"Alphabet|Google","META":r"Meta Platforms|Facebook","TSM":r"Taiwan Semiconductor|TSMC",
 "NVDA":r"NVIDIA","AMD":r"Advanced Micro Devices|\bAMD\b","INTC":r"\bIntel\b","MU":r"Micron","DELL":r"Dell Technologies|\bDell\b","CSCO":r"Cisco","TSLA":r"Tesla",
 "ORCL":r"Oracle","HPE":r"Hewlett Packard Enterprise","SMCI":r"Super Micro","QCOM":r"Qualcomm","AVGO":r"Broadcom","HPQ":r"HP Inc","WDC":r"Western Digital","STX":r"Seagate"}
meta = {m["ticker"]: m for m in json.load(open("data/filings_meta.json"))}
KEY = re.compile(r"accounted for|% of (?:our |total |net )?(?:revenue|net revenue|net sales|sales)|more than 10%|10% or more|largest customer|significant customers?|major customers?|top customers?|ten largest|end customer", re.I)
hits = collections.OrderedDict()
for tk in meta:
    t = pathlib.Path(f"data/raw/{tk}_10K.txt").read_text()
    for c, pat in CUST.items():
        if c == tk: continue
        last=-9999; n=0
        for m in re.finditer(pat, t):
            w = t[max(0,m.start()-260): m.end()+260]
            if m.start()-last>3000 and re.search(r"\d+(\.\d+)?\s?(%|percent)", w) and KEY.search(w):
                hits.setdefault((tk,c), []).append(w); last=m.start()
print(len(hits), "candidate (supplier,customer) windows")
json.dump({f"{a}>{b}": v[:2] for (a,b), v in hits.items()}, open("data/candidates.json","w"), indent=1)
for (a,b), v in hits.items(): print(f"{a}>{b}: {len(v)} window(s)")
