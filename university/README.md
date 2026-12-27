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

| Rank | University | Need (40) | Ability (30) | Readiness (30) | Total | Completeness |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 | **Shoolini University** (Solan, HP) | 36 | 26 | 23 | **85** | `10/11` |
| 2 | **Chandigarh University** (Mohali, PB) | 33 | 30 | 20 | **83** | `10/11` |
| 3 | **GLA University** (Mathura, UP) | 40 | 30 | 11 | **81** | `9/11` |
| 4 | **Amity University Noida** (Noida, UP) | 36 | 30 | 15 | **81** | `9/11` |
| 5 | **Lovely Professional University** (Phagwara, PB) | 25 | 30 | 23 | **78** | `10/11` |

1. **Shoolini University (`85`, `#1`):** Highest combined balance of urgent **Need (`36/40`)** and verified **Readiness (`23/30`)**. Tier-3 location (`Solan`, `5/5`), low NIRF engineering median (`₹3.84–4.00 LPA` → `15/15`), no embedded coding-degree competitor (`10/10`), **NAAC A+**, `₹2.50–3.00L/yr` tuition, a dedicated *Yogananda School of AI, Computers & DS* (`10/10`), and 3 verified industry partners (`AWS/Algo8/AADDOO` → `8/8`).
2. **Chandigarh University (`83`, `#2`):** Perfect **Ability to buy (`30/30`)** — NAAC A+ (`3.28`), NIRF `#31` Engineering, `30,000+` students, `₹3.30L/yr` CSE tuition — paired with **zero embedded coding-bootcamp competitors** (`IBM/SAS` direct only → `10/10` whitespace), dedicated AI/DS tracks (`10/10`), and strong scale (`33/40` Need).
3. **GLA University (`81`, `#3`):** The **only university with a perfect Need score (`40/40`)** — Tier-3 (`Mathura`, `5/5`), `58–65%` NIRF placement rate (`15/15` top-down), `24,000+` students / `2,700+` engineering intake (`10/10`), and no embedded competitor (`10/10`) — plus perfect **Ability (`30/30`)** (NAAC A+ `3.46`, `₹2.08–2.45L/yr` tuition). Notably, GLA hits `81` **even with `mou_tnp = NA` (`0/8`)**; verifying its MoUs would likely push it to `#1`.
4. **Amity University Noida (`81`, `#4`):** Perfect **Ability (`30/30`)** (NAAC A+, NIRF `#37`, `43,000+` students, `₹3.10–4.30L/yr` tuition) and high **Need (`36/40`)** driven by a `45–55%` NIRF placement rate (`15/15`), massive scale (`10/10`), and no embedded competitor (`10/10`). Only loses points on Tier-1 NCR location (`1/5`) and unverified `mou_tnp`/`transparency` (`NA`).
5. **Lovely Professional University (`78`, `#5`):** Perfect **Ability (`30/30`)** (NAAC A++ `3.68`, NIRF `#48`, `35,000+` students, `₹2.40–2.80L/yr`), Tier-3 location (`5/5`), and top verified **Readiness (`23/30`)** with 4+ tech MoUs (`Microsoft/Quantiphi/Xebia/Paytm`). **Crucial caveat for outreach:** LPU scores `0/10` on partner whitespace because it already hosts **both Kalvium and Futurense** — so on a *pure net-new whitespace* basis, **#6 KL University (`76`, `9/11`, zero embedded competitors)** is a stronger direct target than LPU.

### Caveat on `data_completeness`
Shoolini (`85`), CU (`83`), and LPU (`78`) benefited from verified `mou_tnp` points (`10/11` completeness), whereas GLA (`81`), Amity (`81`), KL (`76`), and MUJ (`74`) were scored `0` on `mou_tnp` (`9/11` completeness). Filling `mou_tnp` and `transparency` evenly across all 25 rows is the first Week-One priority before final outreach ranking.
