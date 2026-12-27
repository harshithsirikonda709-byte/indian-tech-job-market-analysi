"""Dataset discovery, safe loading, data hygiene, filtering, and KPI helpers."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st

from src.config import (
    BASE_DIR,
    CLEANED_DATASET_PATH,
    INSIGHTS_JSON_PATH,
    RAW_DATASET_PATH,
)

PLACEHOLDER_STRINGS = {"not available", "not disclosed", "none", "nan", "na", "n/a", ""}


@dataclass
class DatasetStatus:
    """Metadata describing which dataset file was loaded and data-quality notes."""

    source_path: Path
    source_name: str
    is_cleaned_dataset: bool
    cleaned_dataset_missing: bool
    total_raw_rows: int
    total_columns: int
    missing_cleaned_notes: list[str] = field(default_factory=list)
    hygiene_applied: list[str] = field(default_factory=list)


def _unique_skills_for_job(txt: str) -> list[str]:
    """Extract unique skill tokens per job listing (case-insensitive, order-preserving)."""
    seen: set[str] = set()
    out: list[str] = []
    for raw in txt.split(","):
        tok = raw.strip()
        low = tok.lower()
        if tok and low not in seen and low not in PLACEHOLDER_STRINGS:
            seen.add(low)
            out.append(tok)
    return out


def _clean_text_series(series: pd.Series) -> pd.Series:
    """Replace placeholder strings with pandas NA while preserving valid text."""
    s = series.astype("string").str.strip()
    mask = s.isna() | s.str.lower().isin(PLACEHOLDER_STRINGS)
    return s.mask(mask, pd.NA)


def _derive_experience_tier(min_yrs: float, max_yrs: float, is_valid: bool) -> str:
    """Map numeric experience bounds to standardized experience tiers."""
    if not is_valid or pd.isna(min_yrs):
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


def _derive_salary_tier(midpoint: float, is_valid_salary: bool) -> str:
    """Map valid midpoint salary (LPA) to standardized salary tiers."""
    if not is_valid_salary or pd.isna(midpoint) or midpoint <= 0:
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


def inspect_dataset_source() -> tuple[Path, bool, bool]:
    """Determine which CSV dataset is available on disk."""
    if CLEANED_DATASET_PATH.exists() and CLEANED_DATASET_PATH.stat().st_size > 0:
        return CLEANED_DATASET_PATH, True, False
    if RAW_DATASET_PATH.exists() and RAW_DATASET_PATH.stat().st_size > 0:
        return RAW_DATASET_PATH, False, True
    raise FileNotFoundError(
        f"Neither {CLEANED_DATASET_PATH} nor {RAW_DATASET_PATH} was found."
    )


@st.cache_data(show_spinner="Loading Indian Tech Job Market dataset...")
def load_dataset() -> tuple[pd.DataFrame, DatasetStatus]:
    """Load the cleaned dataset if available, otherwise load and sanitize raw CSV."""
    source_path, is_cleaned, cleaned_missing = inspect_dataset_source()
    df = pd.read_csv(source_path, low_memory=False)
    raw_rows, raw_cols = df.shape

    hygiene_notes: list[str] = []
    missing_cleaned_notes: list[str] = []

    if cleaned_missing:
        missing_cleaned_notes = [
            "`data/final_dataset.csv` was not found in the workspace.",
            "Loaded fallback source `data/indian_tech_jobs_2026.csv` without fabricating records.",
            "Recommended cleaning pipeline for `final_dataset.csv`: fix 2-digit `experience_raw` parsing (e.g., `10-15 Yrs` mapped as `0-0`), remove/flag Excel-corrupted dates (e.g., `13 Jun`), deduplicate overlapping `job_url` rows, standardize `primary_city` locality suffixes, and convert `'Not Available'`/`'Not Disclosed'` placeholders to true nulls.",
        ]

    # Normalize key string columns safely if present
    for col in [
        "job_title",
        "company_name",
        "location",
        "scraped_city",
        "role_category",
        "experience_raw",
        "salary_raw",
        "skills_required",
        "posted_date_raw",
        "work_mode",
        "company_size_bucket",
        "primary_city",
        "skill_domain",
    ]:
        if col in df.columns:
            df[col] = _clean_text_series(df[col])

    # City standardization (use pre-cleaned column when available)
    if is_cleaned and "city_clean" in df.columns:
        df["city_clean"] = _clean_text_series(df["city_clean"])
    elif "primary_city" in df.columns:
        df["city_clean"] = (
            df["primary_city"]
            .fillna(df["scraped_city"] if "scraped_city" in df.columns else pd.NA)
            .astype("string")
            .str.replace(r"\s*\(.*?\)\s*", "", regex=True)
            .str.replace(r"^Temp\.\s*Wfh\s*-\s*", "", regex=True)
            .str.strip()
            .replace({"Mumbai Suburban": "Mumbai", "New Delhi": "Delhi", "Ahemdabad": "Ahmedabad"})
        )
        hygiene_notes.append("Normalized locality suffixes in `primary_city` into `city_clean`.")
    elif "scraped_city" in df.columns:
        df["city_clean"] = df["scraped_city"]

    # Numeric coercion for core numeric fields
    for num_col in [
        "company_rating",
        "experience_min_yrs",
        "experience_max_yrs",
        "experience_midpoint_yrs",
        "salary_min_lpa",
        "salary_max_lpa",
        "salary_midpoint_lpa",
        "skills_count",
        "days_since_posted",
    ]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    # Experience fields: trust pre-cleaned dataset directly when available
    if is_cleaned and {"experience_min_yrs", "experience_max_yrs", "experience_tier"}.issubset(df.columns):
        df["exp_min_clean"] = df["experience_min_yrs"]
        df["exp_max_clean"] = df["experience_max_yrs"]
        df["exp_midpoint_yrs"] = (
            df["experience_midpoint_yrs"]
            if "experience_midpoint_yrs" in df.columns
            else (df["exp_min_clean"] + df["exp_max_clean"]) / 2.0
        )
        df["experience_tier_clean"] = df["experience_tier"].fillna("Unknown / Unparsed")
    elif {"experience_raw", "experience_min_yrs", "experience_max_yrs"}.issubset(df.columns):
        exp_min = df["experience_min_yrs"].copy()
        exp_max = df["experience_max_yrs"].copy()

        # Case 1: '10-15 Yrs' misparsed as 0.0 - 0.0
        zero_zero_mask = (exp_min == 0) & (exp_max == 0) & df["experience_raw"].notna()
        extracted = df.loc[zero_zero_mask, "experience_raw"].str.extract(
            r"^\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*(?:yrs?|years?)\s*$",
            flags=re.IGNORECASE,
        )
        valid_extract = extracted[0].notna() & extracted[1].notna()
        if valid_extract.any():
            idx_fix = extracted.index[valid_extract]
            exp_min.loc[idx_fix] = pd.to_numeric(extracted.loc[valid_extract, 0], errors="coerce")
            exp_max.loc[idx_fix] = pd.to_numeric(extracted.loc[valid_extract, 1], errors="coerce")
            hygiene_notes.append(
                f"Recovered {int(valid_extract.sum()):,} `experience_min_yrs`/`experience_max_yrs` pairs directly from `experience_raw`."
            )

        # Case 2: Corrupted Excel dates or inverted bounds (min > max)
        invalid_exp_mask = exp_min.isna() | exp_max.isna() | (exp_min > exp_max) | (exp_min < 0) | (exp_max > 50)
        corrupted_count = int((exp_min > exp_max).sum())
        exp_min = exp_min.mask(invalid_exp_mask, np.nan)
        exp_max = exp_max.mask(invalid_exp_mask, np.nan)
        if corrupted_count > 0:
            hygiene_notes.append(
                f"Nullified {corrupted_count:,} corrupted experience records where `min > max` (e.g., Excel date strings)."
            )

        df["exp_min_clean"] = exp_min
        df["exp_max_clean"] = exp_max
        df["exp_midpoint_yrs"] = (exp_min + exp_max) / 2.0
        df["experience_tier_clean"] = [
            _derive_experience_tier(mn, mx, not inv)
            for mn, mx, inv in zip(exp_min, exp_max, invalid_exp_mask)
        ]
    elif "experience_tier" in df.columns:
        df["experience_tier_clean"] = df["experience_tier"].fillna("Unknown / Unparsed")
        df["exp_min_clean"] = df.get("experience_min_yrs", np.nan)
        df["exp_max_clean"] = df.get("experience_max_yrs", np.nan)
        df["exp_midpoint_yrs"] = (df["exp_min_clean"] + df["exp_max_clean"]) / 2.0

    # Salary validation: strictly exclude undisclosed and <= 0 LPA salaries from salary calculations
    if "salary_disclosed" in df.columns:
        disclosed_flag = df["salary_disclosed"].fillna(False).astype(bool)
    else:
        disclosed_flag = pd.Series(False, index=df.index)

    if "salary_midpoint_lpa" in df.columns:
        sal_mid = df["salary_midpoint_lpa"]
    elif {"salary_min_lpa", "salary_max_lpa"}.issubset(df.columns):
        sal_mid = (df["salary_min_lpa"] + df["salary_max_lpa"]) / 2.0
    else:
        sal_mid = pd.Series(np.nan, index=df.index)

    valid_salary_mask = disclosed_flag & sal_mid.notna() & (sal_mid > 0)
    df["has_valid_salary"] = valid_salary_mask
    df["salary_clean_lpa"] = np.where(valid_salary_mask, sal_mid, np.nan)
    df["salary_min_clean_lpa"] = np.where(
        valid_salary_mask & df.get("salary_min_lpa", pd.Series(np.nan, index=df.index)).notna(),
        df.get("salary_min_lpa", np.nan),
        np.nan,
    )
    df["salary_max_clean_lpa"] = np.where(
        valid_salary_mask & df.get("salary_max_lpa", pd.Series(np.nan, index=df.index)).notna(),
        df.get("salary_max_lpa", np.nan),
        np.nan,
    )
    df["salary_tier_clean"] = [
        _derive_salary_tier(val, ok) for val, ok in zip(df["salary_clean_lpa"], valid_salary_mask)
    ]
    hygiene_notes.append(
        f"Excluded {int((~valid_salary_mask).sum()):,} undisclosed/0-PA listings from all numeric salary metrics."
    )

    # Skills list helper (deduplicated per job so counts reflect unique job postings)
    if "skills_required" in df.columns:
        df["skills_list"] = (
            df["skills_required"]
            .fillna("")
            .astype(str)
            .apply(_unique_skills_for_job)
        )
        df["parsed_skills_count"] = df["skills_list"].apply(len)
    else:
        df["skills_list"] = [[] for _ in range(len(df))]
        df["parsed_skills_count"] = 0

    status = DatasetStatus(
        source_path=source_path,
        source_name=source_path.name,
        is_cleaned_dataset=is_cleaned,
        cleaned_dataset_missing=cleaned_missing,
        total_raw_rows=raw_rows,
        total_columns=raw_cols,
        missing_cleaned_notes=missing_cleaned_notes,
        hygiene_applied=hygiene_notes,
    )
    return df, status


def apply_filters(
    df: pd.DataFrame,
    selected_cities: list[str],
    selected_categories: list[str],
    selected_exp_tiers: list[str],
    exp_range: tuple[float, float],
    salary_disclosure_mode: str,
    selected_salary_tiers: list[str],
    salary_range: tuple[float, float],
    full_salary_bounds: tuple[float, float],
    selected_work_modes: list[str] | None = None,
) -> pd.DataFrame:
    """Filter the job dataset dynamically without mutating cached source data."""
    mask = pd.Series(True, index=df.index)

    if selected_cities and "city_clean" in df.columns:
        mask &= df["city_clean"].isin(selected_cities)

    if selected_categories and "role_category" in df.columns:
        mask &= df["role_category"].isin(selected_categories)

    if selected_exp_tiers and "experience_tier_clean" in df.columns:
        mask &= df["experience_tier_clean"].isin(selected_exp_tiers)

    if "exp_min_clean" in df.columns:
        e_low, e_high = exp_range
        # Keep rows whose experience range overlaps or min falls within bounds; preserve NaN only when full range selected
        exp_non_null = df["exp_min_clean"].notna()
        in_exp_bounds = (df["exp_min_clean"] >= e_low) & (df["exp_min_clean"] <= e_high)
        if e_low > 0 or e_high < float(df["exp_min_clean"].max(skipna=True) or 25.0):
            mask &= exp_non_null & in_exp_bounds

    if selected_work_modes and "work_mode" in df.columns:
        mask &= df["work_mode"].isin(selected_work_modes)

    if selected_salary_tiers and "salary_tier_clean" in df.columns:
        mask &= df["salary_tier_clean"].isin(selected_salary_tiers)

    # Salary disclosure & numeric range filter
    if salary_disclosure_mode == "Disclosed Salaries Only":
        mask &= df["has_valid_salary"]
    elif salary_disclosure_mode == "Undisclosed Only":
        mask &= ~df["has_valid_salary"]

    s_low, s_high = salary_range
    full_low, full_high = full_salary_bounds
    salary_slider_moved = (abs(s_low - full_low) > 1e-6) or (abs(s_high - full_high) > 1e-6)
    if salary_slider_moved and salary_disclosure_mode != "Undisclosed Only":
        mask &= (
            df["has_valid_salary"]
            & (df["salary_clean_lpa"] >= s_low)
            & (df["salary_clean_lpa"] <= s_high)
        )

    return df.loc[mask].copy()


def compute_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute real KPI metrics from the filtered dataframe."""
    total_jobs = len(df)
    unique_companies = int(df["company_name"].dropna().nunique()) if "company_name" in df.columns else 0
    unique_cities = int(df["city_clean"].dropna().nunique()) if "city_clean" in df.columns else 0

    sal_df = df.loc[df["has_valid_salary"], "salary_clean_lpa"].dropna()
    disclosed_count = int(len(sal_df))
    disclosure_pct = (disclosed_count / total_jobs * 100.0) if total_jobs > 0 else 0.0
    median_salary = float(sal_df.median()) if disclosed_count > 0 else None
    mean_salary = float(sal_df.mean()) if disclosed_count > 0 else None
    p90_salary = float(np.percentile(sal_df, 90)) if disclosed_count > 0 else None

    avg_exp = (
        float(df["exp_midpoint_yrs"].dropna().mean())
        if "exp_midpoint_yrs" in df.columns and df["exp_midpoint_yrs"].notna().any()
        else None
    )
    avg_rating = (
        float(df["company_rating"].dropna().mean())
        if "company_rating" in df.columns and df["company_rating"].notna().any()
        else None
    )
    remote_hybrid_pct = (
        float(df["work_mode"].isin(["Remote", "Hybrid"]).mean() * 100.0)
        if total_jobs > 0 and "work_mode" in df.columns
        else 0.0
    )

    return {
        "total_jobs": total_jobs,
        "unique_companies": unique_companies,
        "unique_cities": unique_cities,
        "disclosed_count": disclosed_count,
        "disclosure_pct": disclosure_pct,
        "median_salary": median_salary,
        "mean_salary": mean_salary,
        "p90_salary": p90_salary,
        "avg_exp": avg_exp,
        "avg_rating": avg_rating,
        "remote_hybrid_pct": remote_hybrid_pct,
    }


def explode_skills(df: pd.DataFrame, normalize_case: bool = True) -> pd.DataFrame:
    """Return one row per (job, skill) excluding missing/placeholder skill entries."""
    if df.empty or "skills_list" not in df.columns:
        return pd.DataFrame(columns=["job_id", "skill", "role_category", "salary_clean_lpa", "has_valid_salary"])

    cols = [
        c
        for c in [
            "job_id",
            "role_category",
            "city_clean",
            "salary_clean_lpa",
            "has_valid_salary",
            "experience_tier_clean",
            "skills_list",
        ]
        if c in df.columns
    ]
    exploded = df[cols].explode("skills_list").rename(columns={"skills_list": "skill"})
    skills_clean = exploded["skill"].astype(str).str.strip()
    valid_mask = exploded["skill"].notna() & (skills_clean != "")
    exploded = exploded.loc[valid_mask].copy()
    if normalize_case:
        raw_tokens = skills_clean.loc[valid_mask].tolist()
        norm_tokens = [tok.lower() for tok in raw_tokens]
        pair_counts = Counter(zip(norm_tokens, raw_tokens))
        best_display: dict[str, tuple[int, str]] = {}
        for (norm, raw), cnt in pair_counts.items():
            prev = best_display.get(norm)
            if prev is None or cnt > prev[0]:
                best_display[norm] = (cnt, raw)
        exploded["skill_norm"] = norm_tokens
        exploded["skill_display"] = [best_display[n][1] for n in norm_tokens]
    else:
        exploded["skill_display"] = skills_clean.loc[valid_mask]
    return exploded


def prepare_download_csv(df: pd.DataFrame) -> bytes:
    """Serialize filtered dataframe cleanly for CSV download without helper list objects."""
    drop_cols = [c for c in ["skills_list"] if c in df.columns]
    export_df = df.drop(columns=drop_cols)
    return export_df.to_csv(index=False, chunksize=5000).encode("utf-8")


@st.cache_data(show_spinner=False)
def load_business_insights(json_path: Path = INSIGHTS_JSON_PATH) -> dict[str, Any] | None:
    """Load Phase 8 business insights JSON report if available."""
    if not json_path.exists():
        return None
    return json.loads(json_path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def load_file_bytes(file_path: Path) -> bytes | None:
    """Read a report file safely as UTF-8 bytes for download buttons."""
    if not file_path.exists():
        return None
    return file_path.read_bytes()


@st.cache_data(show_spinner=False)
def load_chart_html(relative_path: str) -> str | None:
    """Load a generated Plotly HTML chart file safely from the workspace."""
    target = (BASE_DIR / relative_path).resolve()
    if not target.exists():
        return None
    return target.read_text(encoding="utf-8")
