"""Export the verified CORE set (XBRL tiers A and B, customer resolved to a ticker) for the screener page."""
import json, re, pandas as pd
D = "exposure_pilot/data/"
u = pd.read_csv(D + "relationships_unified.csv"); u = u[~u.dup_of_xbrl & u.tier.isin(["A_resolved_confirmed", "B_resolved_unconfirmed"]) & u.customer_ticker.notna()].copy()
import glob
c = pd.concat([pd.read_csv(f, dtype={"cik": str}) for f in [D + "candidates_all.csv"] + sorted(glob.glob(D + "candidates_expand*.csv"))]).drop_duplicates("adsh").set_index("adsh")
tick = json.load(open(D + "company_tickers.json")); fix = lambda t: re.sub(r"'S\b", "'s", str(t).title()); tname = {v["ticker"]: fix(v["title"]) for v in tick.values()}
import sys; sys.path.insert(0, "exposure_pilot/scripts"); from fyfix import fy_label
_v5 = pd.read_csv(D + "relationships_v5.csv", dtype={"cik": str}); _pe = _v5.drop_duplicates(["supplier", "customer_ticker", "fy_end"]).set_index(["supplier", "customer_ticker", "fy_end"]).period_end
u["fy"] = [fy_label(_pe.get((a, b, int(f))), int(f)) for a, b, f in zip(u.supplier, u.customer_ticker, u.fy)]
u["cik"] = u.adsh.map(c.cik); u["filing_fy"] = pd.to_numeric(u.adsh.map(c.period).astype(str).str[:4], errors="coerce"); u["sic"] = pd.to_numeric(u.adsh.map(c.sic), errors="coerce")
u["filing_url"] = [f"https://www.sec.gov/Archives/edgar/data/{int(k)}/{a.replace('-', '')}/" for k, a in zip(u.cik, u.adsh)]
def industry(s):
    if pd.isna(s): return "Unknown"
    s = int(s)
    for lo, hi, n in [(100, 999, "Agriculture"), (1000, 1499, "Mining & energy"), (1500, 1799, "Construction"), (2000, 2399, "Food & consumer goods"), (2400, 2799, "Materials & paper"), (2800, 2899, "Chemicals & pharma"), (2900, 2999, "Mining & energy"),
                      (3000, 3499, "Industrial manufacturing"), (3500, 3599, "Industrial manufacturing"), (3600, 3699, "Electronics & semiconductors"), (3700, 3799, "Autos & aerospace"), (3800, 3899, "Instruments & medical devices"), (3900, 3999, "Other manufacturing"),
                      (4000, 4799, "Transportation"), (4800, 4899, "Telecom & media"), (4900, 4999, "Utilities"), (5000, 5199, "Wholesale"), (5200, 5999, "Retail"), (6000, 6799, "Finance & real estate"), (7000, 7399, "Business services"), (7370, 7379, "Software & IT"), (7400, 8999, "Services & healthcare"), (9000, 9999, "Other")]:
        if lo <= s <= hi: return n
    return "Other"
u["industry"] = [("Software & IT" if 7370 <= s <= 7379 else industry(s)) if not pd.isna(s) else "Unknown" for s in u.sic]
u["customer"] = u.customer_ticker.map(tname).fillna(u.customer_name)
# documented manual exclusions found while checking evidence text: payment/app-store intermediaries, not customers
EXCLUDE = {("DUOL", "AAPL"): "app-store payment processor", ("DUOL", "GOOGL"): "app-store payment processor"}
n0 = len(u); u = u[[(s_, c_) not in EXCLUDE for s_, c_ in zip(u.supplier, u.customer_ticker)]].copy(); print("manual exclusions removed", n0 - len(u), "rows")
u["evidence"] = u.evidence.fillna("").str.slice(0, 1000)
u["supplier_name"] = u.supplier_name.map(fix)
u["name_in_filing"] = u.customer_name.astype(str).str.replace(r"\s+", " ", regex=True)
u["resolution"] = "v1"
cols = ["supplier", "supplier_name", "sic", "industry", "customer_ticker", "customer", "fy", "percent", "tier", "evidence", "filing_url", "filing_fy", "name_in_filing", "resolution"]
u = u[cols].sort_values(["supplier", "customer_ticker", "fy"]).drop_duplicates(["supplier", "customer_ticker", "fy"], keep="last")
u.to_csv("exposure_pilot/app_data/exposure_core.csv", index=False)
print(len(u), "pair-years;", u.supplier.nunique(), "suppliers;", u.customer_ticker.nunique(), "customers;", len(u[["supplier", "customer_ticker"]].drop_duplicates()), "pairs"); print(u.industry.value_counts().head(8).to_dict())

# ---- lower-confidence candidates: kept in a separate file and page, never mixed with the verified core ----
a = pd.read_csv(D + "relationships_unified.csv"); a = a[~a.dup_of_xbrl & a.tier.isin(["A2_named_confirmed", "P_A_resolved"])].copy()
a["cik"] = a.adsh.map(c.cik); a["filing_fy"] = pd.to_numeric(a.adsh.map(c.period).astype(str).str[:4], errors="coerce")
a["filing_url"] = [f"https://www.sec.gov/Archives/edgar/data/{int(k)}/{x.replace('-', '')}/" for k, x in zip(a.cik, a.adsh)]
core_pairs = set(zip(u.supplier, u.customer_ticker))
a = a[[(s_, t_) not in core_pairs for s_, t_ in zip(a.supplier, a.customer_ticker)]].copy()
a["customer"] = a.customer_ticker.map(tname).fillna(a.customer_name); a["supplier_name"] = a.supplier_name.map(fix)
a["method"] = a.tier.map({"A2_named_confirmed": "XBRL-tagged, name not matched to a listed company", "P_A_resolved": "Read from filing text, listed company"})
a["measured_precision"] = a.tier.map({"A2_named_confirmed": "about 80% (17 of 21 reviewed)", "P_A_resolved": "about 73% (22 of 30 reviewed)"})
a["evidence"] = a.evidence.fillna("").str.slice(0, 1000)
a = a.sort_values("fy").drop_duplicates(["supplier", "entity_key", "fy"], keep="last")
a[["supplier", "supplier_name", "customer_ticker", "customer", "fy", "percent", "tier", "method", "measured_precision", "evidence", "filing_url", "filing_fy"]].to_csv("exposure_pilot/app_data/exposure_candidates.csv", index=False)
print("candidates:", len(a), "pair-years;", a.supplier.nunique(), "suppliers;", len(a[["supplier", "entity_key"]].drop_duplicates()), "pairs;", a.tier.value_counts().to_dict())

# ---- v2: NEW verified-quality pairs from resolver v2 (kept in their own file; the exporter includes them only if the validation gate passed) ----
n2 = pd.read_csv(D + "v2_new_verified_candidates.csv", dtype={"cik": str}); n2["fy"] = n2.fy_end.astype(int)
n2["cik"] = n2.adsh.map(c.cik); n2["filing_fy"] = pd.to_numeric(n2.adsh.map(c.period).astype(str).str[:4], errors="coerce")
n2["filing_url"] = [f"https://www.sec.gov/Archives/edgar/data/{int(k)}/{x.replace('-', '')}/" for k, x in zip(n2.cik, n2.adsh)]
n2["sic"] = pd.to_numeric(n2.adsh.map(c.sic), errors="coerce"); n2["industry"] = [("Software & IT" if 7370 <= x <= 7379 else industry(x)) if not pd.isna(x) else "Unknown" for x in n2.sic]
n2["customer"] = n2.customer_ticker.map(tname).fillna(n2.customer_name); n2["supplier_name"] = n2.supplier_name.map(fix); n2["evidence"] = n2.evidence.fillna("").str.slice(0, 1000)
n2["name_in_filing"] = n2.customer_name.astype(str).str.replace(r"\s+", " ", regex=True); n2["resolution"] = n2.match.fillna("")
n2["tier"] = n2.tier; n2 = n2.rename(columns={"percent": "percent"})
n2 = n2[cols].sort_values(["supplier", "customer_ticker", "fy"]).drop_duplicates(["supplier", "customer_ticker", "fy"], keep="last")
n2.to_csv("exposure_pilot/app_data/exposure_v2_new.csv", index=False); print("v2 new verified-quality:", len(n2), "pair-years;", len(n2[["supplier", "customer_ticker"]].drop_duplicates()), "pairs")

# ---- v2 text-derived percentages (prose, resolver v2): promoted after the holdout gate; kept in their own file and labeled "read from text" ----
t2 = pd.read_csv(D + "v2_text_verified.csv", dtype={"cik": str}); core_p = set(zip(u.supplier, u.customer_ticker)) | set(zip(n2.supplier, n2.customer_ticker))
t2 = t2[[(a, b) not in core_p for a, b in zip(t2.supplier, t2.customer_ticker)]].copy()
t2["filing_url"] = [f"https://www.sec.gov/Archives/edgar/data/{int(k)}/{x.replace('-', '')}/" for k, x in zip(t2.cik, t2.adsh)]
t2["filing_fy"] = pd.to_numeric(t2.adsh.map(c.period).astype(str).str[:4], errors="coerce"); t2["sic"] = pd.to_numeric(t2.adsh.map(c.sic), errors="coerce")
t2["industry"] = [("Software & IT" if 7370 <= x <= 7379 else industry(x)) if not pd.isna(x) else "Unknown" for x in t2.sic]
t2["customer"] = t2.customer_ticker.map(tname).fillna(t2.customer_name); t2["supplier_name"] = t2.supplier_name.map(fix); t2["evidence"] = t2.evidence.fillna("").str.slice(0, 1000)
t2["name_in_filing"] = t2.customer_name.astype(str); t2["tier"] = "A_resolved_confirmed"; t2["resolution"] = "text_" + t2.resolution.astype(str)
t2 = t2.rename(columns={"percent": "percent"})[cols].sort_values(["supplier", "customer_ticker", "fy"]).drop_duplicates(["supplier", "customer_ticker", "fy"], keep="last")
t2.to_csv("exposure_pilot/app_data/exposure_v2_text.csv", index=False); print("v2 text-derived verified:", len(t2), "pair-years;", len(t2[["supplier", "customer_ticker"]].drop_duplicates()), "pairs")
