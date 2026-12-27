# Indian Tech Job Market — Phase 8 Business Insights & Data Interpretation

## Executive Dataset Scope & Methodology
- **Source Dataset:** `data/final_dataset.csv` (`21,123` deduplicated job records × `37` columns)
- **Standardized Cities:** `40`
- **Valid Disclosed Salary Sample:** `2,208` (`10.45%`); `18,915` undisclosed / unpaid / zero-PA listings are excluded from all salary statistics.
- **Analytical Guardrails:** Correlation metrics do not establish causation; city and company compensation comparisons are restricted to groups with sufficient sample size (`n ≥ 10` for cities, `n ≥ 5` for employers); scraper sampling limits (e.g., Hyderabad) are explicitly noted.

---

## 1. Job Demand Analysis
- **Total Unique Postings:** `21,123` across `13,128` unique titles.
- **Role Concentration:** Top 3 categories (`Data Scientist`, `Data Analyst`, `Business Analyst`) account for `67.69%` of demand (Role HHI = `0.1967`).
- **Posting Freshness:** `6,048` roles (`28.63%`) were posted within the last 7 days.

### Job Category Distribution
| Role Category | Job Count | Share (%) |
|---|---:|---:|
| Data Scientist | 5,726 | 27.11% |
| Data Analyst | 4,451 | 21.07% |
| Business Analyst | 4,122 | 19.51% |
| Machine Learning Engineer | 3,605 | 17.07% |
| Data Engineer | 1,700 | 8.05% |
| Python Developer | 1,519 | 7.19% |

### Top 10 Most Demanded Exact Job Titles
| Rank | Job Title | Job Count | Share (%) |
|---:|---|---:|---:|
| 1 | Business Analyst | 754 | 3.57% |
| 2 | Data Engineer | 724 | 3.43% |
| 3 | Data Scientist | 440 | 2.08% |
| 4 | Data Analyst | 364 | 1.72% |
| 5 | Senior Data Engineer | 204 | 0.97% |
| 6 | Python Developer | 203 | 0.96% |
| 7 | Senior Data Scientist | 156 | 0.74% |
| 8 | Machine Learning Engineer | 130 | 0.62% |
| 9 | Senior Business Analyst | 113 | 0.53% |
| 10 | Azure Data Engineer | 109 | 0.52% |

---

## 2. Salary Analysis (Valid Disclosed Salaries Only)
- **Sample Size:** `n = 2,208` (`10.45%` disclosure rate); `18,915` undisclosed listings excluded.
- **Overall Distribution:** Mean = `₹15.06 LPA`, Median = `₹13.5 LPA`, Std Dev = `₹10.79 LPA`, IQR = `₹6.25–₹22.5 LPA`, P90 = `₹27.5 LPA`, Range = `₹0.5–₹87.5 LPA`.
- **Outliers:** `23` listings (`1.04%` of disclosed) exceed the upper IQR fence (`₹46.88 LPA`), pulling the mean above the median.
- **Salary vs. Experience Correlation (`n = 2,143`):** Pearson `r = 0.6482`, Spearman `rho = 0.6828` (positive association, not direct single-factor causation).

### Compensation by Job Role Category
| Role Category | Disclosed `n` | Median (LPA) | Mean (LPA) | Q25–Q75 (LPA) | P90 (LPA) |
|---|---:|---:|---:|---:|---:|
| Data Scientist | 612 | ₹17.5 | ₹18.58 | ₹10.5–₹24.5 | ₹32.5 |
| Data Engineer | 175 | ₹17.5 | ₹17.46 | ₹10.75–₹22.5 | ₹28.1 |
| Python Developer | 196 | ₹15.0 | ₹15.86 | ₹9.88–₹21.31 | ₹25.88 |
| Machine Learning Engineer | 366 | ₹13.38 | ₹16.3 | ₹5.5–₹22.5 | ₹32.5 |
| Business Analyst | 373 | ₹12.0 | ₹13.68 | ₹7.0–₹20.0 | ₹25.5 |
| Data Analyst | 486 | ₹6.5 | ₹9.57 | ₹3.75–₹13.5 | ₹21.5 |

---

## 3. Technical Skills Analysis
- **Coverage:** `20,636` listings contain non-null skills (`487` missing); `10,633` distinct normalized skill tokens.
- **Programming Languages (`6,595` jobs / `31.96%`):** Python (3,740), SQL (2,571), Javascript (803), C++ (438), Java (423), SCALA (393), R (63), Typescript (39)
- **AI / ML Skills (`5,060` jobs / `24.52%`):** Machine learning (3,121), Artificial Intelligence (1,944), natural language processing (769), ai (691), Generative Ai (458), deep learning (456), LLM (307), Tensorflow (264), Computer vision (259), Pytorch (142)
- **Data Science & BI Skills (`6,739` jobs / `32.66%`):** Data analysis (3,510), power bi (1,024), Data modeling (971), data science (866), data analytics (729), Business intelligence (625), Excel (541), data visualization (372), Tableau (315), numpy (151)
- **Web Development Skills (`1,738` jobs / `8.42%`):** Javascript (803), HTML (384), Django (315), css (294), Angular (125), Web development (123), Flask (82), react (77), Node.Js (57), Typescript (39)

### Top 20 Skills & Top 15 Co-occurring Pairs
| Rank | Skill | Mentions | Share of Skilled Jobs (%) |
|---:|---|---:|---:|
| 1 | Python | 3,740 | 18.12% |
| 2 | Data analysis | 3,510 | 17.01% |
| 3 | Machine learning | 3,121 | 15.12% |
| 4 | SQL | 2,571 | 12.46% |
| 5 | Analytical | 2,242 | 10.86% |
| 6 | Business analysis | 2,192 | 10.62% |
| 7 | Artificial Intelligence | 1,944 | 9.42% |
| 8 | Automation | 1,877 | 9.1% |
| 9 | Computer science | 1,541 | 7.47% |
| 10 | Project management | 1,482 | 7.18% |
| 11 | Analytics | 1,470 | 7.12% |
| 12 | Data | 1,377 | 6.67% |
| 13 | Agile | 1,263 | 6.12% |
| 14 | Business Analyst | 1,102 | 5.34% |
| 15 | power bi | 1,024 | 4.96% |
| 16 | Data modeling | 971 | 4.71% |
| 17 | Data quality | 954 | 4.62% |
| 18 | Data Engineering | 919 | 4.45% |
| 19 | Coding | 913 | 4.42% |
| 20 | GCP | 888 | 4.3% |

| Rank | Co-occurring Skill Pair | Co-occurrences | Share (%) |
|---:|---|---:|---:|
| 1 | Machine learning + Python | 1,051 | 5.09% |
| 2 | Python + SQL | 973 | 4.72% |
| 3 | Artificial Intelligence + Machine learning | 843 | 4.09% |
| 4 | Analytical + Data analysis | 706 | 3.42% |
| 5 | Artificial Intelligence + Python | 647 | 3.14% |
| 6 | Business analysis + Project management | 587 | 2.84% |
| 7 | Machine learning + natural language processing | 559 | 2.71% |
| 8 | data science + Machine learning | 532 | 2.58% |
| 9 | Computer science + Machine learning | 522 | 2.53% |
| 10 | Data analysis + Python | 502 | 2.43% |
| 11 | Data + Python | 499 | 2.42% |
| 12 | natural language processing + Python | 463 | 2.24% |
| 13 | Data Engineering + Python | 452 | 2.19% |
| 14 | Data analysis + Machine learning | 440 | 2.13% |
| 15 | Business analysis + Data analysis | 431 | 2.09% |

---

## 4. Experience Analysis
- **Fresher-Friendly (`min ≤ 1 Yr`):** `3,109` jobs (`14.72%`), whereas strict `0–0 Yrs` Fresher listings total `34` (`0.16%`).
- **Unparsed / Corrupted / Duration-Only Bounds:** `412` listings (`Unknown / Unparsed`).

| Experience Tier | Job Count | Share (%) | Disclosed Salary `n` | Median Salary (LPA) | Mean Salary (LPA) |
|---|---:|---:|---:|---:|---:|
| Fresher | 34 | 0.16% | 18 | ₹3.25 | ₹3.35 |
| Junior (0-2 Yrs) | 5,780 | 27.36% | 490 | ₹4.5 | ₹6.15 |
| Mid (3-5 Yrs) | 8,915 | 42.21% | 883 | ₹13.5 | ₹14.54 |
| Senior (6-8 Yrs) | 4,254 | 20.14% | 591 | ₹20.25 | ₹20.9 |
| Lead/Architect (9+ Yrs) | 1,728 | 8.18% | 161 | ₹26.25 | ₹29.12 |
| Unknown / Unparsed | 412 | 1.95% | 65 | ₹2.25 | ₹4.7 |

---

## 5. City & Work Mode Analysis
- **Geographic Concentration:** Top 5 cities hold `61.47%` and top 10 hold `97.34%` across `40` standardized cities.
- **Work Mode Split:** Remote + Hybrid = `4,084` (`19.33%`); On-site = `17,039` (`80.67%`).
- **Sampling Caveat:** Hyderabad has 436 clean listings because the original scraper queried fewer Hyderabad pages (`scraped_city == 'Hyderabad'` had only 80 raw rows), so Hyderabad volume reflects scraping coverage rather than true market rank.

| City | Job Count | Share (%) | Top Role | Remote/Hybrid (%) | Disclosed `n` | Median (LPA) |
|---|---:|---:|---|---:|---:|---:|
| Mumbai | 3,171 | 15.01% | Data Scientist | 7.95% | 331 | ₹12.5 |
| Bangalore | 2,820 | 13.35% | Data Scientist | 9.72% | 237 | ₹16.5 |
| Noida | 2,500 | 11.84% | Data Scientist | 9.44% | 270 | ₹10.0 |
| Pune | 2,300 | 10.89% | Data Scientist | 19.48% | 290 | ₹18.12 |
| Gurgaon | 2,194 | 10.39% | Data Scientist | 7.93% | 194 | ₹13.25 |
| Chennai | 2,135 | 10.11% | Data Scientist | 14.0% | 293 | ₹15.0 |
| Remote | 2,008 | 9.51% | Data Scientist | 100.0% | 106 | ₹15.0 |
| Kolkata | 1,492 | 7.06% | Data Analyst | 6.97% | 148 | ₹7.62 |
| Ahmedabad | 1,337 | 6.33% | Data Analyst | 3.44% | 140 | ₹6.5 |
| Delhi | 605 | 2.86% | Business Analyst | 8.6% | 68 | ₹11.5 |

### City-Wise Salary Benchmarks (All Cities with Disclosed `n ≥ 10`)
| Rank | City | Disclosed `n` | Median (LPA) | Mean (LPA) | Q25–Q75 (LPA) |
|---:|---|---:|---:|---:|---:|
| 1 | Hyderabad | 120 | ₹20.0 | ₹19.86 | ₹14.5–₹25.12 |
| 2 | Pune | 290 | ₹18.12 | ₹18.21 | ₹11.5–₹22.5 |
| 3 | Bangalore | 237 | ₹16.5 | ₹16.09 | ₹9.0–₹21.75 |
| 4 | Remote | 106 | ₹15.0 | ₹14.89 | ₹5.5–₹20.0 |
| 5 | Chennai | 293 | ₹15.0 | ₹16.2 | ₹8.0–₹22.5 |
| 6 | Gurgaon | 194 | ₹13.25 | ₹14.78 | ₹5.06–₹21.44 |
| 7 | Mumbai | 331 | ₹12.5 | ₹15.51 | ₹7.5–₹20.38 |
| 8 | Delhi | 68 | ₹11.5 | ₹13.6 | ₹5.09–₹20.19 |
| 9 | Noida | 270 | ₹10.0 | ₹13.11 | ₹4.62–₹20.0 |
| 10 | Kolkata | 148 | ₹7.62 | ₹10.88 | ₹4.0–₹17.12 |
| 11 | Ahmedabad | 140 | ₹6.5 | ₹8.56 | ₹4.19–₹10.06 |

---

## 6. Company Analysis
- **Employer Fragmentation:** `6,992` unique employers; top 10 capture `11.01%` and top 20 capture `15.08%` of demand.
- **Ratings:** Overall mean `3.59★` (median `3.6★`); rating vs. salary Pearson `r = -0.012` (negligible linear correlation).

### Top 15 Highest-Paying Employers (`n ≥ 5` Disclosed Salaries)
*Note: Some top-paying entries reflect confidential/recruitment-agency placeholders (e.g., `US MNC (analytics)`, `client of Kaizen`) and minor casing variants in employer strings.*
| Rank | Company | Disclosed `n` | Median (LPA) | Mean (LPA) | Total Jobs | Avg Rating |
|---:|---|---:|---:|---:|---:|---:|
| 1 | US MNC (Analytics) | 5 | ₹32.5 | ₹31.5 | 5 | 3.6★ |
| 2 | EXL | 9 | ₹32.5 | ₹29.06 | 22 | 3.6★ |
| 3 | KPI Partners | 9 | ₹30.0 | ₹30.81 | 13 | 3.6★ |
| 4 | Calsoft | 5 | ₹30.0 | ₹26.65 | 15 | 2.8★ |
| 5 | client of Kaizen | 12 | ₹29.38 | ₹22.38 | 12 | 3.6★ |
| 6 | Optum | 11 | ₹27.5 | ₹35.11 | 61 | 4.0★ |
| 7 | US MNC (analytics) | 38 | ₹27.5 | ₹28.39 | 38 | 3.6★ |
| 8 | Kiash Solutions LLP | 5 | ₹27.5 | ₹25.6 | 8 | 3.6★ |
| 9 | Sunovaa Tech | 5 | ₹26.25 | ₹24.6 | 5 | 3.6★ |
| 10 | IT Company | 6 | ₹25.62 | ₹22.25 | 14 | 3.6★ |
| 11 | Black and white Business Solutions | 6 | ₹25.5 | ₹26.79 | 12 | 3.6★ |
| 12 | India's Largest IT Service Provider | 6 | ₹25.0 | ₹25.0 | 6 | 3.6★ |
| 13 | Black and white Business Solution | 12 | ₹24.75 | ₹24.23 | 13 | 3.6★ |
| 14 | Epam Systems | 8 | ₹23.12 | ₹23.66 | 17 | 3.7★ |
| 15 | client of kaizen | 8 | ₹22.5 | ₹22.5 | 8 | 3.6★ |

---

## 7. Key Business Findings (Evidence-Based)

### Finding 1: Core Data Science & Analytics Roles Dominate Two-Thirds of Market Demand
- **Supporting Numbers:** Data Scientist (5,726; 27.11%), Data Analyst (4,451; 21.07%), and Business Analyst (4,122; 19.51%) account for 67.69% (14,299 / 21,123) of all tech job postings, compared to Machine Learning Engineer (3,605; 17.07%), Data Engineer (1,700; 8.05%), and Python Developer (1,519; 7.19%).
- **Why It Matters:** Employers are heavily indexing on analytical decision-making and predictive modeling talent over standalone Python software engineering.
- **Practical Interpretation:** Job seekers and training programs gain the widest funnel by pairing Python/SQL analytics fundamentals with domain business problem-solving.

### Finding 2: Severe Salary Non-Disclosure (89.55%) Requires Careful Compensation Benchmarking
- **Supporting Numbers:** Only 2,208 of 21,123 listings (10.45%) disclose valid paid compensation; 18,915 listings are undisclosed (including 271 'Unpaid' and 2 '0 PA' records excluded from salary stats).
- **Why It Matters:** Treating disclosed salaries as universal market truth introduces self-selection bias, as larger MNCs frequently omit pay bands while mid-sized firms or niche openings advertise ranges.
- **Practical Interpretation:** Use disclosed benchmarks (median ₹13.50 LPA, mean ₹15.06 LPA) alongside role/city context rather than assuming undisclosed enterprise roles pay identically.

### Finding 3: Right-Skewed Compensation Distribution Shows Senior & Leadership Premium
- **Supporting Numbers:** Across 2,208 valid disclosed jobs, mean salary (₹15.06 LPA) exceeds median (₹13.5 LPA), with IQR ₹6.25–₹22.5 LPA, P90 at ₹27.5 LPA, and 23 high-pay outliers above ₹46.88 LPA (max ₹87.5 LPA).
- **Why It Matters:** Arithmetic averages overstate typical mid-career compensation due to high-earning AI/Architecture leadership packages.
- **Practical Interpretation:** Compensation teams and candidates should anchor negotiations on role- and experience-specific medians and IQRs rather than headline averages.

### Finding 4: Data Scientists & Data Engineers Lead Median Pay; ML Roles Show Widest Upside Spread
- **Supporting Numbers:** Data Scientist (median ₹17.5 LPA, mean ₹18.58 LPA, n=612) and Data Engineer (median ₹17.5 LPA, mean ₹17.46 LPA, n=175) tie for highest median pay, ahead of Python Developer (₹15.0 LPA, n=196), Machine Learning Engineer (median ₹13.38 LPA, mean ₹16.3 LPA, Q25–Q75 ₹5.5–₹22.5 LPA, n=366), Business Analyst (₹12.0 LPA, n=373), and Data Analyst (₹6.5 LPA, n=486). Both Data Scientist and ML Engineer reach P90 = ₹32.5 LPA.
- **Why It Matters:** Production data science and data engineering command a ₹5.5–₹11.0 LPA median premium over Data Analyst roles, while ML roles span both junior stipends and top-decile AI packages.
- **Practical Interpretation:** Analysts seeking higher compensation gain the strongest leverage by adding data engineering pipelines or senior ML modeling capabilities.

### Finding 5: Experience Correlates Strongly with Pay — Without Implying Pure Tenure Causation
- **Supporting Numbers:** On 2,143 disclosed roles with valid experience bounds, Pearson r=0.6482 and Spearman rho=0.6828. Median pay climbs from ₹4.5 LPA (Junior 0-2 Yrs, n=490) to ₹13.5 LPA (Mid 3-5 Yrs, n=883), ₹20.25 LPA (Senior 6-8 Yrs, n=591), and ₹26.25 LPA (Lead/Architect 9+ Yrs, n=161).
- **Why It Matters:** Compensation rises more than 3× from junior to lead tiers, though higher pay also reflects scope, architecture ownership, and domain specialization rather than years alone.
- **Practical Interpretation:** Early-career professionals should prioritize high-leverage production projects over passive tenure to enter senior compensation bands sooner.

### Finding 6: Strict Zero-Experience Fresher Roles Are Scarce; Market Targets Mid-Career Talent
- **Supporting Numbers:** Only 34 listings (0.16%) strictly specify 0–0 Yrs, though 3,109 listings (14.72%) accept ≤1 Yr minimum experience. Mid-level (3-5 Yrs) leads at 8,915 jobs (42.21%), followed by Junior (0-2 Yrs) at 5,780.
- **Why It Matters:** Fresh graduates face intense competition because employers overwhelmingly seek plug-and-play contributors with 2–5 years of experience.
- **Practical Interpretation:** Entry-level candidates should target Junior (0-2 Yrs) and ≤1 Yr roles—especially Data Analyst and Python Developer tracks—backed by verifiable portfolio/internship artifacts.

### Finding 7: Python & SQL Form the Non-Negotiable Technical Core Across Roles
- **Supporting Numbers:** Among 20,636 jobs listing skills, Python appears in 3,740 (18.12%) and SQL in 2,571 (12.46%), with ('Python' + 'SQL') co-occurring in 973 jobs and ('Machine Learning' + 'Python') in 1,051 jobs.
- **Why It Matters:** Python and SQL serve as the universal connective layer across Data Science, ML Engineering, Data Engineering, and Analytics.
- **Practical Interpretation:** Every technical upskilling track should treat Python + SQL mastery as mandatory baseline before branching into cloud, BI, or deep learning stacks.

### Finding 8: AI/ML & GenAI Demand Surpasses Pure Web Development Within This Data/Tech Cohort
- **Supporting Numbers:** AI/ML skills appear in 5,060 skilled listings (24.52%)—including Machine Learning (3,121), Artificial Intelligence (1,944), NLP/Natural Language Processing (820 combined), Generative AI/Gen AI (553 combined), Deep Learning (456), and LLM (307)—versus 1,738 (8.42%) mentioning web dev tokens (JavaScript 803, HTML 384, Django 315, CSS 295).
- **Why It Matters:** Within data-centric Indian tech hiring, GenAI/NLP and production ML workflows have become mainstream employer requirements.
- **Practical Interpretation:** Engineers combining Python backend APIs (Django/Flask/FastAPI) with LLM/NLP integration bridge a high-demand intersection.

### Finding 9: Geographic Hiring Concentrates in Top Metro Hubs While Remote/Hybrid Accounts for Nearly 1 in 5 Jobs
- **Supporting Numbers:** The top 5 city buckets—Mumbai (3,171), Bangalore (2,820), Noida (2,500), Pune (2,300), and Gurgaon (2,194)—capture 61.47% of demand, and the top 10 capture 97.34%. Across work modes, On-site represents 17,039 (80.67%), while Remote (2,110) and Hybrid (1,974) total 4,084 (19.33%). Note: Hyderabad (436) reflects scraper page limits.
- **Why It Matters:** Return-to-office norms remain dominant (80.67% on-site), making metro presence a decisive advantage while still leaving ~4,084 flexible roles.
- **Practical Interpretation:** Candidates outside Tier-1 hubs should filter explicitly for the 2,110 Remote roles and NCR/Mumbai/Bangalore hybrid postings.

### Finding 10: Hyderabad, Pune & Bangalore Lead Disclosed Salary Benchmarks Over Tier-2 Hubs
- **Supporting Numbers:** Among cities with ≥10 disclosed salaries, Hyderabad posts median ₹20.0 LPA (mean ₹19.86 LPA, n=120), followed by Pune (median ₹18.12 LPA, n=290) and Bangalore (median ₹16.5 LPA, n=237), whereas Kolkata (median ₹7.62 LPA, n=148) and Ahmedabad (median ₹6.5 LPA, n=140) sit below half of Tier-1 benchmarks. Note: Hyderabad's higher disclosed share (120/436) reflects scraper coverage bias toward senior postings.
- **Why It Matters:** Substantial geographic pay dispersion persists across Indian tech hubs, driven by differences in GCC/product-company mix vs. regional services and analyst hiring.
- **Practical Interpretation:** Candidates and compensation teams should benchmark city-specific medians (accounting for sample size and disclosure mix) rather than relying on national averages.

### Finding 11: Highly Fragmented Employer Landscape Coexists with Large IT Consulting Anchors
- **Supporting Numbers:** 6,992 unique employers posted 21,123 jobs; the top 10 employers capture only 11.01% of demand (led by TCS: 502, Accenture: 434, EY: 331, 'Leading Client': 226, Capgemini: 167, Infosys: 167), while Small/Startup (<100) buckets account for 17,273 listings (81.77%). Some top-paying entries reflect anonymous recruiter labels (e.g., 'US MNC (analytics)', 'client of Kaizen') and casing variants.
- **Why It Matters:** Demand is broadly distributed across thousands of startups, GCCs, staffing agencies, and global consultancies rather than concentrated in a few employers.
- **Practical Interpretation:** Job search pipelines should look beyond top-10 IT giants to mid-market/GCC employers (>88% of demand) while accounting for confidential staffing listings.

### Finding 12: Company Ratings Show Near-Zero Linear Correlation with Disclosed Compensation
- **Supporting Numbers:** Employer ratings cluster tightly around mean 3.59★ (median 3.6★). Across 2,207 disclosed listings with ratings, Pearson r between rating and salary is -0.012.
- **Why It Matters:** Higher-rated workplaces do not automatically pay more, and high-paying employers do not necessarily carry higher employee ratings.
- **Practical Interpretation:** Candidates should evaluate culture/rating and compensation as independent decision axes rather than treating glassdoor/ambitionbox-style ratings as a salary proxy.

---

## 8. Generated Interactive Plotly Charts
- `reports/charts/01_role_demand_distribution.html`
- `reports/charts/02_top10_job_titles.html`
- `reports/charts/03_salary_distribution.html`
- `reports/charts/04_salary_by_role_category.html`
- `reports/charts/05_salary_vs_experience.html`
- `reports/charts/06_top20_skills_and_categories.html`
- `reports/charts/07_skill_cooccurrence_pairs.html`
- `reports/charts/08_experience_distribution_by_role.html`
- `reports/charts/09_city_demand_and_salary.html`
- `reports/charts/10_company_hiring_and_salary.html`
