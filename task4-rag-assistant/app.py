import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# The project uses relative paths, so run from this file's folder.
os.chdir(Path(__file__).resolve().parent)
load_dotenv()

from llm_handler import generate_answer
from retriever import retrieve
from vector_store import build_index


@st.cache_resource(show_spinner="Building the knowledge base...")
def load_store():
    store, _ = build_index()
    return store


st.title("Maintenance RAG Assistant")
st.caption("Answers come only from five sample maintenance documents.")
question = st.text_input("Ask a question", placeholder="Why is my conveyor belt vibrating?")

if st.button("Ask") and question.strip():
    try:
        chunks = retrieve(load_store(), question)
        answer = generate_answer(question, chunks)
    except Exception as exc:
        st.error(f"Request failed: {type(exc).__name__}. Please try again.")
        print(exc)
    else:
        st.subheader("Answer")
        st.markdown(answer)
        st.subheader("Retrieved chunks")
        for c in chunks:
            status = "used" if c["used"] else "below threshold"
            with st.expander(f"{c['chunk_id']} | similarity {c['similarity']} | {status}"):
                st.text(c["text"])
