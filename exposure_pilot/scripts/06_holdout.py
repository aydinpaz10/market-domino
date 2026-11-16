"""Fresh holdout review sample drawn from the v4 tiers, excluding items already reviewed."""
import gzip, re, sys, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
exec(open("exposure_pilot/scripts/04_sample.py").read().split("packets = []")[0].split("def windows")[1].join(["def windows", ""]) if False else "")
def windows(text, words, pct):
    out = []; pr = str(int(round(pct))) if abs(pct - round(pct)) < 0.05 else f"{pct:.1f}"
    for ph in X.name_phrases(words):
        rx = re.compile(r"\s?".join(re.escape(t) for t in ph.split()), re.I)
        for m in rx.finditer(text):
            w = text[max(0, m.start() - 220): m.end() + 330]
            if re.search(rf"(?<![\d.]){re.escape(pr)}(?:\.0+)?\s?(?:%|percent)", w): return [w]
            if len(out) < 2 and re.search(r"customer|revenue|sales|%|percent", w, re.I): out.append(w)
        if out: break
    return out
d = pd.read_csv("exposure_pilot/data/relationships_v4.csv", dtype={"cik": str}); d["k"] = d.supplier + "|" + d.customer_name
seen = set(pd.read_csv("exposure_pilot/data/review_labels_primary.csv").pipe(lambda x: x.supplier + "|" + x.customer_label.str.replace(r"\.?Member$", "", regex=True)))
lat = d[d.tier.str[0].isin(list("ABC"))].sort_values("period_end").drop_duplicates("k", keep="last"); lat = lat[~lat.k.isin(seen)]
print("pool (latest-year, unseen):", lat.tier.value_counts().to_dict())
s = pd.concat([lat[lat.tier.str.startswith("A")].sample(30, random_state=7), lat[lat.tier.str.startswith("B")].sample(15, random_state=7), lat[lat.tier.str.startswith("C")].sample(15, random_state=7)]).reset_index(drop=True)
rows = []
for i, r in s.iterrows():
    text = X.visible_text(gzip.decompress((X.RAW / f"{int(r.cik)}_{r.adsh}.html.gz").read_bytes()).decode("utf-8", "replace")); w = windows(text, r.customer_name, r.percent)
    rows.append(dict(id=101 + i, stratum="holdout_" + r.tier, supplier=r.supplier, supplier_name=r.supplier_name, sic=r.sic, customer_label=r.customer_name, customer_ticker=r.customer_ticker, percent=r.percent, benchmark=r.benchmark,
                     segment=r.extra_dims, fy_end=r.period_end, verify=r.verify, url=f"https://www.sec.gov/Archives/edgar/data/{int(r.cik)}/{r.adsh.replace('-', '')}/", evidence_1=(w[0] if w else ""), evidence_2=(w[1] if len(w) > 1 else "")))
pd.DataFrame(rows).to_csv("exposure_pilot/data/holdout_packets.csv", index=False); print("holdout packets:", len(rows), "| no evidence text:", sum(1 for x in rows if not x["evidence_1"]))
