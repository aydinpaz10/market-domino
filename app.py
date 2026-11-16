"""Market Domino: research app. Verified customer exposure, separate lower-confidence leads, and the supply-link event study."""
import streamlit as st

st.set_page_config(page_title="Market Domino", page_icon="🀄", layout="wide")
nav = st.navigation([
    st.Page("views/exposure.py", title="Customer exposure (verified)", icon=":material/verified:", default=True),
    st.Page("views/candidates.py", title="Lower-confidence candidates", icon=":material/rule:"),
    st.Page("views/event_study.py", title="Event study", icon=":material/show_chart:"),
])
st.sidebar.caption("Market Domino · research project built from public SEC EDGAR filings. Not investment advice; nothing here predicts stock prices.")
nav.run()
