# Campus AI — Project Note

## Tools Used & Where
- **Gemini:** Research (background lookup on models, PDF structure, and public university data).
- **Claude:** Critically analyzing my own problem-solving approach, ideation, and refining task framing.
- **Antigravity (Gemini Helium):** Code assistance and implementation across `ingest.py`, `rag.py` (vector + BM25/RRF), `eval/run_eval.py`, `app.py`, `README.md`, `eval/summary.md`, `university/universities.csv`, and debugging Ollama IPv6/DNS stalls.
- **Local runtime stack (100% offline inference):** Python with `uv`, Ollama (`nomic-embed-text` + `qwen-local` / Qwen3 1.7B Q4_K_M on CPU), `pypdf`, NumPy, `rank-bm25`, and Streamlit. No cloud APIs, LangChain, or FAISS.

## Time Spent
- **Total:** ~6 hours (working continuously for the last 6 hours).


## What Worked & Key Findings
- **Local RAG pipeline built end-to-end:** 157-page AICTE AI&DS PDF ingested into 244 chunks (`data/index.json`), queried via vector search and hybrid BM25 + RRF (`k=60`), exposed in both CLI and Streamlit (`app.py`).
- **Evaluation (`n=25`, Ubuntu i5-1335U, 16 GB RAM, CPU only):**
  - *Vector only:* `15.5/25 (62.0%)` accuracy, `7/25 (28.0%)` made-up, `10/20 (50.0%)` expected-page hit, `14.36s` avg (`8.72s` on earlier run), `2169.5 MiB` combined peak.
  - *Hybrid (BM25 + RRF):* `14.5/25 (58.0%)` accuracy, `8/25 (32.0%)` made-up, `12/20 (60.0%)` expected-page hit, `13.52s` avg, `2171.1 MiB` combined peak.
  - *(Grades in both CSVs were AI-graded on request and flagged for human spot-check in `eval/summary.md`.)*
- **Main insight:** Hybrid retrieval boosted `hard`-question page recall (`4/10` → `6/10`), but accuracy slightly dipped because the biggest errors came from **flattened PDF tables** (`Q24`), **missing definition chunks** (`Q4`), and **1.7B model reasoning/refusal limits** (`Q6`, `Q23`, `Q25`).
- **University targeting (`university/universities.csv`):** Scored 25 non-partner private Indian universities using the `Need 40 + Ability to buy 30 + Readiness 30` rubric (calibrated toward NAAC A+/A++ campuses), excluding all 8 Coding Pro partners and flagging undisclosed/unverified fields as `NA = 0` with `data_completeness`.

## Week-One Plan
1. **Days 1–2 — Fix table extraction & hybrid latency:** Switch multi-column PDF tables to Markdown/header-preserving extraction (addresses `Q24`), keep table headings attached to chunks (addresses `Q4`/`Q5`/`Q11`), and cache `BM25Okapi` at startup instead of rebuilding it per query.
2. **Day 3 — Audit eval & test refusal/reasoning fixes:** Manually spot-check all 25 rows in both CSVs, tighten the system prompt to verify exact entity/role matches (addresses `Q23`), and benchmark a slightly larger quantized local model (3B–4B) on CPU for numeric-rule questions (`Q6`, `Q25`) to check the accuracy vs. latency trade-off.
3. **Days 4–5 — Complete & ship university shortlist:** Open and record direct PDF/page URLs for the remaining `NA` cells (`mou_tnp`, `transparency`, NIRF CapEx, and Bennett's UG4 median) across the top 10–15 campuses, verify competitor overlap on a per-campus basis, and hand off a prioritized outreach brief for partnerships.
