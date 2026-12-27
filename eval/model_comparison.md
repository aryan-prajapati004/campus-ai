# Model & Parameter Comparison (5 Controlled Runs)

All 5 configurations were evaluated on the exact same 25 questions ([questions.json](questions.json): `10 easy`, `10 hard`, `5 unanswerable`), same index (`data/index.json`, 244 chunks, `nomic-embed-text`), same prompt, `temperature = 0`, and `num_ctx = 4096`, on Ubuntu (Intel i5-1335U, 16 GB RAM, CPU only).

> **Models tested (both `< 4B` params, local via Ollama):**
> - `qwen-local`: `hf.co/bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M` (`1.3 GB` disk; `think=False` + `/no_think`)
> - `phi-local`: `hf.co/bartowski/microsoft_Phi-4-mini-instruct-GGUF:Q4_K_M` (`2.5 GB` disk; `think=None` + `/no_think` kept unchanged for strict 1-variable swap)
>
> **Grading note:** `score` (`1` / `0.5` / `0`) and `made_up` (`1` / `0`) in all 5 CSVs were **AI-graded** using the same rubric as [summary.md](summary.md). Spot-check borderline rows (`Q14`, `Q15`, `Q16`, `Q22`, `Q25`) before submission.

## Side-by-Side Comparison

| Model | Retrieval | `top_k` | Accuracy (`n=25`) | Easy (`10`) | Hard (`10`) | Unans. (`5`) | Made-up (`n=25`) | Page hit (`20`) | Avg time | Peak Python | Peak Ollama | Combined peak | CSV |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `qwen-local` | vector | 4 | **15.5 / 25 (62.0%)** | 7.0 | 4.5 | 4.0 | 7 / 25 (28.0%) | 10 / 20 (50%) | 14.36 s | 72.0 MiB | 2097.5 MiB | **2169.5 MiB** | [results_vector.csv](results_vector.csv) |
| `qwen-local` | hybrid (RRF `k=60`) | 4 | 14.5 / 25 (58.0%) | 6.5 | 4.0 | 4.0 | 8 / 25 (32.0%) | **12 / 20 (60%)** | **13.52 s** | 73.6 MiB | 2097.5 MiB | 2171.1 MiB | [results_hybrid.csv](results_hybrid.csv) |
| `qwen-local` | hybrid (RRF `k=60`) | **6** | 14.5 / 25 (58.0%) | **7.5** | 4.0 | 3.0 | 10 / 25 (40.0%) | **12 / 20 (60%)** | 23.87 s | 76.1 MiB | 2097.5 MiB | 2173.6 MiB | [results_qwen_hybrid_k6.csv](results_qwen_hybrid_k6.csv) |
| `phi-local` | vector | 4 | **15.5 / 25 (62.0%)** | 6.5 | 4.0 | **5.0** | 2 / 25 (8.0%) | 10 / 20 (50%) | 20.32 s | 71.6 MiB | 3334.9 MiB | 3406.5 MiB | [results_phi_vector.csv](results_phi_vector.csv) |
| `phi-local` | hybrid (RRF `k=60`) | 4 | 14.5 / 25 (58.0%) | 6.5 | 3.0 | **5.0** | **1 / 25 (4.0%)** | **12 / 20 (60%)** | 17.92 s | 74.9 MiB | 3334.9 MiB | 3409.8 MiB | [results_phi_hybrid.csv](results_phi_hybrid.csv) |

*(Note: Before each model family switch, the previous model was unloaded via `ollama stop` so `ollama ps` measures only the active chat model + `nomic-embed-text`.)*

## What Each Parameter Change Showed

### 1. Model swap: `qwen-local` (1.7B) → `phi-local` (3.8B)
- **Biggest win — hallucination collapse:**
  - Vector: made-up dropped **28.0% → 8.0%** (`7/25 → 2/25`, **-20.0 pp**) at identical accuracy (`15.5/25 = 62.0%`).
  - Hybrid: made-up dropped **32.0% → 4.0%** (`8/25 → 1/25`, **-28.0 pp**) — **only `Q4` (`EEC`) was fabricated across all 25 questions!**
  - Unanswerable questions hit **5/5 (100%)** on both Phi-4-mini runs (fixed **`Q23`**, where Qwen invented Prof. M.P. Poonia as Vice-Chancellor in every run).
  - Phi-4-mini hybrid was the **only run to get `Q16` 100% right** (`PC303`, `L-T-P: 3-0-3`, `4.5 credits`).
- **Trade-offs:**
  - Over-refusal on several answerable questions (`Q7`, `Q20`, `Q21` in Phi-4-mini).
  - Higher RAM: **+1237 MiB** (~57% more combined peak: `3409.8` vs `2171.1 MiB`).
  - Slower CPU latency: **+4.40 s to +5.96 s** per query (`17.92–20.32 s` vs `13.52–14.36 s`).

### 2. Retrieval swap: `vector` → `hybrid (BM25 + RRF k=60)` (at `top_k=4`)
- Consistently improved expected-page recall from **10/20 (50%) → 12/20 (60%)** on both models.
- Did **not** raise final answer accuracy (`62% → 58%` on both models), confirming the bottleneck is table flattening + generation/refusal behavior rather than retrieval alone.

### 3. Context size swap: `top_k = 4` → `top_k = 6` (`qwen-local` hybrid)
- **Backfired across every major metric:**
  - Expected-page hit rate stayed flat at **12/20 (60%)**.
  - Made-up rate jumped **32.0% → 40.0%** (`8/25 → 10/25`, worst of all 5 runs): extra noisy chunks caused `Q13` (unanswerable) to fabricate `"less than 40%"`, `Q14` to fabricate `"Akhtar University (AKTU)"`, `Q19` to guess `12`, and `Q5` to guess `eighth semester, 16 credits`.
  - Latency spiked **+76.5%** (**`13.52 s → 23.87 s`**).
- **Conclusion:** Keep `top_k = 4`; larger `top_k` adds distraction and CPU cost without adding recall.

## Practical Recommendation
- **For low-hallucination / trustworthy Q&A (when 3.4 GB RAM & ~18s CPU latency are acceptable):** **`phi-local` (Phi-4-mini Q4_K_M)** is dramatically safer (`4%–8%` made-up vs `28%–40%` for Qwen3 1.7B).
- **For fastest / lowest-RAM footprint (2.2 GB RAM):** `qwen-local` is ~30% faster and uses ~1.2 GB less RAM, but requires tighter grounding/table cleanup before trusting its answers.
- **Note on `/no_think`:** Left unchanged in the prompt during `phi-local` runs to isolate the model variable strictly; removing `" /no_think"` for non-Qwen models and fixing flattened tables are clean next experiments.
