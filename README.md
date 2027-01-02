# Campus Proof

Offline Q&A over the AICTE B.Tech AI & Data Science curriculum (`data/curriculum.pdf`, 157 pages). Every answer links to the PDF page behind it with highlighted lines. Runs locally on CPU — no cloud APIs, LangChain, or FAISS.

![Campus Proof app screenshot](docs/screenshot.png)

## Quickstart

### 1. Install `uv` and Ollama

**Linux**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://ollama.com/install.sh | sh
```

**macOS**
```bash
brew install uv ollama
```

**Windows (PowerShell)**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
winget install Ollama.Ollama
```

### 2. Clone and install dependencies
```bash
git clone https://github.com/aryan-prajapati004/campus-ai.git
cd campus-ai
uv sync
```

### 3. Pull and alias the local models
Make sure Ollama is running (`ollama serve` if it isn't already running as a background service):

```bash
ollama pull hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:F16
ollama cp hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:F16 nomic-embed-text

ollama pull hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M
ollama cp hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M qwen-local

ollama pull hf.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF:Q4_K_M
ollama cp hf.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF:Q4_K_M phi-local
```

### 4. Build the index
```bash
uv run python ingest.py
```
Creates `data/index.json` (244 chunks, 250 words / 50-word overlap, ~2.5 min on CPU).

### 5. Run the app
```bash
uv run streamlit run app.py
```
Or use the CLI:
```bash
uv run python rag.py "What is the total number of credits for the programme?"
uv run python rag.py "What is the hostel fee?" --model phi-local
```

## Results

25 questions (`10 easy`, `10 hard`, `5 unanswerable`) in [eval/questions.json](eval/questions.json), measured on CPU (Ubuntu, i5-1335U, 16 GB RAM).

| Model | Retrieval | `top_k` | Accuracy | Made-up | Page hit (`20`) | Avg time | Peak RAM |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `qwen-local` | vector | 4 | **62.0%** | 28.0% | 50% | 14.36 s | **2.1 GiB** |
| `qwen-local` | hybrid | 4 | 58.0% | 32.0% | **60%** | **13.52 s** | 2.1 GiB |
| `phi-local` | vector | 4 | **62.0%** | 8.0% | 50% | 20.32 s | 3.3 GiB |
| `phi-local` | hybrid | 4 | 58.0% | **4.0%** | **60%** | 17.92 s | 3.3 GiB |

*See [eval/eval.md](eval/eval.md) and [eval/part_b_report.pdf](eval/part_b_report.pdf) for the full comparison, takeaways, and failure analysis.*

## Project Structure
- `app.py` — Streamlit UI with highlighted `[Page N]` badges, PDF proof view, `Confidence`, and `Response time`
- `rag.py` — Vector search, optional BM25 + RRF (`k=60`), cached index/BM25, refusal normalization
- `ingest.py` — PDF extraction (`pypdf`), header cleanup, chunking, embedding to `data/index.json`
- `eval/` — Test questions, runner (`run_eval.py`), v1 history, and v2 runs + `review.csv`
- `university/` — Scored list of 25 private Indian universities (`universities.csv`, `score.py`, `README.md`)
- `note.md` — Tools used, time spent, and week-one plan

## Known Limitations
- **No OCR:** Text inside images or scanned pages is not read.
- **Flattened tables:** Multi-column PDF tables lose alignment, causing errors on table questions (e.g., `Q24`).
- **Blank/divider pages:** ~37 short chunks remain in the index and can take retrieval slots.
- **Small local models:** `qwen-local` (1.7B) can hallucinate when context is missing; `phi-local` (3.8B) is safer but slower and refuses more often.
- **Page offset & license:** Citations use 1-based PDF viewer page numbers (`+1` vs. printed numbers). `pymupdf` is dual-licensed (AGPL or commercial).
