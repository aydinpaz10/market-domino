"""Part 2: customer-exposure screener on the verified core set (XBRL-tagged, customer resolved to a listed company)."""
import pathlib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

D = pathlib.Path(__file__).parent.parent / "exposure_pilot" / "app_data"
BLUE, GREY, AMBER = "#2f6fdb", "#8a94a6", "#d98a00"


@st.cache_data
def load():
    d = pd.read_csv(D / "exposure_core.csv"); d["evidence"] = d.evidence.fillna("")
    d["confirmed"] = d.tier.eq("A_resolved_confirmed")
    return d


d = load()
LAST_FY = int(d.fy.max())
pair = (d.sort_values("fy").groupby(["supplier", "customer_ticker"])
        .agg(supplier_name=("supplier_name", "last"), industry=("industry", "last"), customer=("customer", "last"), latest_fy=("fy", "max"),
             latest_pct=("percent", "last"), first_fy=("fy", "min"), first_pct=("percent", "first"), years=("fy", "nunique"),
             filing_fy=("filing_fy", "max"), confirmed=("confirmed", "last"), url=("filing_url", "last"), evidence=("evidence", "last")).reset_index())
pair["stale"] = (pair.latest_fy < pair.filing_fy)
pair["change_pp"] = pair.latest_pct - pair.first_pct
cust = pair.groupby("customer_ticker").agg(customer=("customer", "first"), n=("supplier", "nunique"), med=("latest_pct", "median"), big=("latest_pct", lambda s: int((s >= 25).sum()))).sort_values(["n", "med"], ascending=False)
cust_label = {t: f"{t} · {r.customer} ({r.n} supplier{'s' if r.n != 1 else ''})" for t, r in cust.iterrows()}
sup_label = {s: f"{s} · {n}" for s, n in pair.drop_duplicates("supplier").set_index("supplier").supplier_name.items()}

st.title("Customer exposure: who depends on this company?")
st.caption("Customers that suppliers disclosed in their SEC 10-Ks as a large share of revenue (the 10% disclosure rule), with the filing behind every number. "
           "Research project, not investment advice.")
st.info(f"**Research lab snapshot.** This page shows the frozen first-release dataset. The product site (`web/`) carries the current, larger dataset; see `docs/STATS.md`.\n\n**Scope.** This screener covers **{pair.supplier.nunique()} suppliers, {pair.customer_ticker.nunique()} customers and {len(pair)} relationships** "
        "from the verified core set. It is **not** a complete map. A company missing here either was not covered or did not disclose the customer, "
        "and disclosure only starts around 10% of revenue, so a missing customer is **not** zero exposure. See the *Coverage & limits* tab.")

t1, t2, t3, t4, t5 = st.tabs(["Who depends on this company?", "Supplier lookup", "Revenue at risk", "Concentration screener", "Coverage & limits"])


def pct_table(df, cols_extra=()):
    out = df[["supplier", "supplier_name", "industry", "customer", "latest_fy", "latest_pct", "years", "change_pp", "confirmed", "url", *cols_extra]].copy()
    out["confirmed"] = np.where(out.confirmed, "Text-confirmed", "XBRL only")
    return out


COLS = {"supplier": "Ticker", "supplier_name": "Company", "industry": "Industry", "customer": "Customer", "latest_fy": st.column_config.NumberColumn("FY", format="%d"),
        "latest_pct": st.column_config.NumberColumn("% of revenue", format="%.1f%%"), "years": st.column_config.NumberColumn("Years disclosed", format="%d"),
        "change_pp": st.column_config.NumberColumn("Change since first (pp)", format="%+.1f"), "confirmed": "Evidence", "url": st.column_config.LinkColumn("Filing", display_text="open")}

with t1:
    tick = st.selectbox("Customer", list(cust.index), format_func=lambda t: cust_label[t], key="cust_pick")
    sub = pair[pair.customer_ticker == tick].sort_values("latest_pct", ascending=False)
    a, b, c, e = st.columns(4)
    a.metric("Dependent suppliers", len(sub)); b.metric("Median % of their revenue", f"{sub.latest_pct.median():.1f}%")
    c.metric("At or above 25%", int((sub.latest_pct >= 25).sum())); e.metric(f"Highest ({sub.iloc[0].supplier})", f"{sub.latest_pct.max():.0f}%")
    fig = go.Figure(go.Bar(x=sub.latest_pct[::-1], y=sub.supplier[::-1], orientation="h", marker_color=[BLUE if x else GREY for x in sub.confirmed[::-1]],
                           text=[f"{x:.1f}%" for x in sub.latest_pct[::-1]], textposition="outside", customdata=sub.supplier_name[::-1],
                           hovertemplate="%{customdata}<br>%{x:.1f}% of revenue<extra></extra>"))
    fig.update_layout(height=max(220, 26 * len(sub) + 90), margin=dict(l=10, r=40, t=10, b=30), xaxis_title="% of supplier's revenue (latest disclosed year)", yaxis_title=None,
                      xaxis=dict(range=[0, max(sub.latest_pct.max() * 1.15, 12)]))
    st.plotly_chart(fig, width="stretch")
    st.caption("Blue = the customer's name and the same percentage were found together in the filing text. Grey = tagged in the filing's XBRL data only.")
    view = pct_table(sub); view["stale"] = np.where(sub.stale.values, "Not in newest filing year", "")
    sel = st.dataframe(view, hide_index=True, width="stretch", column_config={**COLS, "stale": "Note"}, on_select="rerun", selection_mode="single-row", key="t1tbl")
    if sel.selection.rows:
        r = sub.iloc[sel.selection.rows[0]]
        st.markdown(f"**{r.supplier_name}, FY{int(r.latest_fy)}:** {r.latest_pct:.1f}% of revenue from {r.customer}")
        st.write(r.evidence if r.evidence else "No text excerpt: this percentage comes from the filing's structured XBRL tags only.")
        st.markdown(f"[Open the filing index on SEC.gov]({r.url})")
    else:
        st.caption("Select a row to see the filing excerpt behind it.")
    st.download_button("Download this table (CSV)", view.drop(columns=["url"]).to_csv(index=False), file_name=f"dependents_of_{tick}.csv", mime="text/csv")

with t2:
    s = st.selectbox("Supplier", list(sup_label), format_func=lambda t: sup_label[t], key="sup_pick")
    rows = d[d.supplier == s].sort_values("fy"); p = pair[pair.supplier == s].sort_values("latest_pct", ascending=False)
    st.markdown(f"**{p.iloc[0].supplier_name}** · {p.iloc[0].industry} · {len(p)} disclosed customer{'s' if len(p) != 1 else ''}")
    fig = go.Figure()
    for t in p.customer_ticker:
        r = rows[rows.customer_ticker == t]; fig.add_scatter(x=r.fy, y=r.percent, mode="lines+markers", name=f"{t} · {r.customer.iloc[0]}", hovertemplate="FY%{x}: %{y:.1f}%<extra>" + t + "</extra>")
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=30), yaxis_title="% of revenue", xaxis=dict(dtick=1, title="Fiscal year"), legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
    st.caption("A gap in a line can mean the customer fell below the ~10% disclosure threshold that year, not that the relationship ended.")
    for r in p.itertuples():
        with st.expander(f"{r.customer} · {r.latest_pct:.1f}% in FY{r.latest_fy} · {int(r.years)} year(s) disclosed"):
            st.write(r.evidence if r.evidence else "No text excerpt: structured XBRL tag only.")
            st.markdown(f"[Filing on SEC.gov]({r.url})")

with t3:
    st.markdown("**First-order revenue at risk.** Pick one or more customers and a hypothetical cut in what they buy. The table shows each supplier's "
                "*direct* revenue hit as a share of its total revenue: disclosed % × cut.")
    picks = st.multiselect("Customers affected", list(cust.index), default=[cust.index[0]], format_func=lambda t: cust_label[t], key="risk_pick")
    cut = st.slider("Reduction in that customer's purchases", 0, 100, 30, step=5, format="%d%%")
    if picks:
        sub = pair[pair.customer_ticker.isin(picks)]
        agg = sub.groupby("supplier").agg(supplier_name=("supplier_name", "first"), industry=("industry", "first"), exposure=("latest_pct", "sum"), customers=("customer_ticker", lambda s: ", ".join(s)),
                                          oldest=("latest_fy", "min"), n=("customer_ticker", "nunique")).reset_index()
        agg["at_risk"] = agg.exposure * cut / 100; agg = agg.sort_values("at_risk", ascending=False)
        a, b, c = st.columns(3); a.metric("Suppliers exposed", len(agg)); b.metric(f"Largest hit ({agg.iloc[0].supplier})", f"{agg.at_risk.max():.1f}%"); c.metric("Losing 5%+ of revenue", int((agg.at_risk >= 5).sum()))
        top = agg.head(25)
        fig = go.Figure(go.Bar(x=top.at_risk[::-1], y=top.supplier[::-1], orientation="h", marker_color=AMBER, text=[f"{x:.1f}%" for x in top.at_risk[::-1]], textposition="outside"))
        fig.update_layout(height=max(220, 26 * len(top) + 90), margin=dict(l=10, r=40, t=10, b=30), xaxis_title=f"% of supplier revenue at risk if purchases fall {cut}%", yaxis_title=None,
                          xaxis=dict(range=[0, max(top.at_risk.max() * 1.15, 1)]))
        st.plotly_chart(fig, width="stretch")
        st.dataframe(agg.rename(columns={"supplier": "Ticker", "supplier_name": "Company", "industry": "Industry", "exposure": "Disclosed exposure (% of revenue)", "customers": "Via customers",
                                         "at_risk": "Revenue at risk (%)", "oldest": "Oldest FY used", "n": "Customers matched"}), hide_index=True, width="stretch",
                     column_config={"Disclosed exposure (% of revenue)": st.column_config.NumberColumn(format="%.1f"), "Revenue at risk (%)": st.column_config.NumberColumn(format="%.1f")})
        st.caption("Limits: uses each supplier's latest disclosed year; ignores margins, substitution, pricing and contract terms; customers below the disclosure threshold are invisible, so true exposure can be higher. "
                   "Several customers' percentages are added, so overlapping affiliates (for example a retailer and its subsidiaries) could be double counted.")
    else:
        st.write("Choose at least one customer.")

with t4:
    c1, c2, c3 = st.columns(3)
    min_pct = c1.slider("Top customer at least (% of revenue)", 0, 90, 25, step=5)
    min_years = c2.slider("Years of disclosure at least", 1, 7, 1)
    only_conf = c3.checkbox("Text-confirmed evidence only", value=False)
    inds = st.multiselect("Industry", sorted(pair.industry.unique()), key="ind")
    cust_f = st.multiselect("Must include customer", list(cust.index), format_func=lambda t: cust_label[t], key="cf")
    f = pair[(pair.years >= min_years)]
    if only_conf: f = f[f.confirmed]
    if inds: f = f[f.industry.isin(inds)]
    if cust_f: f = f[f.customer_ticker.isin(cust_f)]
    g = f.sort_values("latest_pct", ascending=False).groupby("supplier").agg(Company=("supplier_name", "first"), Industry=("industry", "first"), top_customer=("customer", "first"), top_pct=("latest_pct", "first"),
                                                                           n_customers=("customer_ticker", "nunique"), total_named=("latest_pct", "sum"), years=("years", "max"), latest_fy=("latest_fy", "max")).reset_index()
    g = g[g.top_pct >= min_pct].sort_values("top_pct", ascending=False)
    st.markdown(f"**{len(g)} suppliers match.**")
    st.dataframe(g.rename(columns={"supplier": "Ticker", "top_customer": "Top customer", "top_pct": "Top customer % of revenue", "n_customers": "Disclosed customers", "total_named": "Sum of disclosed %", "years": "Max years", "latest_fy": "Latest FY"}),
                 hide_index=True, width="stretch", column_config={"Top customer % of revenue": st.column_config.NumberColumn(format="%.1f"), "Sum of disclosed %": st.column_config.NumberColumn(format="%.1f"),
                                                                    "Latest FY": st.column_config.NumberColumn(format="%d")})
    st.download_button("Download results (CSV)", g.to_csv(index=False), file_name="concentration_screen.csv", mime="text/csv")
    st.caption("Sum of disclosed % only counts customers that were disclosed and matched to a listed company, so it is a lower bound on concentration.")

with t5:
    n_conf = int(pair.confirmed.sum())
    a, b, c, e = st.columns(4); a.metric("Suppliers", pair.supplier.nunique()); b.metric("Customers", pair.customer_ticker.nunique()); c.metric("Relationships", len(pair)); e.metric("Relationship-years", len(d))
    st.markdown(f"""
**What is in this set.** Relationships tagged in suppliers' inline XBRL as *customer concentration as % of revenue* for a named customer that matches a listed company, restricted to total-company, annual, revenue-based figures. {n_conf} of {len(pair)} relationships also have the customer name and the same number found together in the filing text.

**Accuracy (reviewed against the filings).** On a fresh holdout of 13 items from this tier, a reviewer found 13 of 13 correct and an independent blind reviewer found 15 of 15 (95% confidence lower bound about 77%). That sample is small. The earlier pilot measured about 90% on a broader tier. Both reviewers were AI models, so treat these as strong but unaudited; a human check is still pending.

**What it does not cover.**
- Only customers above about 10% of revenue are required disclosures, and many companies anonymize them ("Customer A"). Those are not here.
- Against an independent set of 99 supplier-customer pairs, the *broader* pipeline recovered about 65%. This core set is narrower and recovers fewer.
- Customers that are private or foreign are excluded because they did not match a listed ticker.
- Fiscal year is the year of the period end date. Retailers with January year ends will show the later year.
- A customer missing from a year usually fell below the threshold, not to zero. Where the newest filing has no row for a pair ({int(pair.stale.sum())} pairs), the customer either fell below the threshold or its newest figure could not be read (for example a malformed period tag, as with Cal-Maine's fiscal 2026 Walmart figure); the table flags these as \"Not in newest filing year\".
- Two rows were removed by hand after checking: Duolingo's Apple and Alphabet figures, which are app-store payment processing, not customers.

**What it is good for.** Exploring disclosed dependence on large named customers (retailers, wholesalers, automakers, defense primes, hyperscalers) with every number tied to a filing quote. **What it is not:** a complete supply-chain map, a trading signal, or investment advice. The separate *Event study* section tests whether customer or supplier earnings news moves linked stocks.

Full methods, error classes and review samples are in `exposure_pilot/docs/PILOT_REPORT.md` and `ITERATION2_REPORT.md`.
""")
