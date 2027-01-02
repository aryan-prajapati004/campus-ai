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


def confidence_label(not_found, has_valid_citation, missing):
    if not_found:
        return "Low", "No supporting passage contained the answer."
    if has_valid_citation and not missing:
        return "High", "Cites a retrieved page and all numbers/codes appear in the source text."
    if has_valid_citation or not missing:
        return "Medium", "Either lacks a valid [Page N] citation or contains an unverified number/code."
    return "Low", "No valid [Page N] citation and contains unverified numbers/codes."


def format_answer_html(answer):
    escaped = html.escape(answer, quote=False).replace("$", "\\$")
    return re.sub(
        r"\[Page\s+(\d+)\]",
        r'<span style="color:#1d4ed8;background:#dbeafe;padding:1px 6px;border-radius:4px;font-weight:600;">\g<0></span>',
        escaped,
        flags=re.IGNORECASE,
    )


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
            st.session_state.result = (question.strip(), result, hybrid)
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
    asked, result, _ = st.session_state.result
    answer, passages = result["answer"], result["passages"]
    not_found = is_refusal(answer)
    retrieved = list(dict.fromkeys(p["page"] for p in passages))
    cited = [int(n) for n in re.findall(r"\[Page\s+(\d+)\]", answer, re.IGNORECASE)]
    has_valid_citation = any(n in retrieved for n in cited)
    missing = [] if not_found else unmatched(answer, asked, passages)
    conf, conf_help = confidence_label(not_found, has_valid_citation, missing)
    conf_note = "Rule-based check (citation + numbers/codes in source), not a model probability. "

    if not_found:
        st.subheader("Answer")
        st.caption(asked)
        st.info("**Not found in this document.** Please check another source.")
        m1, m2 = st.columns(2)
        m1.metric("Response time", f"{result['response_time']:.2f} s")
        m2.metric("Confidence", conf, help=conf_note + conf_help)
        st.caption("No proof page shown because the closest text did not contain the answer.")
        with st.expander("Text checked (no match found)"):
            for p in passages:
                st.markdown(f"**Page {p['page']}** — Score: `{p['score']:.4f}`")
                st.text(p["text"])
    else:
        left, right = st.columns([1, 1], gap="large")

        with left:
            st.subheader("Answer")
            st.caption(asked)
            st.markdown(format_answer_html(answer), unsafe_allow_html=True)
            if missing:
                st.warning(f"Check these: {', '.join(missing)} not found in the sources.")
            m1, m2 = st.columns(2)
            m1.metric("Response time", f"{result['response_time']:.2f} s")
            m2.metric("Confidence", conf, help=conf_note + conf_help)
            with st.expander("Text the model was given"):
                for p in passages:
                    st.markdown(f"**Page {p['page']}** — Score: `{p['score']:.4f}`")
                    st.text(p["text"])

        with right:
            st.subheader("Proof")
            cited_set = set(cited)
            pages = [n for n in dict.fromkeys(cited) if n in retrieved]
            pages += [n for n in retrieved if n not in pages]
            chosen = st.radio(
                "PDF page",
                pages,
                horizontal=True,
                format_func=lambda n: f"Page {n} (cited)" if n in cited_set else f"Page {n}",
                key=f"page-{asked}-{answer[:20]}",
            )
            terms = tuple(sorted(words(asked + " " + answer)))
            st.image(page_image(chosen, terms), width="stretch")
            if st.button("View page larger", width="stretch"):
                show_large_page(chosen, terms)
            st.caption("Highlights mark the lines closest to the question and answer. Read them to confirm.")
