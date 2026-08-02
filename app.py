"""
Intent FX -- Streamlit entry point.
Catalogue ingest and intent-based search live in the sidebar pages
(Streamlit auto-discovers pages/upload.py and pages/search.py).
"""

import streamlit as st

st.set_page_config(page_title="Intent FX", layout="wide")

st.title("Intent FX")
st.write(
    "Upload a product catalogue to ingest it (background removal, "
    "compression, classification), then search it by shopping intent "
    "(e.g. \"beach wear\") to see matching SKUs composited onto an "
    "intent-matched background."
)
st.write("Use the sidebar to navigate to **Upload** or **Search**.")
