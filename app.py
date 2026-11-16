"""Market Domino: two research parts in one app. Part 1 = supply-link event study. Part 2 = customer-exposure screener (verified core set)."""
import streamlit as st

st.set_page_config(page_title="Market Domino", page_icon="🀄", layout="wide")
nav = st.navigation([
    st.Page("views/exposure.py", title="Customer exposure", icon=":material/hub:", default=True),
    st.Page("views/event_study.py", title="Event study", icon=":material/show_chart:"),
])
st.sidebar.caption("Market Domino · research project, not investment advice. Source: SEC EDGAR filings.")
nav.run()
