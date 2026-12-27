"""Permanent, reproducible data-cleaning pipeline for Indian Tech Job Market Analytics.

Reads ``data/indian_tech_jobs_2026.csv`` without modifying it, applies validated
cleaning and deduplication transformations, saves ``data/final_dataset.csv``,
and writes a data-quality report to ``reports/data_quality_report.md`` and
``reports/data_quality_report.json``.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.config import BASE_DIR, CLEANED_DATASET_PATH, RAW_DATASET_PATH

REPORTS_DIR = BASE_DIR / "reports"
REPORT_MD_PATH = REPORTS_DIR / "data_quality_report.md"
REPORT_JSON_PATH = REPORTS_DIR / "data_quality_report.json"

PLACEHOLDER_VALUES = {
    "not available",
    "not disclosed",
    "none",
    "nan",
    "na",
    "n/a",
    "null",
    "",
}

TEXT_COLUMNS = [
    "job_title",
    "company_name",
    "location",
    "scraped_city",
    "role_category",
    "experience_raw",
    "salary_raw",
    "skills_required",
    "job_description",
    "posted_date_raw",
    "work_mode",
    "company_size_bucket",
    "job_url",
    "data_source",
    "scraped_at",
    "salary_tier",
    "experience_tier",
    "primary_city",
    "skill_domain",
]

CITY_CANONICAL_MAP = {
    "Mumbai Suburban": "Mumbai",
    "New Delhi": "Delhi",
    "Bengaluru": "Bangalore",
    "Gurugram": "Gurgaon",
    "Ahemdabad": "Ahmedabad",
}

EXP_RANGE_RE = re.compile(
    r"^\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*yrs?\s*$",
    re.IGNORECASE,
)
EXP_SINGLE_RE = re.compile(
    r"^\s*(\d+(?:\.\d+)?)\s*yrs?\s*$",
    re.IGNORECASE,
)


@dataclass
class CleaningMetrics:
    """Structured metrics captured during pipeline execution."""

    original_record_count: int
    final_record_count: int
    duplicate_url_rows_involved: int
    distinct_duplicate_urls: int
    duplicate_rows_removed: int
    null_job_url_rows_preserved: int
    placeholders_converted_to_null: dict[str, int]
    total_missing_values_before: dict[str, int]
    total_missing_values_after: dict[str, int]
    experience_two_digit_or_range_fixed: int
    experience_single_year_max_fixed: int
    experience_corrupted_or_unparsed_nullified: int
    experience_tier_reclassified: int
    salary_unpaid_excluded: int
    salary_zero_pa_excluded: int
    salary_monthly_annualized: int
    salary_mixed_unit_fixed: int
    salary_extreme_outlier_nullified: int
    salary_tier_reclassified: int
    valid_disclosed_salary_count_before: int
    valid_disclosed_salary_count_after: int
    undisclosed_salary_count_after: int
    city_unique_before: int
    city_unique_after: int


def _replace_placeholders_with_na(series: pd.Series) -> tuple[pd.Series, int]:
    """Strip text and convert placeholder tokens to proper pandas NA."""
    s = series.astype("string").str.strip()
    is_placeholder = s.notna() & s.str.lower().isin(PLACEHOLDER_VALUES)
    converted = int(is_placeholder.sum())
    cleaned = s.mask(is_placeholder | s.isna(), pd.NA)
    return cleaned, converted


def _parse_experience_row(raw: Any) -> tuple[float, float, str]:
    """Parse experience_raw into (min_yrs, max_yrs, category_flag)."""
    if pd.isna(raw):
        return np.nan, np.nan, "missing"
    txt = str(raw).strip()

    m_range = EXP_RANGE_RE.match(txt)
    if m_range:
        mn, mx = float(m_range.group(1)), float(m_range.group(2))
        if 0 <= mn <= mx <= 50:
            return mn, mx, "range"
        return np.nan, np.nan, "invalid_range"

    m_single = EXP_SINGLE_RE.match(txt)
    if m_single:
        val = float(m_single.group(1))
        if 0 <= val <= 50:
            return val, val, "single"
        return np.nan, np.nan, "invalid_single"

    # Internship durations ('3 months duration'), 'No fixed duration', Excel dates ('13 Jun', '02 Jun - 31 Jul')
    return np.nan, np.nan, "corrupted_or_duration"


def _derive_experience_tier(min_yrs: float, max_yrs: float) -> str:
    """Derive standardized experience tier from cleaned experience bounds."""
    if pd.isna(min_yrs):
        return "Unknown / Unparsed"
    if min_yrs == 0 and (pd.isna(max_yrs) or max_yrs == 0):
        return "Fresher"
    if min_yrs <= 2:
        return "Junior (0-2 Yrs)"
    if min_yrs <= 5:
        return "Mid (3-5 Yrs)"
    if min_yrs <= 8:
        return "Senior (6-8 Yrs)"
    return "Lead/Architect (9+ Yrs)"


def _parse_salary_token(token: str, default_unit: str | None = None) -> float | None:
    """Parse a single salary endpoint into Lakhs Per Annum (LPA)."""
    t = token.strip().replace(",", "")
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(cr|crore|crores|lac|lacs|lakh|lakhs)?$", t, re.I)
    if not m:
        return None
    val = float(m.group(1))
    unit = (m.group(2) or default_unit or "").lower()
    if unit.startswith("cr"):
        return round(val * 100.0, 2)
    if unit.startswith("lac") or unit.startswith("lakh"):
        return round(val, 2)
    # Bare rupee value (e.g., 50000, 90000) vs bare lacs value (e.g., 0 in 0-22 Lacs PA)
    if val >= 1000:
        return round(val / 100_000.0, 2)
    return round(val, 2)


def _parse_salary_row(raw: Any) -> tuple[bool, float, float, str]:
    """Parse salary_raw into (disclosed, min_lpa, max_lpa, parse_tag)."""
    if pd.isna(raw):
        return False, np.nan, np.nan, "undisclosed"
    txt = str(raw).strip()
    low = txt.lower()

    if low in PLACEHOLDER_VALUES or low == "unpaid":
        return False, np.nan, np.nan, "unpaid" if low == "unpaid" else "undisclosed"

    # Remove parenthetical variable pay note e.g. "(Including Variable: 10.0%)"
    core = re.sub(r"\(.*?\)", "", txt).strip()

    # Monthly stipend e.g. "20,000/month" -> annualized LPA
    m_month = re.match(r"^([\d,]+(?:\.\d+)?)\s*/\s*month$", core, re.I)
    if m_month:
        monthly = float(m_month.group(1).replace(",", ""))
        if monthly <= 0:
            return False, np.nan, np.nan, "zero"
        lpa = round((monthly * 12.0) / 100_000.0, 2)
        return True, lpa, lpa, "monthly"

    # Remove trailing "PA" and "and above"
    core_pa = re.sub(r"\band\s+above\b", "", core, flags=re.I)
    core_pa = re.sub(r"\bpa\b", "", core_pa, flags=re.I).strip()

    if "-" in core_pa:
        parts = [p.strip() for p in core_pa.split("-", 1)]
        right_unit_match = re.search(r"(cr|crore|crores|lac|lacs|lakh|lakhs)\s*$", parts[1], re.I)
        right_unit = right_unit_match.group(1) if right_unit_match else None
        mn = _parse_salary_token(parts[0], default_unit=None)
        mx = _parse_salary_token(parts[1], default_unit=right_unit)
        # If left part is bare < 1000 and right had unit, inherit unless left was bare rupees
        if mn is not None and right_unit and not re.search(r"(cr|lac|lakh)", parts[0], re.I):
            raw_left_num = float(re.sub(r"[^0-9.]", "", parts[0]) or 0)
            if raw_left_num < 1000:
                mn = _parse_salary_token(parts[0], default_unit=right_unit)
        if mn is None or mx is None or mx <= 0:
            return False, np.nan, np.nan, "zero"
        if mn > mx:
            mn, mx = mx, mn
        mid = (mn + mx) / 2.0
        if mid > 150.0:
            # Exclude obvious unit-typo extreme outliers (e.g., 9.5 Cr on 2-6 Yrs Business Analyst)
            return False, np.nan, np.nan, "extreme_outlier"
        tag = "mixed_unit" if (re.search(r"\d,\d", parts[0]) or "cr" in low) else "standard"
        return True, mn, mx, tag

    # Single salary value e.g. "0 PA", "50,000 PA", "6 Lacs PA", "9.5 Cr and above PA"
    val = _parse_salary_token(core_pa)
    if val is None or val <= 0:
        return False, np.nan, np.nan, "zero"
    if val > 150.0:
        return False, np.nan, np.nan, "extreme_outlier"
    return True, val, val, "single"


def _derive_salary_tier(midpoint: float, disclosed: bool) -> str:
    """Map disclosed midpoint LPA to standardized salary tiers."""
    if not disclosed or pd.isna(midpoint) or midpoint <= 0:
        return "Undisclosed"
    if midpoint < 3:
        return "Entry (<3 LPA)"
    if midpoint < 6:
        return "Junior (3-6 LPA)"
    if midpoint < 10:
        return "Mid (6-10 LPA)"
    if midpoint < 20:
        return "Senior (10-20 LPA)"
    return "Leadership (20+ LPA)"


def _normalize_city(series: pd.Series) -> pd.Series:
    """Normalize city names, locality parentheticals, and known prefixes/typos."""
    cleaned = (
        series.astype("string")
        .str.replace(r"\s*\(.*?\)\s*", "", regex=True)
        .str.replace(r"^Temp\.\s*Wfh\s*-\s*", "", regex=True)
        .str.strip()
        .replace(CITY_CANONICAL_MAP)
    )
    return cleaned


def run_cleaning_pipeline(
    raw_path: Path = RAW_DATASET_PATH,
    output_path: Path = CLEANED_DATASET_PATH,
    report_md_path: Path = REPORT_MD_PATH,
    report_json_path: Path = REPORT_JSON_PATH,
) -> tuple[pd.DataFrame, CleaningMetrics]:
    """Execute the full cleaning pipeline, validate invariants, and persist outputs."""
    raw_df = pd.read_csv(raw_path, low_memory=False)
    original_count = len(raw_df)

    missing_before = {col: int(raw_df[col].isna().sum()) for col in raw_df.columns}
    valid_sal_before = int(
        (raw_df["salary_disclosed"].fillna(False) & (pd.to_numeric(raw_df["salary_midpoint_lpa"], errors="coerce") > 0)).sum()
    )
    city_unique_before = int(raw_df["primary_city"].dropna().nunique())

    df = raw_df.copy()

    # 1. Convert placeholder strings to proper NA across text columns
    placeholders_converted: dict[str, int] = {}
    for col in TEXT_COLUMNS:
        if col in df.columns:
            df[col], count = _replace_placeholders_with_na(df[col])
            if count > 0:
                placeholders_converted[col] = count

    # 2. Investigate & carefully handle duplicate non-null job_url records
    non_null_mask = df["job_url"].notna()
    dup_mask = non_null_mask & df["job_url"].duplicated(keep=False)
    duplicate_url_rows_involved = int(dup_mask.sum())
    distinct_duplicate_urls = int(df.loc[dup_mask, "job_url"].nunique())
    null_url_count = int((~non_null_mask).sum())

    # Aggregate multi-scrape city & role metadata per job_url before deduplication
    agg_meta = (
        df.loc[non_null_mask]
        .groupby("job_url", sort=False)
        .agg(
            scraped_cities_all=("scraped_city", lambda s: ", ".join(sorted(set(s.dropna().astype(str))))),
            role_categories_all=("role_category", lambda s: ", ".join(sorted(set(s.dropna().astype(str))))),
            url_occurrence_count=("job_url", "size"),
        )
    )

    # Prefer the most complete row for each unique job_url
    df["_completeness"] = (
        df["skills_required"].notna().astype(int)
        + df["job_description"].notna().astype(int)
        + df["posted_date_raw"].notna().astype(int)
        + (pd.to_numeric(df["skills_count"], errors="coerce").fillna(0) > 0).astype(int)
    )
    non_null_df = (
        df.loc[non_null_mask]
        .sort_values(["_completeness", "job_id"], ascending=[False, True])
        .drop_duplicates(subset=["job_url"], keep="first")
        .merge(agg_meta, on="job_url", how="left")
    )
    null_df = df.loc[~non_null_mask].copy()
    null_df["scraped_cities_all"] = null_df["scraped_city"].astype("string")
    null_df["role_categories_all"] = null_df["role_category"].astype("string")
    null_df["url_occurrence_count"] = 1

    df = pd.concat([non_null_df, null_df], ignore_index=True).sort_values("job_id").reset_index(drop=True)
    df = df.drop(columns=["_completeness"])
    duplicate_rows_removed = original_count - len(df)

    # 3. Correct experience parsing issues & corrupted values
    old_exp_min = pd.to_numeric(df["experience_min_yrs"], errors="coerce")
    old_exp_max = pd.to_numeric(df["experience_max_yrs"], errors="coerce")
    old_exp_tier = df["experience_tier"].astype("string")

    parsed_exp = [_parse_experience_row(v) for v in df["experience_raw"]]
    new_exp_min = pd.Series([p[0] for p in parsed_exp], index=df.index, dtype="float64")
    new_exp_max = pd.Series([p[1] for p in parsed_exp], index=df.index, dtype="float64")
    exp_tags = pd.Series([p[2] for p in parsed_exp], index=df.index)

    range_changed = (exp_tags == "range") & (
        (new_exp_min != old_exp_min) | (new_exp_max != old_exp_max)
    )
    single_changed = (exp_tags == "single") & (
        (new_exp_min != old_exp_min) | (new_exp_max != old_exp_max)
    )
    corrupted_nullified = exp_tags.isin(["corrupted_or_duration", "invalid_range", "invalid_single"])

    df["experience_min_yrs"] = new_exp_min
    df["experience_max_yrs"] = new_exp_max
    df["experience_midpoint_yrs"] = (new_exp_min + new_exp_max) / 2.0
    df["experience_tier"] = [
        _derive_experience_tier(mn, mx) for mn, mx in zip(new_exp_min, new_exp_max)
    ]
    df["is_fresher_friendly"] = df["experience_min_yrs"].le(1.0).fillna(False)
    exp_tier_changed = int((df["experience_tier"].astype("string") != old_exp_tier).sum())

    # 4. Normalize salary disclosure flags, values, and tiers
    old_sal_tier = df["salary_tier"].astype("string")
    parsed_sal = [_parse_salary_row(v) for v in df["salary_raw"]]
    new_sal_disc = pd.Series([p[0] for p in parsed_sal], index=df.index, dtype="bool")
    new_sal_min = pd.Series([p[1] for p in parsed_sal], index=df.index, dtype="float64")
    new_sal_max = pd.Series([p[2] for p in parsed_sal], index=df.index, dtype="float64")
    sal_tags = pd.Series([p[3] for p in parsed_sal], index=df.index)

    df["salary_disclosed"] = new_sal_disc
    df["salary_min_lpa"] = new_sal_min
    df["salary_max_lpa"] = new_sal_max
    df["salary_midpoint_lpa"] = np.where(new_sal_disc, (new_sal_min + new_sal_max) / 2.0, np.nan)
    df["salary_tier"] = [
        _derive_salary_tier(mid, disc)
        for mid, disc in zip(df["salary_midpoint_lpa"], new_sal_disc)
    ]
    sal_tier_changed = int((df["salary_tier"].astype("string") != old_sal_tier).sum())

    # 5. Normalize city names and locality suffixes
    raw_city_basis = df["primary_city"].fillna(df["scraped_city"])
    df["city_clean"] = _normalize_city(raw_city_basis)

    # 6. Recompute skills_count consistently from non-null skills_required
    df["skills_count"] = (
        df["skills_required"]
        .fillna("")
        .astype(str)
        .apply(lambda txt: len([s.strip() for s in txt.split(",") if s.strip()]))
    )

    # 7. Validate all transformations strictly
    _validate_cleaned_dataframe(df)

    missing_after = {col: int(df[col].isna().sum()) for col in df.columns}
    metrics = CleaningMetrics(
        original_record_count=original_count,
        final_record_count=len(df),
        duplicate_url_rows_involved=duplicate_url_rows_involved,
        distinct_duplicate_urls=distinct_duplicate_urls,
        duplicate_rows_removed=duplicate_rows_removed,
        null_job_url_rows_preserved=null_url_count,
        placeholders_converted_to_null=placeholders_converted,
        total_missing_values_before=missing_before,
        total_missing_values_after=missing_after,
        experience_two_digit_or_range_fixed=int(range_changed.sum()),
        experience_single_year_max_fixed=int(single_changed.sum()),
        experience_corrupted_or_unparsed_nullified=int(corrupted_nullified.sum()),
        experience_tier_reclassified=exp_tier_changed,
        salary_unpaid_excluded=int((sal_tags == "unpaid").sum()),
        salary_zero_pa_excluded=int((sal_tags == "zero").sum()),
        salary_monthly_annualized=int((sal_tags == "monthly").sum()),
        salary_mixed_unit_fixed=int((sal_tags == "mixed_unit").sum()),
        salary_extreme_outlier_nullified=int((sal_tags == "extreme_outlier").sum()),
        salary_tier_reclassified=sal_tier_changed,
        valid_disclosed_salary_count_before=valid_sal_before,
        valid_disclosed_salary_count_after=int(df["salary_disclosed"].sum()),
        undisclosed_salary_count_after=int((~df["salary_disclosed"]).sum()),
        city_unique_before=city_unique_before,
        city_unique_after=int(df["city_clean"].dropna().nunique()),
    )

    # Persist cleaned dataset and reports
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    report_md_path.parent.mkdir(parents=True, exist_ok=True)
    report_md_path.write_text(_format_markdown_report(metrics), encoding="utf-8")
    report_json_path.write_text(json.dumps(asdict(metrics), indent=2), encoding="utf-8")

    return df, metrics


def _validate_cleaned_dataframe(df: pd.DataFrame) -> None:
    """Assert strict data-quality invariants on the cleaned dataset."""
    # No duplicate non-null job_url
    non_null_urls = df["job_url"].dropna()
    assert non_null_urls.duplicated().sum() == 0, "Duplicate non-null job_url found after cleaning."

    # No placeholder strings remaining in text columns
    for col in TEXT_COLUMNS:
        if col in df.columns:
            vals = df[col].dropna().astype(str).str.strip().str.lower()
            assert not vals.isin(PLACEHOLDER_VALUES).any(), f"Placeholder string remains in {col}."

    # Experience bounds integrity
    valid_exp = df["experience_min_yrs"].notna() & df["experience_max_yrs"].notna()
    assert (df.loc[valid_exp, "experience_min_yrs"] <= df.loc[valid_exp, "experience_max_yrs"]).all()
    assert (df.loc[valid_exp, "experience_max_yrs"] <= 50).all()

    # Salary disclosure & zero/undisclosed exclusion integrity
    disc = df["salary_disclosed"] == True  # noqa: E712
    assert df.loc[disc, "salary_midpoint_lpa"].notna().all()
    assert (df.loc[disc, "salary_midpoint_lpa"] > 0).all()
    assert (df.loc[disc, "salary_tier"] != "Undisclosed").all()
    assert df.loc[~disc, "salary_midpoint_lpa"].isna().all()
    assert (df.loc[~disc, "salary_tier"] == "Undisclosed").all()

    # City normalization check
    assert df["city_clean"].notna().all()
    assert not df["city_clean"].str.contains(r"\(", regex=True).any()


def _format_markdown_report(m: CleaningMetrics) -> str:
    """Generate a human-readable Markdown data-quality report."""
    lines = [
        "# Indian Tech Job Market — Data Quality Report",
        "",
        "## Record Counts & Deduplication",
        f"- **Original record count (`indian_tech_jobs_2026.csv`):** `{m.original_record_count:,}`",
        f"- **Final record count (`final_dataset.csv`):** `{m.final_record_count:,}`",
        f"- **Duplicate non-null `job_url` rows involved:** `{m.duplicate_url_rows_involved:,}` across `{m.distinct_duplicate_urls:,}` distinct URLs",
        f"- **Duplicate rows removed (completeness-prioritized):** `{m.duplicate_rows_removed:,}`",
        f"- **Null-`job_url` valid listings preserved:** `{m.null_job_url_rows_preserved:,}`",
        "",
        "## Experience Parsing Corrections",
        f"- **Two-digit / range bounds corrected from `experience_raw`:** `{m.experience_two_digit_or_range_fixed:,}`",
        f"- **Single-year `max` bounds corrected (removed bogus `8.0`):** `{m.experience_single_year_max_fixed:,}`",
        f"- **Corrupted date / internship duration / undisclosed bounds nullified:** `{m.experience_corrupted_or_unparsed_nullified:,}`",
        f"- **`experience_tier` labels reclassified:** `{m.experience_tier_reclassified:,}`",
        "",
        "## Salary Normalization & Exclusions",
        f"- **Valid disclosed salary count (before cleaning):** `{m.valid_disclosed_salary_count_before:,}`",
        f"- **Valid disclosed salary count (after cleaning):** `{m.valid_disclosed_salary_count_after:,}`",
        f"- **Undisclosed salary count (after cleaning, `NaN` in numeric LPA):** `{m.undisclosed_salary_count_after:,}`",
        f"- **`Unpaid` listings excluded from salary metrics:** `{m.salary_unpaid_excluded:,}`",
        f"- **`0 PA` listings excluded from salary metrics:** `{m.salary_zero_pa_excluded:,}`",
        f"- **Monthly stipends annualized (`× 12`):** `{m.salary_monthly_annualized:,}`",
        f"- **Mixed-unit / Crore ranges re-parsed accurately:** `{m.salary_mixed_unit_fixed:,}`",
        f"- **Extreme unit-typo outlier (`>150 LPA`) excluded:** `{m.salary_extreme_outlier_nullified:,}`",
        f"- **`salary_tier` labels reclassified:** `{m.salary_tier_reclassified:,}`",
        "",
        "## City Normalization",
        f"- **Unique raw `primary_city` values:** `{m.city_unique_before:,}`",
        f"- **Unique normalized `city_clean` values:** `{m.city_unique_after:,}`",
        "",
        "## Placeholder Strings Converted to Proper Missing Values (`NA`)",
    ]
    for col, cnt in m.placeholders_converted_to_null.items():
        lines.append(f"- `{col}`: `{cnt:,}`")

    lines.extend(["", "## Missing Values Summary (Final Dataset)"])
    for col, cnt in m.total_missing_values_after.items():
        if cnt > 0:
            lines.append(f"- `{col}`: `{cnt:,}`")

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    _, summary = run_cleaning_pipeline()
    print(json.dumps(asdict(summary), indent=2))
