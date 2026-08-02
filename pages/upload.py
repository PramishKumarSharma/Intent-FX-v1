"""
Upload page -- runs IngestPipeline on each uploaded image.
"""

from PIL import Image
import streamlit as st

from services.ingest.service import IngestPipeline

st.title("Upload")

if "ingest_pipeline" not in st.session_state:
    st.session_state.ingest_pipeline = IngestPipeline()

uploaded_files = st.file_uploader(
    "Upload product images",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
)

if uploaded_files and st.button("Ingest"):
    for uploaded_file in uploaded_files:
        sku_id = uploaded_file.name.rsplit(".", 1)[0]
        image = Image.open(uploaded_file)

        with st.spinner(f"Processing {sku_id}..."):
            try:
                result = st.session_state.ingest_pipeline.process(image, sku_id=sku_id)
            except Exception as e:
                st.error(f"{sku_id}: {e}")
                continue

        col1, col2 = st.columns(2)
        with col1:
            st.image(uploaded_file, caption="Original")
        with col2:
            st.image(result["bytes"], caption=f"Processed ({result['compression']['provider']})")

        st.json(result["classification"]["attributes"])
        st.caption(
            f"bg-removal: {result['background_removal']['status']} "
            f"({result['background_removal']['provider']}) -- "
            f"classification: {result['classification']['status']} "
            f"({result['classification']['provider']})"
        )
        st.info(
            "Attributes above are already saved. Editing and re-saving "
            "corrected attributes isn't wired up yet -- re-ingest if a "
            "correction is needed."
        )
