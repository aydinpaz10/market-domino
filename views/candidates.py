"""Lower-confidence relationships. Kept on a separate page and file from the verified core; not used by any calculator."""
import pathlib
import numpy as np
import pandas as pd
import streamlit as st

D = pathlib.Path(__file__).parent.parent / "exposure_pilot" / "app_data"


@st.cache_data
def load():
    d = pd.read_csv(D / "exposure_candidates.csv"); d["evidence"] = d.evidence.fillna(""); return d


d = load()
st.title("Lower-confidence candidates")
st.caption("Research lab snapshot: the frozen first-release leads. The product site has the current leads page; see docs/STATS.md.")
st.warning("**These relationships are not verified.** In our review samples, about **70–80%** of items in these two groups were correct, versus 100% on the verified set "
           "(small sample). Expect roughly one in four to be wrong, for example the wrong year, an aggregate, or a company's own joint venture. "
           "They are shown so you can follow leads to the filing, **not** as data to rely on. Nothing on this page feeds the calculators or statistics elsewhere in the app.")
st.caption("Included: relationships tagged in XBRL whose customer could not be matched to a listed company, and relationships read from filing text for listed companies. "
           "Not shown at all: text-derived names with no ticker (about 45% correct in review) and ambiguous multi-year sentences.")

c1, c2, c3 = st.columns(3)
meth = c1.multiselect("Method", sorted(d.method.unique()), default=sorted(d.method.unique()))
min_pct = c2.slider("At least (% of revenue)", 5, 90, 10, step=5)
q = c3.text_input("Search supplier or customer", placeholder="e.g. Walmart, SYM")
f = d[d.method.isin(meth) & (d.percent >= min_pct)]
if q.strip():
    k = q.strip().lower(); f = f[f.supplier.str.lower().str.contains(k) | f.supplier_name.str.lower().str.contains(k) | f.customer.str.lower().str.contains(k) | f.customer_ticker.fillna("").str.lower().str.contains(k)]
f = f.sort_values(["fy", "percent"], ascending=False).reset_index(drop=True)
st.markdown(f"**{len(f)} candidate rows** across {f.supplier.nunique()} suppliers.")
view = f[["supplier", "supplier_name", "customer", "fy", "percent", "method", "measured_precision", "filing_url"]]
sel = st.dataframe(view, hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row", key="cand_tbl",
                   column_config={"supplier": "Ticker", "supplier_name": "Company", "customer": "Customer (as extracted)", "fy": st.column_config.NumberColumn("FY", format="%d"), "percent": st.column_config.NumberColumn("% of revenue", format="%.1f%%"),
                                  "method": "How found", "measured_precision": "Measured accuracy of this group", "filing_url": st.column_config.LinkColumn("Filing", display_text="open")})
if sel.selection.rows:
    r = f.iloc[sel.selection.rows[0]]
    st.markdown(f"**{r.supplier_name}, FY{int(r.fy)}:** {r.customer}, {r.percent:.1f}% of revenue (unverified)")
    st.write(r.evidence or "No text excerpt available.")
    st.markdown(f"[Open the filing index on SEC.gov]({r.filing_url}). Check the figure and year yourself before using it.")
else:
    st.caption("Select a row to read the filing excerpt, then check it against the filing.")
st.download_button("Download candidates (CSV)", view.drop(columns=["filing_url"]).to_csv(index=False), file_name="lower_confidence_candidates.csv", mime="text/csv")
