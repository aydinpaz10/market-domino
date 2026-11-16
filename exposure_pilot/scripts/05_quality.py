"""Precision rules derived from the error classes found in the first review (v4), plus entity keys and confidence tiers."""
import re, sys, pandas as pd
IN = sys.argv[1] if len(sys.argv) > 1 else "exposure_pilot/data/relationships_latest.csv"; OUT = sys.argv[2] if len(sys.argv) > 2 else "exposure_pilot/data/relationships_v4.csv"
ROLE = re.compile(r"\b(Dealers?|Purchasers?|Developers?|Merchants?|Clients?|Customers?|Distributors?|Partners?|Vendors?|Suppliers?|Aggregators?|Holding Compan(?:y|ies)|Third Party|Service Providers?|Retailers?|Licensees?|Operators?|Payors?|Payers?|Largest|Over ?10|Zero|Insurance Company|Strategic|Manufacturers?|Wholesalers?)\b", re.I)
CATEGORY = re.compile(r"\b(Market|Markets|Generics?|Biologics|Pharma|Railroad|Consolidated|Total|Residential|Segment|Americas|EMEA|Asia|Europe|Domestic|International|Government Agencies)\b|^U\.?S\.?\b", re.I)
AGG = re.compile(r"\sAnd\s", re.I); AGG_OK = re.compile(r"^(Johnson And Johnson|Procter And Gamble|At And T|Bristol|Merrill|Marsh And|Ernst And|Abbott)", re.I)
def label_flags(r):
    n = str(r.customer_name); flags = []
    if re.search(r"\d", re.sub(r"\b(Phillips ?66|Sixty|3M|7 ?Eleven|Dow|A1)\b", "", n)) and not r.customer_ticker == r.customer_ticker: pass
    if ROLE.search(n) and not isinstance(r.customer_ticker, str): flags.append("role_word")
    if CATEGORY.search(n) and not isinstance(r.customer_ticker, str): flags.append("category_or_geography")
    if AGG.search(n) and not isinstance(r.customer_ticker, str) and not AGG_OK.search(n): flags.append("aggregate")
    if re.search(r"\b[A-Z]$|\d$", n.strip()) and len(n.split()) <= 3 and not isinstance(r.customer_ticker, str): flags.append("trailing_letter_or_digit")
    if re.search(r"Payable|Purchases|CostOf", str(r.benchmark)): flags.append("supplier_side")
    return ";".join(flags)
d = pd.read_csv(IN, dtype={"cik": str})
d["customer_name"] = d.customer_name.astype(str).str.replace(r"\.?Member$", "", regex=True).str.strip()
d["flags"] = d.apply(label_flags, axis=1)
d["entity_key"] = d.customer_ticker.where(d.customer_ticker.notna(), "name:" + d.customer_name.str.lower().str.replace(r"[^a-z0-9]", "", regex=True))
ok = (d.entity_type == "named") & (d["flags"] == "") & d.revenue_basis & ~d.segment_level & d.days.between(340, 380)
d["tier"] = "excluded"; d.loc[ok & (d.verify == "confirmed"), "tier"] = "A_confirmed"
d.loc[ok & (d.verify != "confirmed") & d.customer_ticker.notna(), "tier"] = "B_resolved_unconfirmed"; d.loc[ok & (d.verify != "confirmed") & d.customer_ticker.isna(), "tier"] = "C_unverified"
d.to_csv(OUT, index=False)
print(d[d.entity_type == "named"].tier.value_counts().to_dict())
if len(sys.argv) > 1: sys.exit(0)
# effect on the already-reviewed sample (in-sample: rules were written after seeing these errors)
lab = pd.read_csv("exposure_pilot/data/review_labels_primary.csv"); keyed = d.assign(k=d.supplier + "|" + d.customer_name.str.replace(r"\.?Member$", "", regex=True))
lab["k"] = lab.supplier + "|" + lab.customer_label.str.replace(r"\.?Member$", "", regex=True)
t = keyed.sort_values("period_end").drop_duplicates("k", keep="last").set_index("k").tier; lab["tier_v4"] = lab.k.map(t)
cl = lab[lab.stratum.str.startswith("clean")]; print("\nIN-SAMPLE (not a valid accuracy estimate): clean 80 items by v4 tier x verdict"); print(pd.crosstab(cl.tier_v4, cl.verdict, margins=True))
