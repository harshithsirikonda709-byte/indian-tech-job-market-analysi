"""Automated verification tests for Phase 8 Business Insights & Charts."""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

from src.config import BASE_DIR, CLEANED_DATASET_PATH, RAW_DATASET_PATH
from src.phase8_analysis import INSIGHTS_JSON_PATH, INSIGHTS_MD_PATH


class TestPhase8Outputs(unittest.TestCase):
    """Verify Phase 8 artifacts, exact counts, findings structure, and Plotly charts."""

    def test_datasets_unmodified_and_counts_exact(self) -> None:
        with open(RAW_DATASET_PATH, newline="", encoding="utf-8") as f:
            raw_count = sum(1 for _ in csv.DictReader(f))
        with open(CLEANED_DATASET_PATH, newline="", encoding="utf-8") as f:
            clean_count = sum(1 for _ in csv.DictReader(f))
        self.assertEqual(raw_count, 23201)
        self.assertEqual(clean_count, 21123)

    def test_business_insights_json_and_markdown_complete(self) -> None:
        self.assertTrue(INSIGHTS_JSON_PATH.exists())
        self.assertTrue(INSIGHTS_MD_PATH.exists())

        data = json.loads(INSIGHTS_JSON_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["dataset_summary"]["total_records"], 21123)
        self.assertEqual(data["dataset_summary"]["total_columns"], 37)
        self.assertEqual(data["dataset_summary"]["standardized_cities"], 40)
        self.assertEqual(data["dataset_summary"]["valid_disclosed_salaries"], 2208)

        findings = data["key_business_findings"]
        self.assertGreaterEqual(len(findings), 10)
        for item in findings:
            self.assertTrue(item["title"])
            self.assertTrue(item["supporting_numbers"])
            self.assertTrue(item["why_it_matters"])
            self.assertTrue(item["practical_interpretation"])

        md_text = INSIGHTS_MD_PATH.read_text(encoding="utf-8")
        self.assertIn("21,123", md_text)
        self.assertIn("2,208", md_text)
        self.assertIn("Hyderabad", md_text)
        self.assertIn("Pune", md_text)

    def test_plotly_charts_generated(self) -> None:
        data = json.loads(INSIGHTS_JSON_PATH.read_text(encoding="utf-8"))
        charts = data["generated_charts"]
        self.assertEqual(len(charts), 10)
        for rel_path in charts:
            p = Path(BASE_DIR / rel_path)
            self.assertTrue(p.exists(), f"Missing chart: {rel_path}")
            content = p.read_text(encoding="utf-8")
            self.assertIn("plotly", content.lower())
            self.assertGreater(len(content), 5000)


if __name__ == "__main__":
    unittest.main()
