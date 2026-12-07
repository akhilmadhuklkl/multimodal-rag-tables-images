import streamlit as st


st.set_page_config(page_title="Multimodal RAG", page_icon="📄")

st.title("Multimodal RAG for Tables and Images")
st.info("The document-processing pipeline will be added in the next milestone.")

uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])

if uploaded_file:
    st.success(f"Received: {uploaded_file.name}")
    st.text_input("Ask a question about this document")
