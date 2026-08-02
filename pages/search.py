"""
Search page -- intent-based search with background compositing.
"""

import streamlit as st

from services.search.service import SearchService

st.title("Search")

if "search_service" not in st.session_state:
    st.session_state.search_service = SearchService()

query = st.text_input("What's the shopper looking for?", placeholder="beach wear")

if query and st.button("Search"):
    with st.spinner("Searching..."):
        try:
            result = st.session_state.search_service.search_with_backgrounds(query)
        except Exception as e:
            st.error(f"Search failed: {e}")
            result = None

    if result:
        st.caption(f"Matched: {result['intent']['mapping']}")

        if not result["results"]:
            st.write("No matching SKUs.")

        for item in result["results"]:
            st.subheader(f"{item['sku_id']} -- score {item['match_score']}")
            if "composited_image_bytes" in item:
                st.image(item["composited_image_bytes"])
            else:
                st.image(item["image_path"])
            st.json(item["attributes"])
