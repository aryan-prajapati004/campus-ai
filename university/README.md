# Part C — Scored List of 25 Private Indian Universities

Scored list in [universities.csv](universities.csv) identifying private Indian universities best suited for an **AI-enabled campus** (calibrated for NAAC A+/A++ campuses with infrastructure capacity), using **public data only**.

## Exclusions & Data Hygiene
- **Excluded Coding Pro partners (0 included):** JG University, Gandhinagar University, Jaipur National University, NIILM University, Sanskriti University, Sri Sri University, Jagadguru Kripalu University, SAM Global University.
- **`NA = 0` rule:** Any undisclosed or unverified metric is recorded as `NA` and scored `0` rather than estimated. A `data_completeness` column (`8/11`–`10/11`) flags missing values transparently (`transparency` is `NA` across all 25 rows because individual LMS/syllabus PDFs were not opened; `mou_tnp` is `NA` unless exact partner counts were verified; Bennett University's standalone NIRF UG 4-year engineering median is `NA`).
- **Source URLs:** Every row includes `website_url`, `primary_source_url` (e.g., `nirfindia.org` or official site), and `partner_check_url` (e.g., `kalvium.com`, `sunstone.in`).

## Scoring Rubric (100 points)

### Need — 40 points
*Measures placement uplift urgency and open whitespace.*

| Feature | What it measures | Scoring | Public source |
| --- | --- | --- | --- |
| **Placement gap** (`15`) | NIRF UG engineering median salary or placement rate *(top-down: check `15`, then `10`, then `4`)* | `< ₹4.5 LPA` or `< 60%` = **15**; `₹4.5–6.5 LPA` or `60–75%` = **10**; `> ₹6.5 LPA` and `> 75%` = **4**; undisclosed = **0 (`NA`)** | NIRF PDF / university placement report |
| **Partner whitespace** (`10`) | Absence of an embedded coding-degree competitor (`Kalvium`, `Futurense`, `NIAT`, `Sunstone`, `Scaler`) | None = **10**; limited/other-campus = **5**; major embedded partner = **0** | `kalvium.com`, `futurense.com`, `niatindia.com`, `sunstone.in`, university pages |
| **Computing scale** (`10`) | CS/IT/AI/DS/BCA/MCA program scale or annual engineering intake | `≥ 5` programs or `≥ 600` intake = **10**; `2–4` or `200–599` = **6**; `1` or `< 200` = **3** | University academics / NIRF / AICTE disclosures |
| **Non-metro location** (`5`) | Distance from the 8 Tier-1 metros (Delhi NCR, Mumbai, Bengaluru, Hyderabad, Chennai, Pune, Kolkata, Ahmedabad) | Tier-3 / non-metro = **5**; Tier-2 = **3**; Tier-1 metro = **1** | Official address / city tier |

### Ability to buy — 30 points
*Measures institutional pedigree, fee-paying capacity, and scale/infrastructure budget.*

| Feature | What it measures | Scoring | Public source |
| --- | --- | --- | --- |
| **NAAC & standing** (`10`) | NAAC grade / NIRF ranking | NAAC `A+`/`A++` = **10**; `A` or NIRF top 100 = **6**; `B++` or NIRF 101–200 = **3**; `B`/`B+` or unaccredited = **0** | NAAC / NIRF / university accreditation page |
| **Annual tuition fee** (`10`) | Per-year B.Tech CSE (or closest computing degree) tuition | `≥ ₹1.75L/yr` = **10**; `₹1.25–1.74L/yr` = **6**; `< ₹1.25L/yr` = **2** | Official fee page / admission brochure |
| **Scale & infra capacity** (`10`) | Total student enrollment **or** annual capital expenditure | `≥ 10,000` students or `≥ ₹15 Cr/yr` capex = **10**; `4,000–9,999` or `₹5–14.9 Cr/yr` = **6**; below both = **2** | NIRF PDF / university facts page |

### Readiness — 30 points
*Measures how quickly the campus can launch an AI/DS track or CoE.*

| Feature | What it measures | Scoring | Public source |
| --- | --- | --- | --- |
| **AI/DS track & labs** (`10`) | Dedicated AI/ML/DS school/degree + specialized labs | Dedicated degree/school + labs = **10**; CSE with AI/DS specialization = **6**; standard CS/IT only = **2** | University program & lab pages |
| **Industry MoUs & T&P** (`8`) | Active T&P cell and publicly listed industry/tech MoUs | Active T&P + `≥ 3` MoUs = **8**; T&P + `1–2` MoUs = **5**; basic only = **2**; unverified = **0 (`NA`)** | Placements / MoU / press-release pages |
| **Digital transparency** (`7`) | 4 online artifacts: fee sheet, syllabus PDF, placement report, LMS/portal | All 4 = **7**; 2–3 = **4**; 0–1 = **1**; unverified = **0 (`NA`)** | Official university website |
| **Years established** (`5`) | Operational maturity past initial build-out | `≥ 10 yrs` (`≤ 2016`) = **5**; `5–9 yrs` (`2017–2021`) = **3**; `< 5 yrs` = **1** | UGC private-universities list / About page |

## Why the Top 5 Are at the Top

*Updated after verifying the original top 5 against primary NIRF PDFs and official university pages (latest verified academic year used consistently). `nirfindia.org` returned HTTP 403 directly, so LPU's NIRF 2025 Engineering PDF and Amity's NIRF 2025 Engineering PDF are marked `unverified`. **Sharda University** (rank 18, score 67) is flagged in [universities.csv](universities.csv) as an existing Reducate relationship (user-flagged).*

| Rank | University | Need (40) | Ability (30) | Readiness (30) | Total | Completeness |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 | **Shoolini University** (Solan, HP) | 36 | 26 | 23 | **85** | `10/11` |
| 2 | **Lovely Professional University** (Phagwara, PB) | 25 | 30 | 23 | **78** | `10/11` |
| 3 | **Chandigarh University** (Mohali, PB) | 27 | 30 | 20 | **77** | `10/11` |
| 4 | **GLA University** (Mathura, UP) | 35 | 30 | 11 | **76** | `9/11` |
| 5 | **KL University** (Vaddeswaram, AP)* | 35 | 30 | 11 | **76** | `9/11` |
| 6 | **Amity University Noida** (Noida, UP) | 31 | 30 | 15 | **76** | `9/11` |

1. **Shoolini University (`85`, `#1`):** Verified NIRF 2025 Engineering PDF ([Engineering.pdf](https://shooliniuniversity.com/media/pdf/Engineering.pdf)) shows `34.8%` placed (`85/244`, 2023-24) and `₹4.00 LPA` median (`₹3.79–4.00L` across 3 years), keeping `placement_gap = 15`. Paired with Tier-3 location (`5`), no embedded coding-degree competitor (`10`), NAAC A+ ([news page](https://shooliniuniversity.com/news/shoolini-earns-prestigious-naac-a-accreditation)), dedicated AI/DS school (`10`), and 3 verified partners (`8`).
2. **Lovely Professional University (`78`, `#2`):** Ability `30/30` and Readiness `23/30`, with both **Kalvium** ([b-tech-cse-ai-software-product](https://www.lpu.in/programmes/engineering/b-tech-cse-ai-software-product)) and **Futurense** ([b-tech-cse-artificial-intelligence-and-data-engineering](https://www.lpu.in/programmes/engineering/b-tech-cse-artificial-intelligence-and-data-engineering)) confirmed live (`whitespace = 0`). NIRF 2025 Engineering PDF is `unverified` directly (`nirfindia.org` 403), so its placement score was left unchanged (`10`).
3. **Chandigarh University (`77`, `#3`):** Re-scored from `83` to `77` (`placement_gap: 10 → 4`) after reading the verified NIRF 2025 Engineering PDF ([nirf-2025-engineering.pdf](https://www.cuchd.in/nirf/img/nirf-2025-engineering.pdf)): 2023-24 UG4 placed `2,319/2,933 (79.1%)` with `₹8.00 LPA` median (`> ₹6.5L` and `> 75%`). Direct IBM/SAS tracks confirmed ([IBM](https://www.cuchd.in/ibm/be-cse-artificial-intelligence-and-machine-learning.php), [SAS](https://www.cuchd.in/engineering/be-cse-ai-ds-collaboration-with-sas.php)).
4. **GLA University (`76`, `#4`):** Re-scored from `81` to `76` (`placement_gap: 15 → 10`) using the latest verified year in [engg-output-2025.pdf](https://www.gla.ac.in/public/frontend/mathura/pdf/nirf/engg-output-2025.pdf): 2023-24 UG4 placed `723/1,200 (60.3%)` with `₹6.00 LPA` median (prior dip: `36.1%` in 2022-23, `18.5%` in 2021-22). `mou_tnp` and `transparency` remain `NA`.
5. **KL University (`76`, `#5`, tie on total, higher Need than Amity):** *Promoted into the top 5 on the `total → need` tie-break (`35` vs Amity's `31`); not yet audited with direct PDF URLs.* **Amity University Noida (`76`, `#6`):** Re-scored from `81` to `76` (`placement_gap: 15 → 10`) from the verified NIRF 2024 Engineering PDF ([NIRF_ENGINEERING.pdf](https://auup.amity.edu/pdf/nirf2024/NIRF_ENGINEERING.pdf)): 2022-23 UG4 placed `1,198/1,401 (85.5%)` with `₹6.37 LPA` median (NIRF 2025 PDF `unverified`).

### Caveat on `data_completeness`
Shoolini (`85`), CU (`83`), and LPU (`78`) benefited from verified `mou_tnp` points (`10/11` completeness), whereas GLA (`81`), Amity (`81`), KL (`76`), and MUJ (`74`) were scored `0` on `mou_tnp` (`9/11` completeness). Filling `mou_tnp` and `transparency` evenly across all 25 rows is the first Week-One priority before final outreach ranking.
