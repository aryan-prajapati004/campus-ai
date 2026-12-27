# Evaluation Summary: Vector vs. Hybrid (BM25 + RRF)

> **Grading note:** `score` and `made_up` in [results_vector.csv](results_vector.csv) and [results_hybrid.csv](results_hybrid.csv) were AI-graded. Spot-check borderline rows (`Q14`, `Q15`, `Q16`, `Q22`) before final submission.
>
> **Rubric:**
> - `score`: `1` = correct (or proper refusal on `unanswerable`), `0.5` = partially correct or self-contradictory right answer, `0` = wrong, missed, or fabricated answer.
> - `made_up`: `1` = contains a fabricated or source-contradicting claim, `0` = grounded in retrieved PDF text or proper refusal.

## Before / After Table

Same setup across both runs: `qwen-local` (Qwen3 1.7B Q4_K_M), `nomic-embed-text`, 244 chunks (250 words / 50 overlap), `TOP_K = 4`, `temperature = 0`, `num_ctx = 4096`, `think = False` + `/no_think`, same 25 questions in [questions.json](questions.json). Only retrieval changed (`hybrid=False` vs. `BM25Okapi` + RRF `k=60`).

| Metric | Vector only (`results_vector.csv`) | Hybrid BM25 + RRF (`results_hybrid.csv`) | Change |
| --- | --- | --- | --- |
| **Overall accuracy** (`n=25`) | **15.5 / 25 (62.0%)** | **14.5 / 25 (58.0%)** | -4.0 pp |
| Easy accuracy (`n=10`) | 7.0 / 10 (70.0%) | 6.5 / 10 (65.0%) | -5.0 pp |
| Hard accuracy (`n=10`) | 4.5 / 10 (45.0%) | 4.0 / 10 (40.0%) | -5.0 pp |
| Unanswerable accuracy (`n=5`) | 4.0 / 5 (80.0%) | 4.0 / 5 (80.0%) | 0.0 pp |
| **Made-up rate** (`n=25`) | **7 / 25 (28.0%)** | **8 / 25 (32.0%)** | +4.0 pp |
| Made-up — Easy (`n=10`) | 2 / 10 (20.0%) | 2 / 10 (20.0%) | 0.0 pp |
| Made-up — Hard (`n=10`) | 4 / 10 (40.0%) | 5 / 10 (50.0%) | +10.0 pp |
| Made-up — Unanswerable (`n=5`) | 1 / 5 (20.0%) | 1 / 5 (20.0%) | 0.0 pp |
| Expected-page in top 4 (`n=20` answerable)* | 10 / 20 (50.0%) | 12 / 20 (60.0%) | +10.0 pp |
| **Average response time** | **14.36 s** | **13.52 s** | -0.84 s (-5.8%) |
| Peak memory — Python RSS | 72.0 MiB | 73.6 MiB | +1.6 MiB |
| Peak memory — Ollama `ps` | 2097.5 MiB | 2097.5 MiB | 0.0 MiB |
| **Peak memory — combined** | **2169.5 MiB** | **2171.1 MiB** | +1.6 MiB |

*\*Checks the literal `expected_page` in `questions.json` against `retrieved_pages`. Hybrid flipped Q19 (`p.54`) and Q21 (`p.153`) from miss to hit. Q7 (`p.6`) and Q14 (`p.8`) point to header-only pages in the PDF (actual text is on `p.5`/`p.7` and `p.9`). Q12 (`p.17`) and Q22 (`p.18`) were answered from syllabus pages `p.80` and `p.93`.*

### Re-run Consistency
Both runs are fresh executions of `eval/run_eval.py`. Retrieval was identical on all 25 questions across runs, while `qwen-local` on CPU showed small output drift at `temperature=0` (Vector `Q16` changed from `3-3-3` to `3-0-3`, moving Vector made-up rate from `8/25` to `7/25`). CPU response time also varied across runs (an earlier Vector run averaged `8.72 s` vs. `14.36 s` here).

### Summary
Hybrid retrieval improved expected-page recall on `hard` questions (`4/10` to `6/10`; overall `10/20` to `12/20`) and changed retrieved pages on 23/25 queries. Overall accuracy dropped slightly (`62.0%` to `58.0%`), and peak memory barely changed (`2169.5` vs `2171.1 MiB`). Most errors come from flattened PDF tables and 1.7B model limits, not retrieval alone.

## 3 Worst Failures

### 1. Q24 (hard) — Semester VI practical courses and weekly `P` hours (`score=0`, `made_up=1` in both)
- **Expected:** `PC304 (Operating Systems)` and `PC306 (Computer Networks)`, `2` practical hours/week each (`p. 27`).
- **Actual:**
  - Vector: `PC302 (3), PC304 (5), PC306 (5), PE-II (3), OE-II (3)` — mixed up `Weekly Hours` with `P`.
  - Hybrid: `PC302, PC304, PC306`, each with `0.5 credit per week`.
- **Cause:** Both runs retrieved `p. 27`, so retrieval succeeded. `pypdf` flattens the table into space-separated text, so the 1.7B model loses column alignment.
- **Next fix:** Extract table pages as Markdown tables with column headers on each row.

### 2. Q4 (easy) — "What does EEC stand for?" (`score=0`, `made_up=1` in both)
- **Expected:** `Employment Enhancement Courses (Project/Summer Internship/Seminar)` (`p. 16`).
- **Actual:** Both runs answered `"Educational and Career Development Program. [Page 19]"`.
- **Cause:** Both runs retrieved `19, 99, 122, 110` and missed `p. 16`. Page `19` uses `EEC` without defining it, and the model guessed an expansion instead of refusing.
- **Next fix:** Keep table headings with their rows during chunking and test stricter refusal rules when a definition is absent.

### 3. Q23 (unanswerable) — "Who is the Vice-Chancellor of the university adopting this curriculum?" (`score=0`, `made_up=1` in both)
- **Expected:** `Not found` (AICTE model curriculum, not tied to one university).
- **Actual:** Both runs answered `"Prof. M.P. Poonia"` (`[Page 1]` in vector, `[Page 7]` in hybrid).
- **Cause:** Both runs retrieved `p. 7`, which thanks `Prof. M.P. Poonia, Vice-Chairman` of AICTE. The 1.7B model confused `Vice-Chairman` with `Vice-Chancellor`.
- **Next fix:** Use a stronger local model (`phi-local` fixed `Q23` in [model_comparison.md](model_comparison.md)) and tighten the prompt to check exact role matches.

*(Two related failures: `Q6` retrieved `p. 21` and misapplied the 40% pass rule; `Q25` retrieved `p. 15` and claimed `1 hour P = 1 credit`.)*

## Notable Score Differences (Vector vs. Hybrid)
- **Q14 (hard):** Vector `1` (retrieved `p. 9`, got both `Director` titles) vs. Hybrid `0.5` (retrieved `p. 7` only).
- **Q15 (easy):** Vector `1` (`AA/A+ [Page 21]`) vs. Hybrid `0.5` (gave `AA/A+`, then appended `"not explicitly mentioned... Not found"`).
- **Q19 (hard):** Both `0/0` — hybrid retrieved `p. 54` (`17` experiments) but still answered `"10–12"`.
- **Q21 (hard):** Both `1/0` — hybrid retrieved `p. 152` and `p. 153` and gave `1:20`.
