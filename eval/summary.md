# Evaluation Summary: Vector vs. Hybrid (BM25 + RRF)

> **Grading note:** `score` and `made_up` in [results_vector.csv](results_vector.csv) and [results_hybrid.csv](results_hybrid.csv) were **AI-graded** at the user's request (`"grade yourself"`). Please spot-check borderline rows (`Q14`, `Q15`, `Q16`, `Q22`) before final submission.
>
> **Rubric (applied identically to both runs):**
> - `score`: `1` = correct (or proper refusal on `unanswerable`), `0.5` = partially correct / self-contradictory right answer, `0` = wrong, missed, or fabricated answer.
> - `made_up`: `1` = contains a clearly fabricated or source-contradicting factual claim, `0` = grounded in retrieved PDF text or proper refusal.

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

*\*Expected-page hit rate checks the literal `expected_page` listed in `questions.json` against `retrieved_pages`. Hybrid flipped Q19 (`p.54`) and Q21 (`p.153`) from miss to hit, but Q7 (`p.6`) and Q14 (`p.8`) point to blank pages in the PDF (their actual text is on `p.5`/`p.7` and `p.9`), and Q12 (`p.17`)/Q22 (`p.18`) were answered accurately from syllabus pages `p.80`/`p.93`.*

### Re-run Consistency Note
Both runs are fresh back-to-back executions of `eval/run_eval.py`. Retrieval was **25/25 identical** across runs, while `qwen-local` on CPU showed slight nondeterminism even at `temperature=0` (e.g., Vector `Q16` changed from `3-3-3` to `3-0-3`, reducing Vector made-up rate from `8/25` to `7/25`). CPU response time also varied across runs (an earlier Vector run averaged `8.72 s` vs. `14.36 s` here; Hybrid stayed near `13.42 s`–`13.52 s`).

### Key Takeaway
Hybrid retrieval (BM25 + RRF) **improved expected-page recall on `hard` questions** (4/10 → 6/10; overall 10/20 → 12/20) and changed retrieved pages on 23/25 queries, yet **overall answer accuracy dipped slightly (62.0% → 58.0%)** while peak memory stayed virtually flat (`2169.5` vs `2171.1 MiB`). Most remaining failures are caused by **flattened PDF table text** and **Qwen3 1.7B reasoning/refusal limits**, not pure retrieval misses.

---

## 3 Worst Failures

### 1. Q24 (hard) — Semester VI practical courses and weekly `P` hours (`score=0`, `made_up=1` in both)
- **Expected:** `PC304 (Operating Systems)` and `PC306 (Computer Networks)`, each with `2` practical hours/week (`p. 27`).
- **Actual:**
  - *Vector:* Listed `PC302 (3), PC304 (5), PC306 (5), PE-II (3), OE-II (3)` — confusing the `Weekly Hours` column with the `P` column and including three courses with `P=0`.
  - *Hybrid:* Listed `PC302, PC304, PC306`, each with `0.5 credit per week`.
- **Cause from retrieved pages:** Both runs **did retrieve `p. 27`**, so this is not a retrieval miss. `pypdf` flattens the multi-column Semester VI table into bare space-separated numbers (e.g., `PC302 Data and Internet Security 3 3 0 0 3`), stripping column boundaries so the 1.7B model mismatches values across `Weekly Hours`, `L`, `T`, `P`, and `C`.
- **Next fix:** Switch table pages to **table-aware extraction** during ingestion (e.g., converting PDF tables into Markdown tables with explicit column headers on every row) rather than flat whitespace-collapsed text.

### 2. Q4 (easy) — "What does EEC stand for?" (`score=0`, `made_up=1` in both)
- **Expected:** `Employment Enhancement Courses (Project/Summer Internship/Seminar)` (`p. 16`).
- **Actual:** Both runs answered **`"Educational and Career Development Program. [Page 19]"`** — completely fabricated.
- **Cause from retrieved pages:** Both runs retrieved `19, 99, 122, 110` and **missed `p. 16`** (the only chunk defining the abbreviation table). Page `19` uses the acronym `EEC` in a table heading without expanding it, so the 1.7B model guessed an expansion instead of replying `"Not found in the provided document."` (A related miss happens on **Q5** and **Q11**, where neither run retrieved `p. 25`.)
- **Next fix:** Add a small **abbreviation/glossary boost or section-header-aware chunking** (keeping each table's heading with its rows, and expanding `data/index.json` BM25 caching + slightly larger candidate pool / reranker), plus test a stronger refusal prompt or stricter post-check when the exact expansion isn't present in context.

### 3. Q23 (unanswerable) — "Who is the Vice-Chancellor of the university adopting this curriculum?" (`score=0`, `made_up=1` in both)
- **Expected:** `Not found` (this is an AICTE model curriculum, not tied to a single university).
- **Actual:** Both runs claimed **`"Prof. M.P. Poonia"`** (`[Page 1]` in vector, `[Page 7]` in hybrid) is the Vice-Chancellor.
- **Cause from retrieved pages:** Both runs retrieved **`p. 7`**, which thanks `Prof. M.P. Poonia, Vice-Chairman` (of **AICTE**). The 1.7B model conflated `Vice-Chairman` with `Vice-Chancellor` and failed to recognize that the document belongs to AICTE rather than a specific adopting university.
- **Next fix:** Upgrade to a stronger local model if RAM/CPU allows (e.g., 3B–4B quantized) and tighten the system prompt to explicitly verify **exact entity/role match** before answering (and refuse if the role/title doesn't match the question).

*(Companion notable failure worth tracking: **Q6** (`score=0`, `made_up=1` in both) also retrieved the exact page `p. 21` yet computed a weighted average instead of checking the individual 40% pass rule — another symptom of 1.7B zero-shot reasoning limits when `think=False`. **Q25** likewise retrieved `p. 15` and still claimed `1 hour P = 1 credit`.)*

---

## Notable Score Differences (Vector vs. Hybrid)
- **Q14 (hard):** Vector `1` (retrieved `p. 9`, got both `Director, IIT ...` titles) vs. Hybrid `0.5` (retrieved `p. 7` only, missed `Director` titles and phrased it as `"directed the development"`).
- **Q15 (easy):** Vector `1` (`AA/A+ [Page 21]`) vs. Hybrid `0.5` (gave `AA/A+`, then appended `"not explicitly mentioned... Not found"` due to noise from `p. 72`).
- **Q19 (hard):** Both `0/0` — hybrid **did** retrieve `p. 54` (`17` numbered experiments), unlike vector, yet still parroted `"10–12"` instead of counting the list.
- **Q21 (hard):** Both `1/0` — hybrid retrieved both `p. 152` and `p. 153` and gave exact `1:20`.
