import os
from typing import Any

import requests
import streamlit as st


API_URL = os.getenv("STREAMLIT_API_URL", "http://localhost:8000")


def ingest_files(uploaded_files: list[Any]) -> dict[str, Any]:
    """Upload files to the ingestion endpoint."""
    files = [
        ("files", (file.name, file.getvalue(), file.type or "application/octet-stream"))
        for file in uploaded_files
    ]
    response = requests.post(f"{API_URL}/documents/ingest", files=files, timeout=120)
    response.raise_for_status()
    return response.json()


def ask_question(question: str, top_k: int) -> dict[str, Any]:
    """Send a chat request to the API."""
    response = requests.post(
        f"{API_URL}/chat",
        json={"question": question, "top_k": top_k},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


st.set_page_config(page_title="Production RAG Assistant", layout="wide")
st.title("Production RAG Assistant")

with st.sidebar:
    st.header("Documents")
    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX, TXT, or Markdown files",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
    )
    if st.button("Ingest", disabled=not uploaded_files):
        try:
            result = ingest_files(uploaded_files or [])
            st.success(
                f"Indexed {result['indexed_chunks']} chunks from "
                f"{len(result['filenames'])} file(s)."
            )
        except requests.RequestException as exc:
            st.error(f"Ingestion failed: {exc}")

    top_k = st.slider("Retrieved chunks", min_value=1, max_value=10, value=5)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask a question about your documents")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving sources and generating answer..."):
            try:
                result = ask_question(question, top_k=top_k)
                st.markdown(result["answer"])
                if result["citations"]:
                    st.subheader("Citations")
                    for citation in result["citations"]:
                        page = citation.get("page_number")
                        page_label = f", page {page}" if page is not None else ""
                        st.markdown(
                            f"- `{citation['source_name']}{page_label}` "
                            f"(score: {citation['score']:.3f})"
                        )
                with st.expander("Retrieved context"):
                    for chunk in result["retrieved_chunks"]:
                        st.markdown(
                            f"**{chunk['source_name']}** "
                            f"(score: {chunk['score']:.3f})"
                        )
                        st.write(chunk["text"])
                st.session_state.messages.append(
                    {"role": "assistant", "content": result["answer"]}
                )
            except requests.RequestException as exc:
                error_message = f"Request failed: {exc}"
                st.error(error_message)
                st.session_state.messages.append(
                    {"role": "assistant", "content": error_message}
                )
