# Campus Proof — Project Note

## Tools Used
- **Gemini:** Research on models, PDF structure, and public university data.
- **Claude:** Problem framing, ideation, and writing `app.py`.
- **Antigravity (Gemini Helium):** Code help on `ingest.py`, `rag.py`, `eval/run_eval.py`, `app.py` polish, `README.md`, `eval/summary.md`, `university/universities.csv`, and debugging Ollama IPv6/DNS stalls.
- **Local runtime stack (offline inference):** Python with `uv`, Ollama (`nomic-embed-text`, `qwen-local` / Qwen3 1.7B Q4_K_M, `phi-local` / Phi-4-mini Q4_K_M on CPU), `pypdf`, `pymupdf`, NumPy, `rank-bm25`, and Streamlit. No cloud APIs, LangChain, or FAISS.

## Time Spent
- ~6 hours on the core pipeline, evaluation, docs, and university list (before the UI integration pass).

## Findings
- Built local Q&A over the 157-page AICTE AI&DS curriculum (244 chunks in `data/index.json`) with CLI and Streamlit UI (`app.py`).
- Evaluation on 25 questions (Ubuntu, Intel i5-1335U, 16 GB RAM, CPU only):
  - `qwen-local` vector (`top_k=4`): `15.5/25 (62.0%)` accuracy, `7/25 (28.0%)` made-up, `10/20 (50.0%)` page hit, `14.36s` avg (`8.72s` in earlier run), `2169.5 MiB` combined peak.
  - `qwen-local` hybrid (`top_k=4`): `14.5/25 (58.0%)` accuracy, `8/25 (32.0%)` made-up, `12/20 (60.0%)` page hit, `13.52s` avg, `2171.1 MiB` combined peak.
  - `phi-local` vector (`top_k=4`): `15.5/25 (62.0%)` accuracy, `2/25 (8.0%)` made-up, `10/20 (50.0%)` page hit, `20.32s` avg, `3406.5 MiB` combined peak.
  - `phi-local` hybrid (`top_k=4`): `14.5/25 (58.0%)` accuracy, `1/25 (4.0%)` made-up, `12/20 (60.0%)` page hit, `17.92s` avg, `3409.8 MiB` combined peak.
  - All `score` and `made_up` values in the CSVs are AI-graded and still need human spot-checking.
- Hybrid search raised expected-page recall (`10/20` to `12/20`) on both models, but did not raise accuracy. Main errors came from flattened PDF tables (`Q24`), missing definition chunks (`Q4`), and small-model limits (`Q6`, `Q23`, `Q25`).
- Scored 25 non-partner private Indian universities in `university/universities.csv` using `Need 40 + Ability to buy 30 + Readiness 30`, with `NA = 0` for undisclosed or unverified fields.

## Week-One Plan
1. **Days 1–2:** Switch table pages to header-preserving Markdown extraction (`Q24`), keep table headings with chunks (`Q4`/`Q5`/`Q11`), and cache `BM25Okapi` at startup.
2. **Day 3:** Manually check all 25 rows in the eval CSVs, remove `" /no_think"` for non-Qwen models, and test tighter role/entity matching (`Q23`).
3. **Days 4–5:** Verify exact page or PDF URLs for remaining `NA` cells across the top 10–15 universities, confirm competitor overlap per campus, and prepare an outreach brief.
