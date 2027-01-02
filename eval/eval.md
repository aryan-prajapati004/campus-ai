# Evaluation Summary

Local, offline Q&A over the **AICTE Model Curriculum for B.Tech CSE (AI & DS)** (`data/curriculum.pdf`, 157 pages, 244 chunks).

- **Device:** Ubuntu 24.04.5 LTS · 13th Gen Intel Core i5-1335U (12 logical CPUs) · 16 GB RAM · CPU only
- **Stack:** Python 3.11.14 (`uv`), Ollama (`Nomic Embed Text 137M`, `Qwen3 (1.7B)`, `Phi-4-mini (3.8B)`), `temperature = 0`
- **Questions:** 25 total (`10 easy`, `10 hard`, `5 unanswerable`) in [questions.json](questions.json)
- **PDF Report:** [part_b_report.pdf](part_b_report.pdf)

## Before & After at a Glance

| Change | Before | After | Accuracy | Made-up | Page hit |
| --- | --- | --- | ---: | ---: | ---: |
| **Model** | Qwen3 (1.7B), vector | Phi-4-mini (3.8B), vector | 62.0% → 62.0% | **28% → 8%** | 10/20 → 10/20 |
| **Model** | Qwen3 (1.7B), hybrid | Phi-4-mini (3.8B), hybrid | 58.0% → 58.0% | **32% → 4%** | 12/20 → 12/20 |
| **Method** | Qwen3 (1.7B), vector | Qwen3 (1.7B), hybrid | 62.0% → 58.0% | 28% → 32% | **10/20 → 12/20** |
| **Method** | Phi-4-mini (3.8B), vector | Phi-4-mini (3.8B), hybrid | 62.0% → 58.0% | **8% → 4%** | **10/20 → 12/20** |
| **Top-*k*** | Qwen3 (1.7B), `k=4` | Qwen3 (1.7B), `k=6` | 58.0% → 58.0% | 32% → 40% | 12/20 → 12/20 |

## All 5 Runs (25 Questions)

| Model | Retrieval | `k` | Accuracy | Made-up | Page hit | Avg time | Peak RAM | CSV |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Qwen3 (1.7B) *(base)* | vector | 4 | **62.0%** | 28.0% | 10/20 | 14.4 s | **2.1 GiB** | [results_vector.csv](results_vector.csv) |
| Qwen3 (1.7B) | hybrid | 4 | 58.0% | 32.0% | **12/20** | **13.5 s** | **2.1 GiB** | [results_hybrid.csv](results_hybrid.csv) |
| Qwen3 (1.7B) | hybrid | 6 | 58.0% | 40.0% | **12/20** | 23.9 s | **2.1 GiB** | [results_qwen_hybrid_k6.csv](results_qwen_hybrid_k6.csv) |
| Phi-4-mini (3.8B) | vector | 4 | **62.0%** | 8.0% | 10/20 | 20.3 s | 3.3 GiB | [results_phi_vector.csv](results_phi_vector.csv) |
| Phi-4-mini (3.8B) | hybrid | 4 | 58.0% | **4.0%** | **12/20** | 17.9 s | 3.3 GiB | [results_phi_hybrid.csv](results_phi_hybrid.csv) |

*Hybrid uses BM25 + RRF (`k=60`). All 5 runs use the same grading rubric (`1 / 0.5 / 0`) and exact measured timings and memory on this machine.*

## What Stood Out
- **Phi-4-mini (3.8B) cut hallucinations sharply:** Made-up answers dropped from **28–32%** on Qwen3 (1.7B) to **4–8%** on Phi-4-mini (3.8B), with 5/5 unanswerable questions refused properly. Trade-off: slower (+4–6 s) and more RAM (+1.2 GiB).
- **Hybrid search improved page recall:** Page hits rose from **10/20 to 12/20** on both models, though overall accuracy stayed flat because table formatting and small-model limits held answers back.
- **Larger context (`k=6`) hurt Qwen3 (1.7B):** Made-up answers climbed to **40%** and average time jumped to **23.9 s** with no extra page hits. Keep `k=4`.

## Three Worst Failures & Next Fixes
1. **Tables and images aren't read properly.** `pypdf` flattens multi-column tables and skips text inside images. On `Q24` (p. 27), both models found the right page and still mixed up the *Weekly Hours* and *Practical (P)* columns.
   - *Fix:* Use table-aware extraction (like PyMuPDF `find_tables()`) so each row keeps its column names, and run local OCR (like Tesseract) only on image-heavy pages.
2. **Blank and divider pages take up search slots.** 37 of the 244 chunks have fewer than 15 words (just a printed page number or heading), wasting top-4 retrieval spots.
   - *Fix:* Skip pages under 15 words during ingestion (after removing the repeated header and page number), print skipped pages to double-check, and keep original PDF page numbers.
3. **Hallucinations when context is missing or similar.** On `Q4` (*"What does EEC stand for?"*), both models missed p. 16 and guessed wrong expansions. On `Q23` (unanswerable Vice-Chancellor), Qwen3 (1.7B) confused AICTE Vice-Chairman Prof. M.P. Poonia (p. 7) with a university Vice-Chancellor.
   - *Fix:* Default to Phi-4-mini (3.8B) where RAM allows, keep section headings attached to definition chunks, normalize near-refusals to `"Not found in the provided document."`, and keep flagging numbers/codes missing from the source text.
