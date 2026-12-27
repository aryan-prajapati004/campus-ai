# Campus AI

Local, offline Q&A over the **AICTE Model Curriculum for B.Tech CSE (AI & DS)** (`data/curriculum.pdf`, 157 pages) with `[Page N]` citations. Runs fully on CPU with **Python (`uv`)**, **Ollama**, **NumPy**, **rank-bm25**, and **Streamlit** — no cloud APIs, LangChain, or FAISS.

## Quickstart (under 10 minutes on a fresh clone)

### 1. Prerequisites
- Python `>= 3.11` and [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- [Ollama](https://ollama.com/download) (Linux):
  ```bash
  curl -fsSL https://ollama.com/install.sh | sh
  ```

### 2. Clone & install Python dependencies
```bash
git clone https://github.com/aryan-prajapati004/campus-ai.git
cd campus-ai
uv sync
```

### 3. Pull & alias the local models
Make sure Ollama is running (`ollama serve`, or already running as a systemd service), then pull the exact models used in this project and alias them to match `ingest.py` and `rag.py`:

```bash
ollama pull hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:F16
ollama cp hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:F16 nomic-embed-text

ollama pull hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M
ollama cp hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M qwen-local
```

### 4. Build the local vector index
```bash
uv run python ingest.py
```
Reads `data/curriculum.pdf` page by page with `pypdf`, strips the repeated AICTE running header, splits text into 250-word chunks (50-word overlap), embeds each chunk with `nomic-embed-text` (`"search_document: "` prefix), and saves 244 chunks to `data/index.json` (takes ~2.5 min on CPU). `data/index.json` is gitignored.

### 5. Run the app or CLI
**Streamlit UI:**
```bash
uv run streamlit run app.py
```

**CLI:**
```bash
uv run python rag.py "What is the total number of credits for the programme?"
uv run python rag.py "What is the total number of credits for the programme?" --vector-only
```

## Evaluation Results

25 questions (`10 easy`, `10 hard`, `5 unanswerable`) in [eval/questions.json](eval/questions.json), measured on Ubuntu (Intel i5-1335U, 16 GB RAM, CPU only). Full breakdown and failure analysis in [eval/summary.md](eval/summary.md).

Reproduce:
```bash
uv run python eval/run_eval.py --vector-only   # writes eval/results_vector.csv
uv run python eval/run_eval.py                 # writes eval/results_hybrid.csv
```

| Metric | Vector only | Hybrid (BM25 + RRF, `k=60`) |
| --- | --- | --- |
| Overall accuracy (`n=25`)* | **15.5 / 25 (62.0%)** | **14.5 / 25 (58.0%)** |
| Easy / Hard / Unanswerable* | 70.0% / 45.0% / 80.0% | 65.0% / 40.0% / 80.0% |
| Made-up rate (`n=25`)* | **7 / 25 (28.0%)** | **8 / 25 (32.0%)** |
| Expected-page in top 4 (`n=20` answerable) | 10 / 20 (50.0%) | **12 / 20 (60.0%)** |
| Average response time | 14.36 s | **13.52 s** |
| Peak memory (Python RSS + Ollama `ps`) | **2169.5 MiB** (`72.0` + `2097.5`) | 2171.1 MiB (`73.6` + `2097.5`) |

*\*`score` and `made_up` in the committed CSVs were AI-graded on request and are noted for human spot-checking in [eval/summary.md](eval/summary.md). CPU latency varies across runs (an earlier vector run averaged `8.72 s` vs. `14.36 s` on the latest run).*

Hybrid retrieval raised expected-page recall on `hard` questions (4/10 → 6/10; overall 50% → 60%), while overall answer accuracy dipped slightly because most remaining errors stem from PDF table flattening and Qwen3 1.7B reasoning limits rather than retrieval alone.

## Files
- `ingest.py` — PDF extraction, header cleanup, chunking, embedding → `data/index.json`
- `rag.py` — Cosine vector search + optional BM25/RRF (`k=60`) + cited Qwen3 prompting
- `app.py` — Streamlit UI with mode toggle, answer, response time, and source passages
- `eval/` — `questions.json`, `run_eval.py`, `results_vector.csv`, `results_hybrid.csv`, `summary.md`

## Limitations
- **No OCR:** Text inside images, diagrams, or scanned pages is not read (`pypdf` text extraction only).
- **Flattened tables:** Multi-column PDF tables lose column delimiters during extraction, causing the 1.7B model to misalign columns (e.g., Semester VI `P` hours in `Q24`).
- **Small local model (1.7B, CPU):** Can misapply numeric rules (`Q6`, `Q25`), invent acronym expansions when a definition chunk is missed (`Q4`), or conflate similar titles (`Q23`: Vice-Chairman vs. Vice-Chancellor).
- **Per-query BM25 rebuild:** `rag.py` builds `BM25Okapi` on each call instead of caching it in memory.
- **Page-number offset:** Citations use PDF viewer page numbers starting at 1, which are `+1` ahead of printed page numbers because page 1 is the cover.
- **Evaluation grading:** `results_vector.csv` and `results_hybrid.csv` grades were AI-assisted; spot-check borderline items (`Q14`, `Q15`, `Q16`, `Q22`).
- **Single document:** Hardcoded to `data/curriculum.pdf` / `data/index.json`.
