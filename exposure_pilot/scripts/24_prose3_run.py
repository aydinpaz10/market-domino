"""Run prose v2+v3 extractors over all cached 10-Ks. Output: data/prose3_latest.jsonl  (percent rows incl. dollar-then-percent; documented rows). No network."""
import sys, json, pathlib, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import prose_extract as P2, prose_extract3 as P3
src = sys.argv[1] if len(sys.argv) > 1 else "exposure_pilot/data/candidates_all.csv"; out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "exposure_pilot/data/prose3_latest.jsonl")
RAW = pathlib.Path("exposure_pilot/data/raw"); df = pd.read_csv(src, dtype={"cik": str})
with out.open("w") as f:
    for i, r in enumerate(df.itertuples()):
        p = RAW / f"{int(r.cik)}_{r.adsh}.html.gz"
        if not p.exists(): continue
        try:
            text = P2.load_text(p); pct = P2.extract_prose(text) + P3.extract_dollar(text); doc = P3.extract_documented(text)
        except Exception as e: pct, doc = [], []
        f.write(json.dumps(dict(adsh=r.adsh, ticker=r.ticker, name=r.name, cik=r.cik, filed=r.filed, period=r.period, pct=pct, doc=doc)) + "\n")
        if i % 500 == 0: print(i, flush=True)
print("done")
