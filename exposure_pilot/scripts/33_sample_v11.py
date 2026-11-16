"""Independent holdouts for the v2 rules. H1 = new verified candidates (resolver v2), H3 = new percentage leads, D1 = documented (no %) relationships.
Writes full packets and blind packets (no tier/method/source columns)."""
import gzip, re, sys, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
D = "exposure_pilot/data/"
def windows(text, words, pct):
    out = []; pr = str(int(round(pct))) if abs(pct - round(pct)) < 0.05 else f"{pct:.1f}"
    for ph in X.name_phrases(words):
        rx = re.compile(r"\s?".join(re.escape(t) for t in ph.split()), re.I)
        for m in rx.finditer(text):
            w = text[max(0, m.start() - 240): m.end() + 340]
            if re.search(rf"(?<![\d.]){re.escape(pr)}(?:\.0+)?\s?(?:%|percent)", w): return re.sub(r"\s+", " ", w)
            if not out and re.search(r"customer|revenue|sales|%|percent", w, re.I): out.append(re.sub(r"\s+", " ", w))
        if out: break
    return out[0] if out else ""
url = lambda cik, adsh: f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{str(adsh).replace('-', '')}/"
prev = pd.concat([pd.read_csv(D + f) for f in ("v8_packets.csv", "v9_packets.csv", "v10_packets.csv")]); seen = set(zip(prev.supplier, prev.customer_ticker))
newsup = set(pd.read_csv(D + "candidates_expand2.csv").ticker)
rows = []
h1 = pd.read_csv(D + "v2_new_verified_candidates.csv", dtype={"cik": str}).sort_values("fy_end").drop_duplicates(["supplier", "customer_ticker"], keep="last").sample(40, random_state=5, replace=False) if False else None
new = pd.read_csv(D + "v2_new_verified_candidates.csv", dtype={"cik": str}).sort_values("fy_end").drop_duplicates(["supplier", "customer_ticker"], keep="last")
new = new[[(a, b) not in seen and a in newsup for a, b in zip(new.supplier, new.customer_ticker)]]
h1 = new.sample(min(60, len(new)), random_state=35)
for r in h1.itertuples():
    p = X.RAW / f"{int(r.cik)}_{r.adsh}.html.gz"; ev = windows(X.visible_text(gzip.decompress(p.read_bytes()).decode("utf-8", "replace")), r.customer_name, r.percent) if p.exists() else ""
    rows.append(dict(set="H1", supplier=r.supplier, supplier_name=r.supplier_name, customer_label=r.customer_name, customer_ticker=r.customer_ticker, percent=r.percent, fy=int(r.fy_end), evidence=ev, url=url(r.cik, r.adsh), method=f"xbrl;{r.resolution}"))
le = pd.read_csv(D + "leads_v2.csv", dtype={"cik": str}); le = le[[(a, b) not in seen and a in newsup for a, b in zip(le.supplier, le.customer_ticker)]]; h3 = le.sample(min(60, len(le)), random_state=36)
for r in h3.itertuples(): rows.append(dict(set="H3", supplier=r.supplier, supplier_name=r.supplier_name, customer_label=r.customer_name, customer_ticker=r.customer_ticker, percent=r.percent, fy=int(r.fy), evidence=r.evidence, url=url(r.cik, r.adsh), method=f"prose;{r.mode};{r.resolution}"))
dc = pd.read_csv(D + "documented_candidates.csv", dtype={"cik": str}); dc = dc[[(a, b) not in seen and a in newsup for a, b in zip(dc.supplier, dc.customer_ticker)]]; d1 = dc.sample(min(60, len(dc)), random_state=37)
for r in d1.itertuples(): rows.append(dict(set="D1", supplier=r.supplier, supplier_name=r.supplier_name, customer_label=r.customer_name, customer_ticker=r.customer_ticker, percent=None, fy=int(r.fy), evidence=r.evidence, url=url(r.cik, r.adsh), method=f"doc;{r.cue};{r.resolution}"))
df = pd.DataFrame(rows).sample(frac=1, random_state=1).reset_index(drop=True); df.insert(0, "id", range(1201, 1201 + len(df)))
df.to_csv(D + "v11_packets.csv", index=False)
blind = df.drop(columns=["method", "url"]).copy(); blind["set"] = blind.set.map({"H1": "P", "H3": "P", "D1": "N"})   # P = percentage claim, N = no percentage claimed
blind.rename(columns={"set": "claim_type"}).to_csv(D + "v11_packets_blind.csv", index=False)
print(df.set.value_counts().to_dict(), "| empty evidence:", int((df.evidence == "").sum()))
