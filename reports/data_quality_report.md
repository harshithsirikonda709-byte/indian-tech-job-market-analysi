# Indian Tech Job Market — Data Quality Report

## Record Counts & Deduplication
- **Original record count (`indian_tech_jobs_2026.csv`):** `23,201`
- **Final record count (`final_dataset.csv`):** `21,123`
- **Duplicate non-null `job_url` rows involved:** `3,401` across `1,323` distinct URLs
- **Duplicate rows removed (completeness-prioritized):** `2,078`
- **Null-`job_url` valid listings preserved:** `53`

## Experience Parsing Corrections
- **Two-digit / range bounds corrected from `experience_raw`:** `1,065`
- **Single-year `max` bounds corrected (removed bogus `8.0`):** `45`
- **Corrupted date / internship duration / undisclosed bounds nullified:** `405`
- **`experience_tier` labels reclassified:** `2,422`

## Salary Normalization & Exclusions
- **Valid disclosed salary count (before cleaning):** `2,766`
- **Valid disclosed salary count (after cleaning):** `2,208`
- **Undisclosed salary count (after cleaning, `NaN` in numeric LPA):** `18,915`
- **`Unpaid` listings excluded from salary metrics:** `271`
- **`0 PA` listings excluded from salary metrics:** `2`
- **Monthly stipends annualized (`× 12`):** `39`
- **Mixed-unit / Crore ranges re-parsed accurately:** `45`
- **Extreme unit-typo outlier (`>150 LPA`) excluded:** `1`
- **`salary_tier` labels reclassified:** `1,065`

## City Normalization
- **Unique raw `primary_city` values:** `198`
- **Unique normalized `city_clean` values:** `40`

## Placeholder Strings Converted to Proper Missing Values (`NA`)
- `company_name`: `1`
- `experience_raw`: `7`
- `salary_raw`: `20,433`
- `skills_required`: `547`
- `job_description`: `404`
- `posted_date_raw`: `49`

## Missing Values Summary (Final Dataset)
- `company_name`: `1`
- `experience_raw`: `7`
- `experience_min_yrs`: `412`
- `experience_max_yrs`: `412`
- `salary_raw`: `18,641`
- `salary_min_lpa`: `18,915`
- `salary_max_lpa`: `18,915`
- `skills_required`: `487`
- `job_description`: `364`
- `posted_date_raw`: `49`
- `job_url`: `53`
- `salary_midpoint_lpa`: `18,915`
- `experience_midpoint_yrs`: `412`
