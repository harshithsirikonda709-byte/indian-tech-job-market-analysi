"""Automated tests for cleaning pipeline, data loading, KPIs, filters, and all 7 dashboard sections."""

from __future__ import annotations

import csv
import gc
import json
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.clean_data import REPORT_JSON_PATH, run_cleaning_pipeline
from src.config import BASE_DIR, CLEANED_DATASET_PATH, DASHBOARD_SECTIONS, RAW_DATASET_PATH
from src.data_loader import (
    apply_filters,
    compute_kpis,
    explode_skills,
    load_business_insights,
    load_chart_html,
    load_dataset,
    load_file_bytes,
    prepare_download_csv,
)
from src.phase8_analysis import INSIGHTS_JSON_PATH, INSIGHTS_MD_PATH


class TestCleaningAndDashboard(unittest.TestCase):
    """Verify permanent data cleaning invariants, loader priority, KPIs, and Streamlit UI."""

    @classmethod
    def setUpClass(cls) -> None:
        with open(RAW_DATASET_PATH, newline="", encoding="utf-8") as f:
            cls.raw_row_count = sum(1 for _ in csv.DictReader(f))
        cls.df, cls.status = load_dataset.__wrapped__()
        cls.report = json.loads(REPORT_JSON_PATH.read_text(encoding="utf-8"))

    def test_raw_csv_preserved_and_cleaned_dataset_prioritized(self) -> None:
        self.assertEqual(self.raw_row_count, 23201)
        self.assertTrue(CLEANED_DATASET_PATH.exists())
        self.assertTrue(self.status.is_cleaned_dataset)
        self.assertFalse(self.status.cleaned_dataset_missing)
        self.assertEqual(self.status.source_name, "final_dataset.csv")
        self.assertEqual(len(self.df), 21123)

    def test_duplicate_job_urls_handled_without_dropping_null_urls(self) -> None:
        non_null_urls = self.df["job_url"].dropna()
        self.assertEqual(int(non_null_urls.duplicated().sum()), 0)
        # All 53 valid listings with missing job_url must be preserved
        self.assertEqual(int(self.df["job_url"].isna().sum()), 53)
        self.assertEqual(self.report["duplicate_rows_removed"], 2078)

    def test_placeholders_converted_to_nulls(self) -> None:
        for col in [
            "company_name",
            "experience_raw",
            "salary_raw",
            "skills_required",
            "job_description",
            "posted_date_raw",
        ]:
            vals = self.df[col].dropna().astype(str).str.strip().str.lower()
            self.assertFalse(vals.isin(["not available", "not disclosed", "none", ""]).any())

    def test_experience_cleaning_invariants(self) -> None:
        ten_fifteen = self.df[self.df["experience_raw"] == "10-15 Yrs"]
        self.assertGreater(len(ten_fifteen), 0)
        self.assertTrue((ten_fifteen["exp_min_clean"] == 10.0).all())
        self.assertTrue((ten_fifteen["exp_max_clean"] == 15.0).all())
        self.assertTrue((ten_fifteen["experience_tier_clean"] == "Lead/Architect (9+ Yrs)").all())
        self.assertFalse(ten_fifteen["is_fresher_friendly"].any())

        # Corrupted date '13 Jun' and internship durations should be nullified
        jun13 = self.df[self.df["experience_raw"] == "13 Jun"]
        self.assertTrue(jun13["exp_min_clean"].isna().all())
        self.assertTrue((jun13["experience_tier_clean"] == "Unknown / Unparsed").all())

        # Single-year entries should not have bogus max=8.0
        zero_yr = self.df[self.df["experience_raw"] == "0 Yrs"]
        self.assertTrue((zero_yr["exp_max_clean"] == 0.0).all())

        # No row has min > max
        valid_exp = self.df["exp_min_clean"].notna() & self.df["exp_max_clean"].notna()
        self.assertTrue((self.df.loc[valid_exp, "exp_min_clean"] <= self.df.loc[valid_exp, "exp_max_clean"]).all())

    def test_salary_normalization_and_exclusions(self) -> None:
        kpis = compute_kpis(self.df)
        self.assertEqual(kpis["disclosed_count"], 2208)

        # Unpaid and 0 PA must be excluded from salary calculations
        unpaid = self.df[self.df["salary_raw"] == "Unpaid"]
        self.assertGreater(len(unpaid), 0)
        self.assertFalse(unpaid["has_valid_salary"].any())
        self.assertTrue(unpaid["salary_clean_lpa"].isna().all())

        zero_pa = self.df[self.df["salary_raw"] == "0 PA"]
        self.assertFalse(zero_pa["has_valid_salary"].any())

        # Mixed unit '50,000-15 Lacs PA' -> 0.5 to 15.0 -> 7.75 LPA
        mixed = self.df[self.df["salary_raw"] == "50,000-15 Lacs PA"]
        self.assertTrue((mixed["salary_min_lpa"] == 0.5).all())
        self.assertTrue((mixed["salary_max_lpa"] == 15.0).all())
        self.assertTrue((mixed["salary_midpoint_lpa"] == 7.75).all())

        # Monthly stipend '20,000/month' -> 2.40 LPA
        monthly = self.df[self.df["salary_raw"] == "20,000/month"]
        self.assertTrue((monthly["salary_midpoint_lpa"] == 2.4).all())

        valid_sal = self.df.loc[self.df["has_valid_salary"], "salary_clean_lpa"]
        self.assertTrue((valid_sal > 0).all())
        self.assertAlmostEqual(kpis["median_salary"], float(valid_sal.median()), places=4)
        self.assertAlmostEqual(kpis["mean_salary"], float(valid_sal.mean()), places=4)

    def test_city_normalization(self) -> None:
        self.assertFalse(self.df["city_clean"].str.contains(r"\(", regex=True).any())
        self.assertFalse(self.df["city_clean"].str.startswith("Temp. Wfh").any())
        self.assertNotIn("Ahemdabad", self.df["city_clean"].unique())
        self.assertNotIn("Mumbai Suburban", self.df["city_clean"].unique())

    def test_filters_and_csv_export(self) -> None:
        filtered = apply_filters(
            df=self.df,
            selected_cities=["Bangalore"],
            selected_categories=["Data Scientist"],
            selected_exp_tiers=[],
            exp_range=(0.0, 25.0),
            salary_disclosure_mode="Disclosed Salaries Only",
            selected_salary_tiers=[],
            salary_range=(10.0, 30.0),
            full_salary_bounds=(0.6, 87.5),
            selected_work_modes=[],
        )
        self.assertGreater(len(filtered), 0)
        self.assertTrue((filtered["city_clean"] == "Bangalore").all())
        self.assertTrue((filtered["role_category"] == "Data Scientist").all())
        self.assertTrue(filtered["has_valid_salary"].all())
        self.assertTrue((filtered["salary_clean_lpa"] >= 10.0).all())
        self.assertTrue((filtered["salary_clean_lpa"] <= 30.0).all())

        csv_bytes = prepare_download_csv(filtered)
        self.assertIn(b"job_id,job_title", csv_bytes)

    def test_skills_explosion_excludes_missing(self) -> None:
        exp = explode_skills(self.df)
        self.assertFalse(exp.empty)
        lower_skills = exp["skill_display"].str.lower()
        self.assertFalse(lower_skills.isin(["not available", "not disclosed", ""]).any())
        # Python job count must match Phase 8 business_insights.json (unique jobs = 3,740)
        py_count = int((exp["skill_norm"] == "python").sum())
        insights = load_business_insights()
        json_py_count = insights["skills_analysis"]["top_20_skills"][0]["job_mentions"]
        self.assertEqual(py_count, 3740)
        self.assertEqual(py_count, json_py_count)

    def test_pipeline_idempotent_rerun(self) -> None:
        _, metrics = run_cleaning_pipeline()
        self.assertEqual(metrics.original_record_count, 23201)
        self.assertEqual(metrics.final_record_count, 21123)
        gc.collect()

    def test_phase8_reports_and_charts_exist_and_match_dataset(self) -> None:
        self.assertTrue(INSIGHTS_JSON_PATH.exists())
        self.assertTrue(INSIGHTS_MD_PATH.exists())
        insights = load_business_insights()
        self.assertIsNotNone(insights)
        self.assertEqual(insights["dataset_summary"]["total_records"], 21123)
        self.assertEqual(insights["dataset_summary"]["valid_disclosed_salaries"], 2208)
        self.assertGreaterEqual(len(insights["key_business_findings"]), 10)
        self.assertEqual(len(insights["generated_charts"]), 10)
        for rel_chart in insights["generated_charts"]:
            self.assertTrue((BASE_DIR / rel_chart).exists(), f"Missing chart: {rel_chart}")
            chart_html = load_chart_html(rel_chart)
            self.assertIsNotNone(chart_html)
            self.assertIn("plotly", chart_html.lower())
        self.assertIsNotNone(load_file_bytes(INSIGHTS_MD_PATH))
        self.assertIsNotNone(load_file_bytes(INSIGHTS_JSON_PATH))

    def test_app_renders_all_sections_without_error(self) -> None:
        app_path = str(Path(__file__).resolve().parent.parent / "app.py")
        at = AppTest.from_file(app_path, default_timeout=45)
        at.run()
        self.assertFalse(at.exception, f"App raised exception on load: {at.exception}")
        self.assertEqual(len(DASHBOARD_SECTIONS), 7)
        self.assertEqual(len(at.tabs), 13)  # 7 main tabs + 6 sub-tabs inside Section 7

        # Verify all 7 section headings, Executive Summary, Career Recommendations, and report download buttons rendered
        markdown_blob = "\n".join(m.value for m in at.markdown)
        for heading in [
            "1. Overview",
            "2. Job Market Analysis",
            "3. Salary Intelligence",
            "4. Skills Intelligence",
            "5. Experience Analysis",
            "6. Location &amp; Company Analysis",
            "7. Business Insights",
            "Executive Summary",
            "Career Recommendations",
            "2025-06-10",
        ]:
            self.assertIn(heading, markdown_blob)
        dl_keys = {b.key for b in at.get("download_button")}
        self.assertIn("dl_insights_md", dl_keys)
        self.assertIn("dl_insights_json", dl_keys)
        self.assertIn("top_export_csv", dl_keys)

        at.multiselect(key="filter_cities").select("Bangalore").run()
        self.assertFalse(at.exception, f"App failed on city filter: {at.exception}")

        at.multiselect(key="filter_work_modes").select("Hybrid").run()
        self.assertFalse(at.exception, f"App failed on work mode filter: {at.exception}")

        at.multiselect(key="filter_categories").select("Data Scientist").run()
        self.assertFalse(at.exception, f"App failed on category filter: {at.exception}")

        at.multiselect(key="filter_exp_tiers").select("Mid (3-5 Yrs)").run()
        self.assertFalse(at.exception, f"App failed on experience tier filter: {at.exception}")

        at.radio(key="filter_sal_mode").set_value("Disclosed Salaries Only").run()
        self.assertFalse(at.exception, f"App failed on disclosed salary filter: {at.exception}")

        at.slider(key="filter_sal_range").set_value((10.0, 35.0)).run()
        self.assertFalse(at.exception, f"App failed on salary range slider: {at.exception}")

        # Verify Reset All Filters button clears active filters
        at.button[0].click().run()
        self.assertFalse(at.exception, f"App failed on Reset All Filters: {at.exception}")
        self.assertEqual(at.multiselect(key="filter_cities").value, [])
        self.assertEqual(at.multiselect(key="filter_categories").value, [])

        at.radio(key="filter_sal_mode").set_value("Undisclosed Only").run()
        self.assertFalse(at.exception, f"App failed on undisclosed salary filter: {at.exception}")

        at.radio(key="filter_sal_mode").set_value("Disclosed Salaries Only").run()
        at.multiselect(key="filter_sal_tiers").select("Undisclosed").run()
        self.assertFalse(at.exception, f"App failed on empty filter result: {at.exception}")
        del at
        gc.collect()


if __name__ == "__main__":
    unittest.main()
