"""Quality rules v5 (iteration 2). Adds rules for the error classes found in the holdout review (garbage/end-market/descriptive labels,
footnote-suffixed anonymous labels, sign errors, sub-threshold percentages) and a stricter policy for names that did not resolve to a ticker.
Usage: 05b_quality_v5.py IN.csv OUT.csv"""
import re, sys, pandas as pd
IN, OUT = sys.argv[1], sys.argv[2]
ROLE = re.compile(r"\b(Dealers?|Purchasers?|Developers?|Merchants?|Clients?|Customers?|Distributors?|Partners?|Vendors?|Suppliers?|Aggregators?|Holding Compan(?:y|ies)|Third Party|Service Providers?|Retailers?|Licensees?|Operators?|Payors?|Payers?|Largest|Over ?10|Zero|Insurance Company|Strategic|Manufacturers?|Wholesalers?|Lenders?|Contractors?|Primary|Prime|Directories|Members?|Tenants?|Agreements?|Contracts?|Lessees?|Borrowers?|Students?|Patients?|Beneficiar\w+|Benefits?|End[- ]?Markets?|Channel|Resellers?|Integrators?|Carriers?|Producers?|Buyers?|Importers?|Brokers?)\b", re.I)
CATEGORY = re.compile(r"\b(Market|Markets|Generics?|Biologics|Pharma|Railroad|Consolidated|Total|Residential|Segment|Americas|EMEA|Asia|Europe|Domestic|International|Government Agencies|Manufacturing|Education|Sector|Commercial|Retail|Wholesale|Heavy|Light|Services|Products?|Industrial|Healthcare|Defense|Military|Veteran|Public|Private|Other|Industry|Industries|North America|Pacific|Oil And Gas|Automotive|Aerospace|Medical)\b|^U\.?S\.?\b", re.I)
AGG = re.compile(r"\sAnd\s", re.I); AGG_OK = re.compile(r"^(Johnson And Johnson|Procter And Gamble|At And T|Bristol|Merrill|Marsh And|Ernst And|Abbott)", re.I)
CORP = re.compile(r"\b(Inc|Incorporated|Corp|Corporation|Company|Co|LLC|Ltd|Limited|LP|PLC|Holdings|Group|SA|AG|NV|GmbH|Energy|Technologies|Pharmaceuticals|Therapeutics|Motors|Airlines|Stores|Foods|Health|Bank)\b", re.I)
def flags(r):
    n = str(r.customer_name); f = []; res = isinstance(r.customer_ticker, str)
    if not res:
        if ROLE.search(n): f.append("role_word")
        if CATEGORY.search(n): f.append("category_or_geography")
        if AGG.search(n) and not AGG_OK.search(n): f.append("aggregate")
        if re.search(r"[A-Za-z]\d$|\b[A-Z]$|\d$|[a-z]\d?$", n.strip()) and len(n.split()) <= 3 and re.search(r"(customer|contractor|distributor|lender|client)[a-z0-9]?$", n.strip(), re.I): f.append("footnote_label")
        if len(n.split()) >= 5: f.append("descriptive_phrase")
        if not CORP.search(n) and len(n.split()) >= 3: f.append("not_entity_like")
    if re.search(r"Payable|Purchases|CostOf", str(r.benchmark)): f.append("supplier_side")
    if r.percent < 5: f.append("sub_threshold")
    if r.percent > 100 or r.percent <= 0: f.append("bad_percent")
    return ";".join(f)
d = pd.read_csv(IN, dtype={"cik": str})
d["customer_name"] = d.customer_name.astype(str).str.replace(r"\.?Member$", "", regex=True).str.strip()
d["flags"] = d.apply(flags, axis=1)
d["entity_key"] = d.customer_ticker.where(d.customer_ticker.notna(), "name:" + d.customer_name.str.lower().str.replace(r"[^a-z0-9]", "", regex=True))
ok = (d.entity_type == "named") & (d["flags"] == "") & d.revenue_basis & ~d.segment_level & d.days.between(340, 380)
conf = d.verify == "confirmed"; res = d.customer_ticker.notna()
d["tier"] = "excluded"
d.loc[ok & conf & res, "tier"] = "A_resolved_confirmed"
d.loc[ok & conf & ~res, "tier"] = "A2_named_confirmed"
d.loc[ok & ~conf & res, "tier"] = "B_resolved_unconfirmed"
d.loc[ok & ~conf & ~res, "tier"] = "C_unverified"
d.to_csv(OUT, index=False); print(d[d.entity_type == "named"].tier.value_counts().to_dict())
