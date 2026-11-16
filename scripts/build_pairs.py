"""Verified supplier->customer pairs. Every quote is asserted to appear verbatim in the cited 10-K text."""
import json, pathlib, pandas as pd
meta = {m["ticker"]: m for m in json.load(open("data/filings_meta.json"))}
Q = {
 "CRWV_MSFT": ("CRWV","We recognized an aggregate of approximately 67% of our revenue from our top customer, Microsoft, for the year ended December 31, 2025"),
 "CRWV_OPENAI": ("CRWV","we entered into a master services agreement with OpenAI OpCo, LLC"),
 "NVDA_CRWV": ("CRWV","all of the GPUs used in our infrastructure today are NVIDIA GPUs"),
 "CRUS_AAPL": ("CRUS","we had one end customer, Apple Inc., who purchased through multiple contract manufacturers and represented approximately 91 percent"),
 "SWKS_AAPL": ("SWKS","Apple, through sales to multiple distributors and contract manufacturers for multiple applications including smartphones, tablets, desktop and notebook computers, watches, and other devices, in the aggregate accounted for 61 %"),
 "KLAC_TSM": ("KLAC","The following customer accounted for more than 10% of our total revenues, primarily in our Semiconductor Process Control segment, for the indicated periods: Year Ended June 30, 2026 2025 2024 Taiwan Semiconductor Manufacturing Company Limited"),
 "LRCX_MU": ("LRCX","Our most significant customers during the fiscal years ending June 28, 2026, June 29, 2025, and June 30, 2024 included Micron Technology, Inc., Samsung Electronics Company, Ltd., SK hynix Inc., and Taiwan Semiconductor Manufacturing Company."),
 "LRCX_TSM": ("LRCX","Our most significant customers during the fiscal years ending June 28, 2026, June 29, 2025, and June 30, 2024 included Micron Technology, Inc., Samsung Electronics Company, Ltd., SK hynix Inc., and Taiwan Semiconductor Manufacturing Company."),
 "TSM_NVDA": ("NVDA","We utilize foundries, such as Taiwan Semiconductor Manufacturing Company Limited, or TSMC, and Samsung Electronics Co., Ltd., or Samsung, to produce our semiconductor wafers."),
 "MU_NVDA": ("NVDA","We purchase memory from SK Hynix Inc., Micron Technology, Inc., and Samsung."),
}
rows=[]
for k,(src,q) in Q.items():
    txt = pathlib.Path(f"data/raw/{src}_10K.txt").read_text(); assert q in txt, k
    sup, cus = k.split("_"); m = meta[src]
    rows.append(dict(supplier=sup, customer=cus, direction=f"{sup} supplies {cus}", source_company=m["company"], form="10-K",
                     filing_date=m["filing_date"], report_date=m["report_date"], accession=m["accession"], url=m["url"], evidence_quote=q))
df = pd.DataFrame(rows); df.to_csv("data/pairs_verified.csv", index=False); print(df[["direction","filing_date","accession"]]); print("all quotes verified verbatim")
