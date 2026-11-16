"""Run the prose extractor over every cached 10-K listed in a candidates CSV (no network). Usage: 09_prose_run.py IN.csv OUT.jsonl"""
import sys, json, pathlib, concurrent.futures as cf, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import prose_extract as P
src, out = sys.argv[1], pathlib.Path(sys.argv[2]); RAW = pathlib.Path("exposure_pilot/data/raw")
df = pd.read_csv(src, dtype={"cik": str})
def work(r):
    r = type('R', (), r)
    p = RAW / f"{int(r.cik)}_{r.adsh}.html.gz"
    if not p.exists(): return dict(adsh=r.adsh, ticker=r.ticker, name=r.name, filed=r.filed, period=r.period, cached=False, rows=[])
    try: rows = P.extract_prose(P.load_text(p))
    except Exception as e: rows = []
    return dict(adsh=r.adsh, ticker=r.ticker, name=r.name, filed=r.filed, period=r.period, cached=True, rows=rows)
with out.open("w") as f:
    for i, res in enumerate(map(work, df.to_dict('records'))):
        f.write(json.dumps(res) + "\n")
        if i % 200 == 0: print(i, flush=True)
print("done")
