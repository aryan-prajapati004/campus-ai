import html
import re

import pymupdf
import streamlit as st

import rag

PDF_PATH = "data/curriculum.pdf"
MODELS = {
    "Faster": "qwen-local",
    "More careful": "phi-local",
}
EXAMPLES = {
    "Total credits": "What is the total number of credits for the programme?",
    "About PC204": "What is the L-T-P and credit value of PC204?",
    "Not in the document": "What is the tuition fee per semester?",
}
STOPWORDS = set("the a an of in on for to is are and or what which how many does do with by from this that page course courses".split())
NUMBER = re.compile(r"\b[A-Z]{2,4}\d{3}\b|\b\d+(?:\.\d+)?\b")


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS}


def is_refusal(answer):
    clean = answer.strip().strip('"\'').rstrip(".")
    target = rag.NOT_FOUND.strip().strip('"\'').rstrip(".")
    return clean.lower() == target.lower()


def unmatched(answer, question, passages):
    clean = re.sub(r"\[Page \d+\]", "", answer)
    seen = set(NUMBER.findall(question + " " + " ".join(p["text"] for p in passages)))
    return sorted(set(NUMBER.findall(clean)) - seen)


@st.cache_data(show_spinner=False)
def page_image(number, terms, dpi=110):
    with pymupdf.open(PDF_PATH) as doc:
        page = doc[number - 1]
        lines = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                text = " ".join(span["text"] for span in line["spans"])
                overlap = len(words(text) & set(terms))
                if overlap >= 2:
                    lines.append((overlap, line["bbox"]))
        for _, box in sorted(lines, reverse=True)[:4]:
            page.add_highlight_annot(pymupdf.Rect(box))
        return page.get_pixmap(dpi=dpi).tobytes("png")


@st.dialog("PDF Page", width="large")
def show_large_page(number, terms):
    st.caption(f"Page {number}")
    st.image(page_image(number, terms, dpi=200), width="stretch")


st.set_page_config(page_title="Campus Proof", page_icon="🎓", layout="wide")
st.title("🎓 Campus Proof")
st.markdown("Ask the AICTE AI & Data Science curriculum. **See the page behind every answer.**")
st.caption("🔒 Runs on this computer. Your question is not sent to any cloud service.")

with st.sidebar:
    st.header("Settings")
    speed_choice = st.radio(
        "Answer style",
        list(MODELS.keys()),
        index=0,
        help="Faster replies sooner. More careful is slower and uses more memory.",
    )
    hybrid = st.toggle("Keyword + meaning search", value=False)
    st.caption("Off matches the better evaluation run.")

for column, (label, example) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
    if column.button(label, help=example, width="stretch"):
        st.session_state.question = example
        st.session_state.run = True

with st.form("qa"):
    question = st.text_input("Your question", key="question")
    submitted = st.form_submit_button("Ask", type="primary")

if submitted or st.session_state.pop("run", False):
    if not question.strip():
        st.session_state.pop("result", None)
        st.warning("Please enter a question.")
    else:
        selected_model = MODELS[speed_choice]
        try:
            with st.spinner("Reading the curriculum..."):
                result = rag.ask(question.strip(), model=selected_model, hybrid=hybrid)
            st.session_state.result = (question.strip(), result)
        except (FileNotFoundError, ValueError, RuntimeError) as exc:
            st.session_state.pop("result", None)
            if selected_model in str(exc) and "not found" in str(exc).lower():
                st.error(
                    f"The '{speed_choice}' mode is not installed in Ollama yet. "
                    "See README.md for setup commands."
                )
            else:
                st.error(str(exc))

if "result" in st.session_state:
    asked, result = st.session_state.result
    answer, passages = result["answer"], result["passages"]
    not_found = is_refusal(answer)

    if not_found:
        st.subheader("Answer")
        st.caption(asked)
        st.info("**Not found in this document.** Please check another source.")
        st.caption(f"No proof page shown because this fact was not found. Answered in {result['response_time']:.1f} seconds")
        with st.expander("Text checked (no match found)"):
            for p in passages:
                st.markdown(f"**Page {p['page']}**")
                st.text(p["text"])
    else:
        left, right = st.columns([1, 1], gap="large")

        with left:
            st.subheader("Answer")
            st.caption(asked)
            st.markdown(html.escape(answer, quote=False).replace("$", "\\$"))
            missing = unmatched(answer, asked, passages)
            if missing:
                st.warning(f"Check these: {', '.join(missing)} not found in the sources.")
            st.caption(f"Answered in {result['response_time']:.1f} seconds")
            with st.expander("Text the model was given"):
                for p in passages:
                    st.markdown(f"**Page {p['page']}**")
                    st.text(p["text"])

        with right:
            st.subheader("Proof")
            retrieved = list(dict.fromkeys(p["page"] for p in passages))
            cited = [int(n) for n in re.findall(r"\[Page (\d+)\]", answer)]
            pages = [n for n in dict.fromkeys(cited) if n in retrieved]
            pages += [n for n in retrieved if n not in pages]
            chosen = st.radio("PDF page", pages, horizontal=True, key=f"page-{asked}-{answer[:20]}")
            terms = tuple(sorted(words(asked + " " + answer)))
            st.image(page_image(chosen, terms), width="stretch")
            if st.button("View page larger", width="stretch"):
                show_large_page(chosen, terms)
            st.caption("Highlights mark the lines closest to the question and answer. Read them to confirm.")
