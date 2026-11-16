"""Run the XBRL extractor over candidate filings (resumable, 4 threads, global rate limit)."""
import sys, json, pathlib, threading, concurrent.futures as cf, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
src, out, minq = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1
df = pd.read_csv(src, dtype={"cik": str}); df = df[df.n_queries >= minq] if "n_queries" in df else df
done = set(json.loads(l)["adsh"] for l in out.read_text().splitlines()) if out.exists() else set(); todo = df[~df.adsh.isin(done)]
print(f"{len(df)} filings, {len(done)} done, {len(todo)} to do", flush=True); lock = threading.Lock(); n = [0]
def work(r):
    try: res = X.extract(r.adsh, r.cik, r.doc)
    except Exception as e: res = None; err = str(e)[:80]
    rec = dict(ticker=r.ticker, name=r.name, sic=getattr(r, "sic", ""), filed=r.filed, period=r.period, adsh=r.adsh, cik=r.cik, ok=res is not None, rows=(res or {}).get("rows", []), n_contexts=(res or {}).get("n_contexts", 0))
    with lock:
        with out.open("a") as f: f.write(json.dumps(rec) + "\n")
        n[0] += 1
        if n[0] % 50 == 0: print(n[0], "done", flush=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(work, todo.itertuples()))
print("finished", flush=True)
