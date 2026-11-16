"""Market Domino: supply-chain relationships from SEC filings and a test of whether earnings news spills over."""
import json, pathlib
import networkx as nx
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from pyvis.network import Network

D = pathlib.Path(__file__).parent.parent / "app_data"


@st.cache_data
def load():
    pairs = pd.read_csv(D / "pairs.csv")
    names = json.load(open(D / "names.json"))
    ev = pd.read_csv(D / "events.csv")
    paths = pd.read_csv(D / "paths.csv.gz")
    need = set(pairs.supplier) | set(pairs.customer)
    return pairs, {k: v for k, v in names.items() if k in need}, ev, paths


pairs, names, ev, paths = load()
R = json.load(open(D / "results.json")); PR = R["primary"]
nm = lambda t: names.get(t, t)
label = lambda t: f"{t} · {nm(t)}"
TESTED = set(ev.pair)
SRC = {"NVDA>CRWV": "CRWV", "TSM>NVDA": "NVDA", "MU>NVDA": "NVDA"}  # disclosed by the buyer, not the supplier
pairs["source_filer"] = [SRC.get(p, s) for p, s in zip(pairs.pair, pairs.supplier)]
pairs["status"] = np.where(pairs.pair.isin(TESTED), "In event study",
                           np.where(pairs.first_public_disclosure.isna(), "Not tested: no continuous disclosure history found", "Not tested: no usable event data"))
G = nx.DiGraph()
for r in pairs.itertuples():
    G.add_edge(r.supplier, r.customer, pair=r.pair)

st.title("Event study: do earnings spill over along supply links?")
st.caption("Named supplier→customer relationships from SEC 10-K filings, and a test of whether one firm's earnings news "
           "predicts its customers' or suppliers' stock returns. Research project, not investment advice.")
tab_over, tab_net, tab_ev, tab_res, tab_meth = st.tabs(["Overview", "Company network", "Earnings events", "Statistical results", "Method & limits"])

# ---------------------------------------------------------------- Overview
with tab_over:
    c = st.columns(4)
    c[0].metric("Verified relationships", len(pairs))
    c[1].metric("Listed firms", G.number_of_nodes())
    c[2].metric("Observations", f"{len(ev):,}", help=f"{len(ev):,} observations from {ev.drop_duplicates(['announcer', 'date']).shape[0]:,} unique earnings announcements. One announcement can touch several links and both directions.")
    c[3].metric("Event dates", f"{ev.date.min()[:4]}–{ev.date.max()[:4]}")
    st.caption(f"{len(TESTED)} of {len(pairs)} relationships are in the event study. The other {len(pairs) - len(TESTED)} are shown on the network tab but not tested "
               "(their disclosure history could not be confirmed by the text check, or no usable earnings data exist).")
    st.subheader("What we found")
    st.markdown(
        "**No detectable delayed spillover.** After a supplier's earnings reaction, its customer's abnormal return over days +1 to +5 "
        f"moved **{PR['slope_bp']:+.1f} bp per 1-sd supplier surprise** (95% CI {PR['ci_lo_bp']:+.1f} to {PR['ci_hi_bp']:+.1f} bp, p = {PR['p']:.2f}). Anything bigger than about 5 bp is ruled out.\n\n"
        "Same-day co-movement along supply links is real but small and survives multiple-testing correction. "
        "An early Phase 1 hint of a delayed *reversal* disappeared once look-ahead bias was controlled and the sample grew."
    )
    st.info("A clean null result is still a result: the data can rule out large effects, not small ones. "
            "See **Method & limits** for what could still hide an effect (e.g., small suppliers selling to mega-cap customers).")
    st.caption("This is a statistical test of a research question, not a trading signal or a prediction of any stock's price. "
               "Same-day co-movement is measured after the fact; no trading strategy, costs or implementation were tested.")
    deg = pd.DataFrame({"ticker": list(G.nodes), "customers": [G.out_degree(n) for n in G.nodes], "suppliers": [G.in_degree(n) for n in G.nodes]})
    deg["firm"] = deg.ticker.map(nm); top = deg.assign(total=deg.customers + deg.suppliers).sort_values("total", ascending=False).head(12)
    st.subheader("Most connected firms in the dataset")
    st.dataframe(top[["ticker", "firm", "customers", "suppliers"]], hide_index=True, width='stretch')

# ---------------------------------------------------------------- Network
with tab_net:
    left, right = st.columns([1, 3])
    with left:
        opts = sorted(G.nodes, key=lambda t: nm(t).lower())
        default = opts.index("AAPL") if "AAPL" in opts else 0
        sel = st.selectbox("Search a company (type a name or ticker)", opts, index=default, format_func=label)
        depth = st.radio("Show", ["Direct links", "Two hops"], horizontal=True)
        st.caption("Arrows point supplier → customer.")
    nodes = {sel} | set(G.predecessors(sel)) | set(G.successors(sel))
    if depth == "Two hops":
        for n in list(nodes):
            nodes |= set(G.predecessors(n)) | set(G.successors(n))
    sub = G.subgraph(nodes)
    net = Network(height="520px", width="100%", directed=True, bgcolor="#ffffff", font_color="#222")
    net.set_options('{"physics":{"barnesHut":{"gravity":-6000,"springLength":150,"avoidOverlap":0.4},"stabilization":{"iterations":250,"fit":true}},"interaction":{"hover":true,"zoomView":true}}')
    for n in sub.nodes:
        net.add_node(n, label=n, title=nm(n), size=34 if n == sel else 20, color="#d1495b" if n == sel else "#4f7cac")
    for u, v, d in sub.edges(data=True):
        row = pairs[pairs.pair == d["pair"]].iloc[0]
        net.add_edge(u, v, title=f"{nm(u)} supplies {nm(v)} (10-K filed {row.filing_date})", color="#888")
    with right:
        html = net.generate_html().replace("</body>", "<script>function _f(){try{network.redraw();network.fit();}catch(e){}}"
                                           "window.addEventListener('resize',_f);[300,900,1800,3000].forEach(t=>setTimeout(_f,t));</script></body>")
        st.iframe(html, height=540)  # html is generated locally by pyvis from our own data
    st.subheader(f"Relationships for {label(sel)}")
    rel = pairs[(pairs.supplier == sel) | (pairs.customer == sel)].copy()
    if rel.empty:
        st.write("No relationships recorded.")
    rel["Direction"] = np.where(rel.supplier == sel, "supplies → " + rel.customer.map(nm), "customer of ← " + rel.supplier.map(nm))
    rel["Disclosed in 10-K of"] = rel.source_filer.map(nm)
    st.dataframe(rel[["Direction", "Disclosed in 10-K of", "filing_date", "first_public_disclosure", "status", "url"]].rename(columns={
        "filing_date": "Cited 10-K filed", "first_public_disclosure": "First public disclosure", "status": "Status", "url": "Source"}),
        hide_index=True, width='stretch', column_config={"Source": st.column_config.LinkColumn("Source", display_text="SEC filing")})
    st.markdown("**Source evidence (verbatim from the filing)**")
    for r in rel.itertuples():
        with st.expander(f"{nm(r.supplier)} → {nm(r.customer)}   ·   {nm(r.source_filer)} 10-K, accession {r.accession}" + ("" if r.pair in TESTED else "   ·   (not in event study)")):
            st.write(f"“…{r.evidence_quote.strip()}…”")
            first = r.first_public_disclosure if isinstance(r.first_public_disclosure, str) else "not confirmed"
            st.markdown(f"[Open the filing on SEC.gov]({r.url}) · filed {r.filing_date} · first publicly disclosed: {first} · {r.status}")

# ---------------------------------------------------------------- Events
with tab_ev:
    st.markdown("Pick a link and a direction. Each row is one earnings announcement; the chart shows daily abnormal returns "
                "(Fama-French 3-factor) for both firms around that event. Day 0 is the first trading day that reflects the news.")
    c1, c2 = st.columns(2)
    p_opts = sorted(TESTED, key=lambda p: nm(p.split(">")[0]).lower())
    pick = c1.selectbox("Relationship", p_opts, format_func=lambda p: f"{nm(p.split('>')[0])} → {nm(p.split('>')[1])}")
    mode = c2.radio("Whose earnings?", ["Supplier announces", "Customer announces"], horizontal=True)
    m = "s2c" if mode.startswith("Supplier") else "c2s"
    ee = ev[(ev.pair == pick) & (ev["mode"] == m)].sort_values("date", ascending=False)
    if ee.empty:
        st.warning("No events for this selection (events must fall after the pair's first public disclosure).")
    else:
        view = ee.assign(shock_pct=(ee.shock * 100).round(2), reactor_d0_pct=(ee.r_d0 * 100).round(2), reactor_d1_5_pct=(ee.r_d1_5 * 100).round(2))
        st.dataframe(view[["date", "announcer", "shock_pct", "shock_z", "reactor", "reactor_d0_pct", "reactor_d1_5_pct"]].rename(columns={
            "announcer": "Announcer", "shock_pct": "Announcer abnormal %", "shock_z": "Shock (sd)", "reactor": "Reactor",
            "reactor_d0_pct": "Reactor day 0 %", "reactor_d1_5_pct": "Reactor days 1–5 %"}).round(2), hide_index=True, width='stretch')
        d = st.selectbox("Event date", ee.date.tolist())
        pp = paths[(paths.pair == pick) & (paths["mode"] == m) & (paths.date == d)].sort_values("day")
        if not pp.empty:
            a, rname = ee.iloc[0].announcer, ee.iloc[0].reactor
            fig = go.Figure()
            fig.add_bar(x=pp.day, y=pp.announcer_ar * 100, name=f"{nm(a)} (announcer)", marker_color="#d1495b")
            fig.add_bar(x=pp.day, y=pp.reactor_ar * 100, name=f"{nm(rname)} (reactor)", marker_color="#4f7cac")
            fig.add_vline(x=-0.5, line_dash="dot")
            fig.update_layout(barmode="group", height=360, xaxis_title="Trading days relative to announcement reaction (0 = first day reflecting news)",
                              yaxis_title="Daily abnormal return (%)", legend=dict(orientation="h", y=1.12), margin=dict(t=30))
            st.plotly_chart(fig, width='stretch')
            cum = pp.reactor_ar[pp.day >= 1].cumsum() * 100
            st.caption(f"Reactor cumulative abnormal return, days 1→5: {cum.iloc[min(4, len(cum)-1)]:.2f}%. A single event is mostly noise; "
                       "the pooled test is on the Statistical results tab.")

# ---------------------------------------------------------------- Results
with tab_res:
    st.subheader("Primary pre-specified test")
    a, b, c3 = st.columns(3)
    a.metric("Slope per +1 sd supplier shock", f"{PR['slope_bp']:+.1f} bp")
    b.metric("95% bootstrap CI", f"{PR['ci_lo_bp']:+.1f} to {PR['ci_hi_bp']:+.1f} bp")
    c3.metric("p-value (date-clustered)", f"{PR['p']:.2f}")
    st.caption(f"{PR['n']:,} observations · {PR['pairs']} pairs · {PR['firms']} firms · {PR['dates']} dates · customer CAR days +1 to +5 · FF3 abnormal returns.")

    st.subheader("Average customer / supplier reaction after strong vs mild news")
    direction = st.radio("Who announces?", ["Supplier announces → customer reacts", "Customer announces → supplier reacts"], horizontal=True)
    mm = "s2c" if direction.startswith("Supplier") else "c2s"
    thr = st.slider("Strong-news threshold (sd)", 0.5, 3.0, 1.0, 0.5)
    e2 = ev[(ev["mode"] == mm) & (~ev.c_d1_5)][["pair", "mode", "date", "shock_z"]]
    pth = paths.merge(e2, on=["pair", "mode", "date"])
    pth["group"] = np.where(pth.shock_z > thr, "Strong positive news", np.where(pth.shock_z < -thr, "Strong negative news", "Mild news"))
    pth = pth[pth.day >= 0].sort_values(["pair", "date", "day"])
    pth["car"] = pth.groupby(["pair", "date"]).reactor_ar.cumsum()
    g = pth.groupby(["group", "day"]).car.agg(["mean", "count", "std"]).reset_index(); g["se"] = g["std"] / np.sqrt(g["count"])
    colors = {"Strong positive news": "#2a9d8f", "Strong negative news": "#d1495b", "Mild news": "#888888"}
    fig = go.Figure()
    for grp, gg in g.groupby("group"):
        fig.add_scatter(x=gg.day, y=gg["mean"] * 100, mode="lines+markers", name=f"{grp} (n≈{int(gg['count'].iloc[0])})", line=dict(color=colors[grp]),
                        error_y=dict(type="data", array=(1.96 * gg.se * 100).tolist(), thickness=1))
    fig.update_layout(height=380, xaxis_title="Trading days after announcement reaction", yaxis_title="Other firm: avg cumulative abnormal return (%)",
                      legend=dict(orientation="h", y=1.12), margin=dict(t=30))
    st.plotly_chart(fig, width='stretch')
    st.caption("Error bars are ±1.96 standard errors, not date-clustered, so they are optimistic. Day 0 moves are same-day co-movement. "
               "The question is whether the lines keep diverging after day 0. They do not.")

    st.subheader("Secondary family (8 tests, Holm-corrected)")
    WN = {"d0": "day 0", "d1": "day +1", "d1_5": "days 1–5", "d1_10": "days 1–10"}
    fam = pd.DataFrame([dict(Direction="Supplier → customer" if r["mode"] == "s2c" else "Customer → supplier", Window=WN[r["window"]], Events=r["n"],
                             **{"Slope (bp per sd)": round(r["slope_bp"], 1), "Holm-adj. p": round(r["p_holm"], 3)}) for r in R["family"]])
    st.dataframe(fam, hide_index=True, width='stretch', column_config={"Events": st.column_config.NumberColumn(format="localized"),
                 "Slope (bp per sd)": st.column_config.NumberColumn(format="%.1f"), "Holm-adj. p": st.column_config.NumberColumn(format="%.3f")})
    st.markdown(f"**Placebos:** replacing the customer with a random unlinked firm gives empirical p = {R['placebo']['random_reactor']:.2f}; using random non-event days gives p = {R['placebo']['random_day']:.2f}. "
                "The real slope is indistinguishable from both.")

# ---------------------------------------------------------------- Method
with tab_meth:
    st.markdown((D / "PHASE2_RESULTS.md").read_text())
    with st.expander("Raw analysis output"):
        st.code((D / "RESULTS_PHASE2.txt").read_text())
