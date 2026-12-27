import streamlit as st

import rag

st.set_page_config(page_title="Campus AI", page_icon="📚", layout="centered")
st.title("Campus AI")
st.caption("Offline Q&A over the AICTE AI & DS curriculum PDF with page citations.")

mode = st.sidebar.radio("Retrieval mode", ["Hybrid (BM25 + Vector)", "Vector only"])
model = st.sidebar.text_input("Ollama model", value=rag.DEFAULT_MODEL)

with st.form("qa_form"):
    question = st.text_input(
        "Ask a question",
        placeholder="e.g., What is the total number of credits for the programme?",
    )
    submitted = st.form_submit_button("Ask")

if submitted:
    clean_question = question.strip()
    if not clean_question:
        st.warning("Please enter a question.")
    else:
        hybrid = mode.startswith("Hybrid")
        try:
            with st.spinner("Searching curriculum and generating answer..."):
                result = rag.ask(clean_question, model=model.strip() or rag.DEFAULT_MODEL, hybrid=hybrid)
        except (FileNotFoundError, ValueError, RuntimeError) as exc:
            st.error(str(exc))
        else:
            st.subheader("Answer")
            st.write(result["answer"])
            st.caption(f"Response time: {result['response_time']:.2f}s · Mode: {mode}")

            st.subheader("Retrieved passages")
            for p in result["passages"]:
                with st.expander(f"Page {p['page']} (score: {p['score']:.4f})"):
                    st.write(p["text"])
