# INDIAN TECH JOB MARKET ANALYTICS

Interactive Data Science analytics dashboard built with **Python**, **Streamlit**, **Pandas**, **NumPy**, and **Plotly**, featuring a dark navy and electric blue executive interface.

## Dataset & Cleaning Pipeline

- **Raw Dataset (Preserved Untouched):** `data/indian_tech_jobs_2026.csv` (`23,201` rows × `32` columns)
- **Cleaned Dataset (Prioritized by Dashboard):** `data/final_dataset.csv` (`21,123` rows × `37` columns)
- **Data Quality Reports:** `reports/data_quality_report.md` and `reports/data_quality_report.json`

### Re-running the Cleaning Pipeline

```powershell
.\.venv\Scripts\python.exe -m src.clean_data
```

The pipeline (`src/clean_data.py`):
1. Reads `data/indian_tech_jobs_2026.csv` without modifying it.
2. Converts placeholder strings (`"Not Available"`, `"Not Disclosed"`, `"Not disclosed"`, etc.) into proper missing values (`NA`).
3. Deduplicates `2,078` overlapping non-null `job_url` scrapes while prioritizing the most complete record, preserving multi-scrape `scraped_cities_all` / `role_categories_all`, and keeping all `53` valid null-`job_url` listings.
4. Corrects `1,065` two-digit/range experience rows (e.g., `10-15 Yrs`), fixes `45` single-year `max` bounds, and nullifies `405` corrupted date / internship duration / undisclosed bounds.
5. Normalizes salary disclosure flags, annualizes monthly stipends (`× 12`), fixes mixed-unit ranges (e.g., `50,000-15 Lacs PA`), excludes `Unpaid`, `0 PA`, and the single extreme unit-typo outlier (`9.5 Cr and above PA` on a `2-6 Yrs` role), and derives midpoint-consistent `salary_tier` labels.
6. Normalizes `city_clean` across locality parentheticals, prefixes (`Temp. Wfh -`), and typos (`Ahemdabad` → `Ahmedabad`).

## Dashboard Sections

1. **Overview** — Market pulse KPIs, role demand, work mode split, company size breakdown, posting age distribution, and filtered job preview table.
2. **Job Market Analysis** — Seniority mix, top 15 exact job titles, role × work mode demand matrix, and role-level skills intensity & company ratings.
3. **Salary Intelligence** — Strictly computed on valid disclosed salaries (`LPA`), featuring distribution histogram, box plots by role category, salary tier breakdown, experience-tier pay progression, and percentile summary table.
4. **Skills Intelligence** — Top requested skills, skill domain share, highest-paying skills (disclosed `n ≥ 10`), and skill × role frequency heatmap.
5. **Experience Analysis** — Experience tier demand, midpoint distribution, experience vs. disclosed salary scatter, role × experience matrix, and entry-level accessibility.
6. **Location & Company Analysis** — Top hiring hubs, highest-paying cities (disclosed `n ≥ 5`), city × role heatmap, top hiring companies, and company leaderboard.
7. **Business Insights** — Phase 8 executive summary (loaded from `reports/business_insights.json`), 10 embedded interactive Plotly charts from `reports/charts/`, 12 evidence-based findings, Career Recommendations, and downloadable Markdown/JSON insights reports.

## Project Structure

- `app.py` — Main Streamlit application and filter sidebar
- `src/clean_data.py` — Permanent data-cleaning & validation pipeline
- `src/phase8_analysis.py` — Phase 8 business intelligence & chart generation pipeline
- `src/config.py` — Paths, color palette, and ordered domain constants
- `src/data_loader.py` — Dataset/report loaders prioritizing `data/final_dataset.csv`, filtering, KPI calculations, and CSV export
- `src/styles.py` — Dark navy & blue CSS theme and KPI/header components
- `src/charts.py` — Reusable Plotly chart builders
- `src/sections.py` — Renderers for Sections 1–6
- `src/insights_section.py` — Renderer for Section 7 (`7. Business Insights`)
- `tests/test_dashboard.py` & `tests/test_phase8.py` — Automated unit & `AppTest` integration suite
- `requirements.txt` — Python dependencies

## Launch Command

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
