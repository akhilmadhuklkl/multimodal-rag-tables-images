import streamlit as st

from src.config import get_settings


st.set_page_config(page_title="Multimodal RAG", page_icon="📄")

settings = get_settings()

st.title("Multimodal RAG for Tables and Images")
st.caption(f"Environment: {settings.log_level}")
st.info("The document-processing pipeline will be added in the next milestone.")

uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])

if uploaded_file:
    st.success(f"Received: {uploaded_file.name}")
    st.text_input("Ask a question about this document")
