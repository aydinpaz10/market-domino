"""Coverage diagnostic: scan every cached latest 10-K for mentions of probe companies near a percentage and a customer/revenue cue.
Output: data/mentions.jsonl  (supplier, probe ticker, evidence windows). No network."""
import sys, re, json, gzip, pathlib, pandas as pd
sys.path.insert(0, "exposure_pilot/scripts"); import xbrl_extract as X
probe = pd.read_csv("exposure_pilot/data/probe_companies.csv").fillna("")
AMBIG = {"Target", "Visa", "Delta", "Flex", "Meta", "Oracle", "Lilly", "Coke", "Discover", "Ford", "Apple", "Intel", "Ross", "Hilton", "Corning", "Vertex", "Abbott", "Cigna", "Hershey", "Colgate", "Disney", "Uber", "Snowflake", "Palantir", "Moderna", "Biogen", "Gilead", "Amgen", "Caesars", "Marriott", "Tyson", "Sysco", "Kroger", "Costco", "Chevron", "Honeywell", "Caterpillar", "Boeing", "Deere", "Honda", "Toyota", "Verizon", "Comcast", "Walgreens", "Medtronic", "Danaher", "Regeneron", "Zoetis", "Nike", "Starbucks", "Netflix"}
ALIASES = {}   # ticker -> list of (alias_lower, original, case_sensitive)
for r in probe.itertuples():
    names = [r.name] + [x for x in r.aliases.split("|") if x]
    ALIASES[r.ticker] = [(n.lower(), n, r.name in AMBIG) for n in names if len(n) >= 4]
PCT = re.compile(r"\d{1,3}(?:\.\d+)?\s?(?:%|percent)"); CUE = re.compile(r"customer|retailer|distributor|wholesaler|sales to|net sales|revenue|accounted for", re.I)
cand = pd.read_csv("exposure_pilot/data/candidates_all.csv", dtype={"cik": str}); out = open("exposure_pilot/data/mentions.jsonl", "w")
for i, r in enumerate(cand.itertuples()):
    p = X.RAW / f"{int(r.cik)}_{r.adsh}.html.gz"
    if not p.exists(): continue
    try: text = X.visible_text(gzip.decompress(p.read_bytes()).decode("utf-8", "replace"))
    except Exception: continue
    low = text.lower()
    for t, al in ALIASES.items():
        if t == r.ticker: continue
        wins = []; seen_pos = -999
        for a_low, a_orig, cs in al:
            pos = low.find(a_low)
            while pos != -1 and len(wins) < 3:
                end = pos + len(a_low)
                ok = (not low[pos - 1:pos].isalpha()) and (not low[end:end + 1].isalpha()) and (not cs or text[pos:end] == a_orig)
                if ok and pos - seen_pos > 300:
                    w = text[max(0, pos - 230): end + 260]
                    if PCT.search(w) and CUE.search(w): wins.append(re.sub(r"\s+", " ", w)); seen_pos = pos
                pos = low.find(a_low, end)
        if wins: out.write(json.dumps(dict(supplier=r.ticker, supplier_name=r.name, adsh=r.adsh, probe=t, n=len(wins), wins=wins)) + "\n")
    if i % 300 == 0: print(i, flush=True); out.flush()
print("done")
