# Campus Proof

Local, offline Q&A over the AICTE Model Curriculum for B.Tech CSE (AI & DS) (`data/curriculum.pdf`, 157 pages). Every answer links to the PDF page behind it with highlighted lines. Runs on CPU with Python (`uv`), Ollama, NumPy, `rank-bm25`, PyMuPDF, and Streamlit. No cloud APIs, LangChain, or FAISS.

![Campus Proof app screenshot](docs/screenshot.png)

## Quickstart (under 10 minutes after model download)

### 1. Prerequisites
- Python `>= 3.11` and [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- [Ollama](https://ollama.com/download) (Linux):
  ```bash
  curl -fsSL https://ollama.com/install.sh | sh
  ```

### 2. Clone and install dependencies
```bash
git clone https://github.com/aryan-prajapati004/campus-ai.git
cd campus-ai
uv sync
```

### 3. Pull and alias the local models
Make sure Ollama is running (`ollama serve`, or already running as a service):

```bash
ollama pull hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:F16
ollama cp hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:F16 nomic-embed-text

ollama pull hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M
ollama cp hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M qwen-local

ollama pull hf.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF:Q4_K_M
ollama cp hf.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF:Q4_K_M phi-local
```

### 4. Build the local index
```bash
uv run python ingest.py
```
Reads `data/curriculum.pdf` with `pypdf`, removes the repeated AICTE header, splits text into 250-word chunks (50-word overlap), embeds each chunk with `nomic-embed-text`, and writes 244 chunks to `data/index.json`. `data/index.json` is gitignored.

### 5. Run the app or CLI
**Web app:**
```bash
uv run streamlit run app.py
```
- Side-by-side answer and PDF page with up to 4 highlighted lines.
- **View page larger** opens the page in a larger dialog.
- Three example question buttons (`Total credits`, `About PC204`, `Not in the document`).
- Flags numbers and course codes in the answer that do not appear in the question or retrieved text.
- Shows a plain "Not found in this document" notice when the full answer is the refusal.
- Sidebar lets you pick **Faster** (`qwen-local`, default) or **More careful** (`phi-local`), and toggle keyword + meaning search (off by default).

**CLI:**
```bash
uv run python rag.py "What is the total number of credits for the programme?"
uv run python rag.py "What is the total number of credits for the programme?" --vector-only
```

## Evaluation Results

25 questions (`10 easy`, `10 hard`, `5 unanswerable`) in [eval/questions.json](eval/questions.json), run on Ubuntu (Intel i5-1335U, 16 GB RAM, CPU only). Full details in [eval/summary.md](eval/summary.md) and [eval/model_comparison.md](eval/model_comparison.md).

Reproduce:
```bash
uv run python eval/run_eval.py --vector-only
uv run python eval/run_eval.py
```

### Qwen vs Phi-4-mini (copied from [eval/model_comparison.md](eval/model_comparison.md))

| Model | Retrieval | `top_k` | Accuracy (`n=25`) | Easy (`10`) | Hard (`10`) | Unans. (`5`) | Made-up (`n=25`) | Page hit (`20`) | Avg time | Peak Python | Peak Ollama | Combined peak | CSV |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `qwen-local` | vector | 4 | **15.5 / 25 (62.0%)** | 7.0 | 4.5 | 4.0 | 7 / 25 (28.0%) | 10 / 20 (50%) | 14.36 s | 72.0 MiB | 2097.5 MiB | **2169.5 MiB** | [results_vector.csv](eval/results_vector.csv) |
| `qwen-local` | hybrid (RRF `k=60`) | 4 | 14.5 / 25 (58.0%) | 6.5 | 4.0 | 4.0 | 8 / 25 (32.0%) | **12 / 20 (60%)** | **13.52 s** | 73.6 MiB | 2097.5 MiB | 2171.1 MiB | [results_hybrid.csv](eval/results_hybrid.csv) |
| `qwen-local` | hybrid (RRF `k=60`) | **6** | 14.5 / 25 (58.0%) | **7.5** | 4.0 | 3.0 | 10 / 25 (40.0%) | **12 / 20 (60%)** | 23.87 s | 76.1 MiB | 2097.5 MiB | 2173.6 MiB | [results_qwen_hybrid_k6.csv](eval/results_qwen_hybrid_k6.csv) |
| `phi-local` | vector | 4 | **15.5 / 25 (62.0%)** | 6.5 | 4.0 | **5.0** | 2 / 25 (8.0%) | 10 / 20 (50%) | 20.32 s | 71.6 MiB | 3334.9 MiB | 3406.5 MiB | [results_phi_vector.csv](eval/results_phi_vector.csv) |
| `phi-local` | hybrid (RRF `k=60`) | 4 | 14.5 / 25 (58.0%) | 6.5 | 3.0 | **5.0** | **1 / 25 (4.0%)** | **12 / 20 (60%)** | 17.92 s | 74.9 MiB | 3334.9 MiB | 3409.8 MiB | [results_phi_hybrid.csv](eval/results_phi_hybrid.csv) |

*`score` and `made_up` in the CSVs were AI-graded and still need human spot-checking (see [eval/summary.md](eval/summary.md)). CPU latency varies across runs (an earlier vector run in `eval/results_vector_baseline.csv` averaged `8.72 s`).*

## Files
- `ingest.py` — PDF text extraction, header cleanup, chunking, and embedding to `data/index.json`
- `rag.py` — Vector search, optional BM25 + RRF (`k=60`), and cited Ollama chat prompting
- `app.py` — Campus Proof Streamlit app with side-by-side answer, highlighted PDF page, and larger page view
- `.streamlit/config.toml` — Theme accent color and `gatherUsageStats = false`
- `eval/` — `questions.json`, `run_eval.py`, result CSVs, `summary.md`, `model_comparison.md`
- `university/` — `universities.csv` and `README.md` (25 private Indian universities scoring rubric)
- `note.md` — Project note, tools used, time spent, and week-one plan
- `docs/screenshot.png` — Screenshot of the Campus Proof app

## Limitations and Licensing
- **No OCR:** Text inside images, diagrams, or scanned pages is not extracted.
- **Flattened tables:** `pypdf` strips column alignment from multi-column tables, which causes errors on table questions like `Q24`.
- **Small local models on CPU:** `qwen-local` (1.7B) can invent answers when context is missing (`Q4`) or misread titles (`Q23`). `phi-local` (3.8B) reduces made-up answers but refuses more often and uses more RAM and time.
- **Per-query BM25 rebuild:** `rag.py` rebuilds `BM25Okapi` on each hybrid query.
- **Page-number offset:** Citations use 1-based PDF viewer page numbers, which are 1 ahead of printed page numbers because page 1 is the cover.
- **Single document:** Hardcoded to `data/curriculum.pdf` and `data/index.json`.
- **Evaluation grading:** `score` and `made_up` in all scored CSVs are AI-graded and flagged for human review.
- **PyMuPDF license:** `pymupdf` is dual-licensed under **AGPL** or a **commercial license**.
