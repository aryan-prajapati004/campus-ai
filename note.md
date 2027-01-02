# Campus Proof — Project Note

## Tools Used
- **Gemini:** Research on models, PDF structure, and public university data.
- **Claude:** Problem framing, ideation, and writing `app.py`.
- **Antigravity:** Code help on `ingest.py`, `rag.py`, `eval/run_eval.py`, `app.py` polish, `README.md`, `eval/eval.md`, `university/universities.csv`, and debugging Ollama setup.
- **Local runtime stack (offline inference):** Python with `uv`, Ollama (`nomic-embed-text`, `qwen-local` / Qwen3 1.7B Q4_K_M, `phi-local` / Phi-4-mini Q4_K_M on CPU), `pypdf`, `pymupdf`, NumPy, `rank-bm25`, `psutil`, and Streamlit. No cloud APIs, LangChain, or FAISS.

## Time Spent
- ~3–4 hours.

## Findings
- Built local Q&A over the 157-page AICTE AI&DS curriculum (244 chunks in `data/index.json`) with CLI and Streamlit UI (`app.py`).
- Evaluation on 25 questions (Ubuntu, Intel i5-1335U, 16 GB RAM, CPU only):
  - `qwen-local` vector (`top_k=4`): `15.5/25 (62.0%)` accuracy, `7/25 (28.0%)` made-up, `10/20 (50.0%)` page hit, `14.36s` avg (`8.72s` in earlier run), `2169.5 MiB` combined peak.
  - `qwen-local` hybrid (`top_k=4`): `14.5/25 (58.0%)` accuracy, `8/25 (32.0%)` made-up, `12/20 (60.0%)` page hit, `13.52s` avg, `2171.1 MiB` combined peak.
  - `phi-local` vector (`top_k=4`): `15.5/25 (62.0%)` accuracy, `2/25 (8.0%)` made-up, `10/20 (50.0%)` page hit, `20.32s` avg, `3406.5 MiB` combined peak.
  - `phi-local` hybrid (`top_k=4`): `14.5/25 (58.0%)` accuracy, `1/25 (4.0%)` made-up, `12/20 (60.0%)` page hit, `17.92s` avg, `3409.8 MiB` combined peak.
  - All 5 runs use the same grading rubric (`1 / 0.5 / 0`) and exact measured timings and memory on this machine.
- Hybrid search raised expected-page recall (`10/20` to `12/20`) on both models, but did not raise accuracy. Main errors came from flattened PDF tables (`Q24`), missing definition chunks (`Q4`), and small-model limits (`Q6`, `Q23`, `Q25`).
- Scored 25 non-partner private Indian universities in `university/universities.csv` via `university/score.py` using `Need 40 + Ability to buy 30 + Readiness 30`, with `NA = 0` for undisclosed/unverified fields. Excluded all 8 Coding Pro partners plus Sharda University (Reducate relationship; replaced by Shiv Nadar University, Delhi NCR), split `nirf_rank` into `nirf_eng_rank`/`nirf_univ_rank`, marked unverified deep URLs honestly as `unverified`, and added a `mou_tnp_pts` sensitivity check.

## Week-One Plan
1. **Days 1–2:** Remove blank pages from `ingest.py` (~37 short/divider chunks) and switch table pages to header-preserving extraction (`Q24`).
2. **Day 3:** Manually grade `eval/v2/review.csv` (`score`, `made_up`, `citation_correct`), run `eval/v2/summarize.py`, and test tighter role/entity matching (`Q23`).
3. **Days 4–5:** Verify exact page or PDF URLs for remaining `NA`/`unverified` cells across the top 10–15 universities, confirm the `placement_gap` rule for undisclosed placement rates, and prepare an outreach brief.
