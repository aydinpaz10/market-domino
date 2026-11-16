"""Draw a stratified review sample (latest fiscal year per supplier-customer) and attach evidence windows from the filing text."""
import gzip, re, sys, pathlib, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
d = pd.read_csv("exposure_pilot/data/relationships_latest.csv", dtype={"cik": str}); n = d[(d.entity_type == "named") & d.days.between(340, 380)].copy()
n["key"] = n.supplier + "|" + n.customer_name; n = n.sort_values("period_end").drop_duplicates("key", keep="last")
clean = n[n.revenue_basis & ~n.segment_level]; rec = n[~n.revenue_basis & ~n.segment_level]; seg = n[n.segment_level]
rs = 42
s = pd.concat([clean[clean.verify == "confirmed"].sample(40, random_state=rs).assign(stratum="clean_confirmed"), clean[clean.verify == "structured_only"].sample(30, random_state=rs).assign(stratum="clean_structured_only"),
               clean[clean.customer_ticker.isna() & (clean.verify == "confirmed")].sample(10, random_state=rs).assign(stratum="clean_unresolved_name"),
               rec.sample(10, random_state=rs).assign(stratum="non_revenue_basis"), seg.sample(10, random_state=rs).assign(stratum="segment_level")]).drop_duplicates("key").reset_index(drop=True)
print({k: len(v) for k, v in {"clean": clean, "non_revenue": rec, "segment": seg}.items()}, "sampled:", len(s))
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
packets = []
for i, r in s.iterrows():
    p = X.RAW / f"{int(r.cik)}_{r.adsh}.html.gz"; text = X.visible_text(gzip.decompress(p.read_bytes()).decode("utf-8", "replace"))
    w = windows(text, r.customer_name, r.percent)
    packets.append(dict(id=i + 1, stratum=r.stratum, supplier=r.supplier, supplier_name=r.supplier_name, sic=r.sic, customer_label=r.customer_name, customer_ticker=r.customer_ticker, percent=r.percent, benchmark=r.benchmark,
                        segment=r.extra_dims, fy_end=r.period_end, verify=r.verify, url=f"https://www.sec.gov/Archives/edgar/data/{int(r.cik)}/{r.adsh.replace('-', '')}/", evidence_1=(w[0] if w else ""), evidence_2=(w[1] if len(w) > 1 else "")))
pd.DataFrame(packets).to_csv("exposure_pilot/data/review_packets.csv", index=False); print("wrote", len(packets), "packets; with no evidence text:", sum(1 for x in packets if not x["evidence_1"]))
