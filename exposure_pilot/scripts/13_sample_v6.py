"""Fresh stratified review sample (iteration 2, final holdout) drawn from the unified table after all rule changes; excludes pairs reviewed in iteration 1.
Writes a full packet (with tier) and a blind packet (no tier/source columns) for the second reviewer."""
import gzip, re, sys, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
D = "exposure_pilot/data/"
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
u = pd.read_csv(D + "relationships_unified.csv", dtype={"adsh": str}); u = u[~u.dup_of_xbrl].copy()
prev = set()
for f, a, b in [("review_labels_primary.csv", "supplier", "customer_label"), ("holdout_labels_primary.csv", "supplier", "customer_label"), ("v5_labels_primary.csv", None, None)]:
    if a is None:
        x = pd.read_csv(D + "v5_packets.csv"); prev |= set(x.supplier + "|" + x.customer_label.astype(str).str.lower().str.replace(r"[^a-z0-9]", "", regex=True)); continue
    x = pd.read_csv(D + f); prev |= set(x[a] + "|" + x[b].astype(str).str.replace(r"\.?Member$", "", regex=True).str.lower().str.replace(r"[^a-z0-9]", "", regex=True))
u["k"] = u.supplier + "|" + u.customer_name.astype(str).str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
u = u[~u.k.isin(prev)]; u = u.sort_values("fy").drop_duplicates(["supplier", "entity_key"], keep="last")
cik = pd.concat([pd.read_csv(D + "candidates_all.csv", dtype={"cik": str})]).drop_duplicates("adsh").set_index("adsh").cik
N = {"A_resolved_confirmed": 10, "A2_named_confirmed": 12, "B_resolved_unconfirmed": 6, "P_A_resolved": 20, "P_B_resolved_ambiguous": 2, "P_U_named_unresolved": 10}
print("pool:", u.tier.value_counts().to_dict())
s = pd.concat([u[u.tier == t].sample(min(n, (u.tier == t).sum()), random_state=23) for t, n in N.items()]).sample(frac=1, random_state=3).reset_index(drop=True)
rows = []
for i, r in s.iterrows():
    c = cik.get(r.adsh, ""); ev1 = ev2 = ""
    if r.source == "xbrl" and c:
        text = X.visible_text(gzip.decompress((X.RAW / f"{int(c)}_{r.adsh}.html.gz").read_bytes()).decode("utf-8", "replace")); w = windows(text, r.customer_name, r.percent); ev1 = w[0] if w else ""; ev2 = w[1] if len(w) > 1 else ""
    else: ev1 = r.evidence
    rows.append(dict(id=301 + i, tier=r.tier, source=r.source, supplier=r.supplier, supplier_name=r.supplier_name, customer_label=r.customer_name, customer_ticker=r.customer_ticker, percent=r.percent, fy=r.fy,
                     url=f"https://www.sec.gov/Archives/edgar/data/{int(c) if c else 0}/{str(r.adsh).replace('-', '')}/", evidence_1=ev1, evidence_2=ev2))
full = pd.DataFrame(rows); full.to_csv(D + "v6_packets.csv", index=False)
full.drop(columns=["tier", "source", "url"]).to_csv(D + "v6_packets_blind.csv", index=False)
print("packets", len(full), "| no evidence:", int((full.evidence_1 == "").sum())); print(full.tier.value_counts().to_dict())
