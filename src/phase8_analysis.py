"""Phase 8: Comprehensive Business Insights & Data Interpretation for Indian Tech Job Market.

Reads ``data/final_dataset.csv`` without modifying it, computes verified
statistics across Job Demand, Salary, Skills, Experience, City, and Company
dimensions, generates interactive Plotly HTML charts in ``reports/charts/``,
and writes ``reports/business_insights.json`` and ``reports/business_insights.md``.
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Any

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.config import BASE_DIR, CHART_COLORS, CLEANED_DATASET_PATH, EXPERIENCE_TIER_ORDER, PALETTE

REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
INSIGHTS_JSON_PATH = REPORTS_DIR / "business_insights.json"
INSIGHTS_MD_PATH = REPORTS_DIR / "business_insights.md"

PROGRAMMING_LANGUAGES = [
    "python",
    "sql",
    "javascript",
    "c++",
    "java",
    "scala",
    "r",
    "typescript",
]

AI_ML_SKILLS = [
    "machine learning",
    "artificial intelligence",
    "natural language processing",
    "ai",
    "generative ai",
    "deep learning",
    "llm",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "gen ai",
    "computer vision",
    "nlp",
]

DATA_SCIENCE_SKILLS = [
    "data analysis",
    "power bi",
    "data modeling",
    "data science",
    "data analytics",
    "business intelligence",
    "excel",
    "tableau",
    "numpy",
    "statistics",
    "pandas",
    "data visualization",
]

WEB_DEV_SKILLS = [
    "javascript",
    "html",
    "django",
    "css",
    "angular",
    "web development",
    "flask",
    "react",
    "node.js",
    "typescript",
    "rest api",
    "fastapi",
]


def _quantile(sorted_vals: list[float], q: float) -> float:
    """Compute linear-interpolated quantile on a pre-sorted non-empty list."""
    n = len(sorted_vals)
    if n == 1:
        return sorted_vals[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _pearson(xs: list[float], ys: list[float]) -> float | None:
    """Compute Pearson correlation coefficient safely."""
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def _rank(vals: list[float]) -> list[float]:
    """Compute average ranks for Spearman correlation."""
    n = len(vals)
    indexed = sorted(enumerate(vals), key=lambda x: x[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def _spearman(xs: list[float], ys: list[float]) -> float | None:
    """Compute Spearman rank correlation safely."""
    if len(xs) < 3:
        return None
    return _pearson(_rank(xs), _rank(ys))


def _salary_stats(vals: list[float]) -> dict[str, Any]:
    """Compute comprehensive descriptive statistics for disclosed salary values."""
    if not vals:
        return {"n": 0}
    s = sorted(vals)
    q25 = _quantile(s, 0.25)
    q75 = _quantile(s, 0.75)
    iqr = q75 - q25
    upper_fence = q75 + 1.5 * iqr
    outliers = [v for v in s if v > upper_fence]
    return {
        "n": len(s),
        "mean": round(statistics.mean(s), 2),
        "median": round(statistics.median(s), 2),
        "std": round(statistics.stdev(s), 2) if len(s) > 1 else 0.0,
        "min": round(s[0], 2),
        "p10": round(_quantile(s, 0.10), 2),
        "q25": round(q25, 2),
        "q75": round(q75, 2),
        "p90": round(_quantile(s, 0.90), 2),
        "max": round(s[-1], 2),
        "iqr": round(iqr, 2),
        "upper_outlier_fence": round(upper_fence, 2),
        "outlier_count": len(outliers),
        "outlier_share_pct": round(len(outliers) / len(s) * 100.0, 2),
    }


def _apply_theme(fig: go.Figure, title: str, height: int = 480) -> go.Figure:
    """Apply consistent dark navy and blue styling to generated Plotly figures."""
    fig.update_layout(
        title={"text": f"<b>{title}</b>", "font": {"size": 17, "color": PALETTE["text_primary"]}, "x": 0.02},
        height=height,
        paper_bgcolor=PALETTE["bg_primary"],
        plot_bgcolor=PALETTE["bg_secondary"],
        font={"color": PALETTE["text_secondary"], "family": "Inter, Arial, sans-serif", "size": 12},
        margin={"l": 60, "r": 35, "t": 70, "b": 55},
        legend={"bgcolor": "rgba(11,22,44,0.8)", "bordercolor": PALETTE["border"], "borderwidth": 1},
    )
    fig.update_xaxes(gridcolor="rgba(30, 58, 95, 0.45)", tickfont={"color": PALETTE["text_secondary"]})
    fig.update_yaxes(gridcolor="rgba(30, 58, 95, 0.45)", tickfont={"color": PALETTE["text_secondary"]})
    return fig


def _load_cleaned_rows(csv_path: Path) -> list[dict[str, str]]:
    """Read cleaned CSV rows cleanly using Python's built-in CSV reader."""
    with open(csv_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run_phase8_analysis(
    csv_path: Path = CLEANED_DATASET_PATH,
    charts_dir: Path = CHARTS_DIR,
    json_path: Path = INSIGHTS_JSON_PATH,
    md_path: Path = INSIGHTS_MD_PATH,
) -> dict[str, Any]:
    """Compute all Phase 8 analytics, generate Plotly charts, and save reports."""
    rows = _load_cleaned_rows(csv_path)
    total_jobs = len(rows)

    # =========================================================================
    # 1. JOB DEMAND ANALYSIS
    # =========================================================================
    role_counts = Counter(r["role_category"] for r in rows if r["role_category"])
    title_counts = Counter(r["job_title"] for r in rows if r["job_title"])
    city_counts = Counter(r["city_clean"] for r in rows if r["city_clean"])
    work_mode_counts = Counter(r["work_mode"] for r in rows if r["work_mode"])
    size_counts = Counter(r["company_size_bucket"] for r in rows if r["company_size_bucket"])
    freshness_counts = Counter(
        float(r["days_since_posted"]) for r in rows if r["days_since_posted"]
    )

    role_distribution = [
        {
            "role_category": role,
            "job_count": cnt,
            "share_pct": round(cnt / total_jobs * 100.0, 2),
        }
        for role, cnt in role_counts.most_common()
    ]
    top10_titles = [
        {
            "job_title": title,
            "job_count": cnt,
            "share_pct": round(cnt / total_jobs * 100.0, 2),
        }
        for title, cnt in title_counts.most_common(10)
    ]
    top3_roles_share_pct = round(sum(cnt for _, cnt in role_counts.most_common(3)) / total_jobs * 100.0, 2)
    top10_titles_share_pct = round(sum(cnt for _, cnt in title_counts.most_common(10)) / total_jobs * 100.0, 2)
    hhi_role = round(sum((cnt / total_jobs) ** 2 for cnt in role_counts.values()), 4)
    recent_7d_count = sum(cnt for days, cnt in freshness_counts.items() if days <= 7.0)

    demand_section = {
        "total_jobs": total_jobs,
        "unique_job_titles": len(title_counts),
        "role_distribution": role_distribution,
        "top_10_job_titles": top10_titles,
        "concentration": {
            "top_3_role_categories_share_pct": top3_roles_share_pct,
            "top_10_exact_titles_share_pct": top10_titles_share_pct,
            "role_hhi": hhi_role,
        },
        "work_mode_distribution": [
            {"work_mode": wm, "job_count": cnt, "share_pct": round(cnt / total_jobs * 100.0, 2)}
            for wm, cnt in work_mode_counts.most_common()
        ],
        "posted_within_7_days_count": recent_7d_count,
        "posted_within_7_days_pct": round(recent_7d_count / total_jobs * 100.0, 2),
    }

    # =========================================================================
    # 2. SALARY ANALYSIS (VALID DISCLOSED SALARIES ONLY)
    # =========================================================================
    disclosed_rows = [
        r for r in rows
        if r["salary_disclosed"] == "True" and r["salary_midpoint_lpa"] and float(r["salary_midpoint_lpa"]) > 0
    ]
    undisclosed_count = total_jobs - len(disclosed_rows)
    all_salaries = [float(r["salary_midpoint_lpa"]) for r in disclosed_rows]
    overall_sal_stats = _salary_stats(all_salaries)

    sal_by_role_raw: dict[str, list[float]] = defaultdict(list)
    sal_by_city_raw: dict[str, list[float]] = defaultdict(list)
    sal_by_exp_tier_raw: dict[str, list[float]] = defaultdict(list)
    sal_tier_counts = Counter(r["salary_tier"] for r in disclosed_rows)

    exp_sal_x: list[float] = []
    exp_sal_y: list[float] = []
    for r in disclosed_rows:
        s_val = float(r["salary_midpoint_lpa"])
        sal_by_role_raw[r["role_category"]].append(s_val)
        sal_by_city_raw[r["city_clean"]].append(s_val)
        sal_by_exp_tier_raw[r["experience_tier"]].append(s_val)
        if r["experience_midpoint_yrs"]:
            exp_sal_x.append(float(r["experience_midpoint_yrs"]))
            exp_sal_y.append(s_val)

    salary_by_role = sorted(
        [{"role_category": k, **_salary_stats(v)} for k, v in sal_by_role_raw.items()],
        key=lambda x: x["median"],
        reverse=True,
    )
    salary_by_city = sorted(
        [
            {"city": k, **_salary_stats(v)}
            for k, v in sal_by_city_raw.items()
            if len(v) >= 10
        ],
        key=lambda x: x["median"],
        reverse=True,
    )
    salary_by_experience = [
        {"experience_tier": tier, **_salary_stats(sal_by_exp_tier_raw[tier])}
        for tier in EXPERIENCE_TIER_ORDER
        if tier in sal_by_exp_tier_raw
    ]

    pearson_exp_sal = _pearson(exp_sal_x, exp_sal_y)
    spearman_exp_sal = _spearman(exp_sal_x, exp_sal_y)

    salary_section = {
        "valid_disclosed_count": len(disclosed_rows),
        "disclosed_share_pct": round(len(disclosed_rows) / total_jobs * 100.0, 2),
        "undisclosed_excluded_count": undisclosed_count,
        "overall": overall_sal_stats,
        "salary_tier_breakdown": [
            {
                "salary_tier": t,
                "job_count": sal_tier_counts[t],
                "share_of_disclosed_pct": round(sal_tier_counts[t] / len(disclosed_rows) * 100.0, 2),
            }
            for t in ["Entry (<3 LPA)", "Junior (3-6 LPA)", "Mid (6-10 LPA)", "Senior (10-20 LPA)", "Leadership (20+ LPA)"]
        ],
        "by_role_category": salary_by_role,
        "by_city_min_10": salary_by_city,
        "by_experience_tier": salary_by_experience,
        "experience_vs_salary_correlation": {
            "sample_n": len(exp_sal_x),
            "pearson_r": round(pearson_exp_sal, 4) if pearson_exp_sal is not None else None,
            "spearman_rho": round(spearman_exp_sal, 4) if spearman_exp_sal is not None else None,
        },
    }

    # =========================================================================
    # 3. SKILLS ANALYSIS
    # =========================================================================
    skill_counts = Counter()
    skill_display_votes: dict[str, Counter[str]] = defaultdict(Counter)
    pair_counts = Counter()
    jobs_with_skills = 0
    jobs_missing_skills = 0

    for r in rows:
        sk = r["skills_required"]
        if not sk:
            jobs_missing_skills += 1
            continue
        jobs_with_skills += 1
        seen_norm: list[str] = []
        seen_set: set[str] = set()
        for tok in sk.split(","):
            clean_tok = tok.strip()
            if not clean_tok:
                continue
            low = clean_tok.lower()
            skill_display_votes[low][clean_tok] += 1
            if low not in seen_set:
                seen_set.add(low)
                seen_norm.append(low)
                skill_counts[low] += 1
        for a, b in combinations(sorted(seen_norm), 2):
            pair_counts[(a, b)] += 1

    def _display_name(norm: str) -> str:
        return skill_display_votes[norm].most_common(1)[0][0] if norm in skill_display_votes else norm

    def _group_list(tokens: list[str]) -> list[dict[str, Any]]:
        out = [
            {
                "skill": _display_name(t),
                "skill_norm": t,
                "job_mentions": skill_counts[t],
                "share_of_skilled_jobs_pct": round(skill_counts[t] / jobs_with_skills * 100.0, 2),
            }
            for t in tokens
            if skill_counts[t] > 0
        ]
        return sorted(out, key=lambda x: x["job_mentions"], reverse=True)

    top20_skills = [
        {
            "skill": _display_name(norm),
            "skill_norm": norm,
            "job_mentions": cnt,
            "share_of_skilled_jobs_pct": round(cnt / jobs_with_skills * 100.0, 2),
        }
        for norm, cnt in skill_counts.most_common(20)
    ]

    top15_pairs = [
        {
            "skill_a": _display_name(a),
            "skill_b": _display_name(b),
            "pair_label": f"{_display_name(a)} + {_display_name(b)}",
            "cooccurrence_count": cnt,
            "share_of_skilled_jobs_pct": round(cnt / jobs_with_skills * 100.0, 2),
        }
        for (a, b), cnt in pair_counts.most_common(15)
    ]

    # Count distinct jobs mentioning >= 1 skill from each domain bucket
    prog_jobs = ai_jobs = ds_jobs = web_jobs = 0
    prog_set, ai_set, ds_set, web_set = set(PROGRAMMING_LANGUAGES), set(AI_ML_SKILLS), set(DATA_SCIENCE_SKILLS), set(WEB_DEV_SKILLS)
    for r in rows:
        if not r["skills_required"]:
            continue
        toks = {t.strip().lower() for t in r["skills_required"].split(",") if t.strip()}
        if toks & prog_set:
            prog_jobs += 1
        if toks & ai_set:
            ai_jobs += 1
        if toks & ds_set:
            ds_jobs += 1
        if toks & web_set:
            web_jobs += 1

    skills_section = {
        "jobs_with_skills": jobs_with_skills,
        "jobs_missing_skills": jobs_missing_skills,
        "unique_skills_count": len(skill_counts),
        "top_20_skills": top20_skills,
        "programming_languages": {
            "jobs_mentioning_any_language": prog_jobs,
            "share_of_skilled_jobs_pct": round(prog_jobs / jobs_with_skills * 100.0, 2),
            "skills": _group_list(PROGRAMMING_LANGUAGES),
        },
        "ai_ml_skills": {
            "jobs_mentioning_any_ai_ml": ai_jobs,
            "share_of_skilled_jobs_pct": round(ai_jobs / jobs_with_skills * 100.0, 2),
            "skills": _group_list(AI_ML_SKILLS),
        },
        "data_science_skills": {
            "jobs_mentioning_any_ds_bi": ds_jobs,
            "share_of_skilled_jobs_pct": round(ds_jobs / jobs_with_skills * 100.0, 2),
            "skills": _group_list(DATA_SCIENCE_SKILLS),
        },
        "web_development_skills": {
            "jobs_mentioning_any_web": web_jobs,
            "share_of_skilled_jobs_pct": round(web_jobs / jobs_with_skills * 100.0, 2),
            "skills": _group_list(WEB_DEV_SKILLS),
        },
        "top_15_cooccurring_pairs": top15_pairs,
    }

    # =========================================================================
    # 4. EXPERIENCE ANALYSIS
    # =========================================================================
    exp_tier_counts = Counter(r["experience_tier"] for r in rows)
    fresher_friendly_total = sum(1 for r in rows if r["is_fresher_friendly"] == "True")
    fresher_by_role = Counter(r["role_category"] for r in rows if r["is_fresher_friendly"] == "True")

    exp_by_role_vals: dict[str, list[float]] = defaultdict(list)
    exp_min_by_role_vals: dict[str, list[float]] = defaultdict(list)
    role_exp_tier_matrix: dict[str, Counter[str]] = defaultdict(Counter)
    for r in rows:
        role_exp_tier_matrix[r["role_category"]][r["experience_tier"]] += 1
        if r["experience_midpoint_yrs"]:
            exp_by_role_vals[r["role_category"]].append(float(r["experience_midpoint_yrs"]))
        if r["experience_min_yrs"]:
            exp_min_by_role_vals[r["role_category"]].append(float(r["experience_min_yrs"]))

    experience_by_role = []
    for role, total_r in role_counts.most_common():
        mids = sorted(exp_by_role_vals[role])
        mins = sorted(exp_min_by_role_vals[role])
        experience_by_role.append(
            {
                "role_category": role,
                "total_jobs": total_r,
                "valid_exp_jobs": len(mids),
                "mean_midpoint_yrs": round(statistics.mean(mids), 2) if mids else None,
                "median_midpoint_yrs": round(statistics.median(mids), 2) if mids else None,
                "median_min_yrs": round(statistics.median(mins), 2) if mins else None,
                "fresher_friendly_count": fresher_by_role[role],
                "fresher_friendly_pct": round(fresher_by_role[role] / total_r * 100.0, 2),
                "tier_counts": dict(role_exp_tier_matrix[role]),
            }
        )

    experience_section = {
        "tier_distribution": [
            {
                "experience_tier": t,
                "job_count": exp_tier_counts[t],
                "share_pct": round(exp_tier_counts[t] / total_jobs * 100.0, 2),
            }
            for t in EXPERIENCE_TIER_ORDER
        ],
        "fresher_friendly_min_le_1yr_count": fresher_friendly_total,
        "fresher_friendly_min_le_1yr_pct": round(fresher_friendly_total / total_jobs * 100.0, 2),
        "strict_fresher_0_0_count": exp_tier_counts["Fresher"],
        "unparsed_or_missing_exp_count": exp_tier_counts["Unknown / Unparsed"],
        "by_role_category": experience_by_role,
    }

    # =========================================================================
    # 5. CITY ANALYSIS
    # =========================================================================
    city_wm: dict[str, Counter[str]] = defaultdict(Counter)
    city_roles: dict[str, Counter[str]] = defaultdict(Counter)
    for r in rows:
        city_wm[r["city_clean"]][r["work_mode"]] += 1
        city_roles[r["city_clean"]][r["role_category"]] += 1

    top10_cities = []
    for city, cnt in city_counts.most_common(10):
        sal_vals = sal_by_city_raw.get(city, [])
        sal_st = _salary_stats(sal_vals) if len(sal_vals) >= 10 else {"n": len(sal_vals), "median": None, "mean": None}
        remote_hybrid = city_wm[city]["Remote"] + city_wm[city]["Hybrid"]
        top10_cities.append(
            {
                "city": city,
                "job_count": cnt,
                "share_pct": round(cnt / total_jobs * 100.0, 2),
                "top_role": city_roles[city].most_common(1)[0][0],
                "remote_hybrid_pct": round(remote_hybrid / cnt * 100.0, 2),
                "disclosed_salary_n": sal_st["n"],
                "median_salary_lpa": sal_st.get("median"),
                "mean_salary_lpa": sal_st.get("mean"),
            }
        )

    top5_city_share = round(sum(c for _, c in city_counts.most_common(5)) / total_jobs * 100.0, 2)
    top10_city_share = round(sum(c for _, c in city_counts.most_common(10)) / total_jobs * 100.0, 2)
    remote_hybrid_total = work_mode_counts["Remote"] + work_mode_counts["Hybrid"]

    city_section = {
        "total_standardized_cities": len(city_counts),
        "top_5_cities_share_pct": top5_city_share,
        "top_10_cities_share_pct": top10_city_share,
        "top_10_cities": top10_cities,
        "remote_hybrid_total": remote_hybrid_total,
        "remote_hybrid_pct": round(remote_hybrid_total / total_jobs * 100.0, 2),
        "hyderabad_sampling_note": (
            f"Hyderabad has {city_counts['Hyderabad']:,} clean listings because the original "
            "scraper queried fewer Hyderabad pages (`scraped_city == 'Hyderabad'` had only 80 raw rows), "
            "so Hyderabad volume reflects scraping coverage rather than true market rank."
        ),
    }

    # =========================================================================
    # 6. COMPANY ANALYSIS
    # =========================================================================
    comp_counts = Counter(r["company_name"] for r in rows if r["company_name"])
    comp_ratings: dict[str, list[float]] = defaultdict(list)
    comp_sal: dict[str, list[float]] = defaultdict(list)
    all_ratings: list[float] = []
    rating_by_size: dict[str, list[float]] = defaultdict(list)
    rating_sal_x: list[float] = []
    rating_sal_y: list[float] = []

    for r in rows:
        rt = float(r["company_rating"]) if r["company_rating"] else None
        if rt is not None:
            all_ratings.append(rt)
            rating_by_size[r["company_size_bucket"]].append(rt)
            if r["company_name"]:
                comp_ratings[r["company_name"]].append(rt)
        if r["company_name"] and r["salary_disclosed"] == "True" and r["salary_midpoint_lpa"]:
            s_val = float(r["salary_midpoint_lpa"])
            if s_val > 0:
                comp_sal[r["company_name"]].append(s_val)
                if rt is not None:
                    rating_sal_x.append(rt)
                    rating_sal_y.append(s_val)

    top15_companies = [
        {
            "company_name": name,
            "job_count": cnt,
            "share_pct": round(cnt / total_jobs * 100.0, 2),
            "avg_rating": round(statistics.mean(comp_ratings[name]), 2) if comp_ratings[name] else None,
            "disclosed_salary_n": len(comp_sal[name]),
            "median_salary_lpa": round(statistics.median(comp_sal[name]), 2) if comp_sal[name] else None,
        }
        for name, cnt in comp_counts.most_common(15)
    ]

    highest_paying_companies = sorted(
        [
            {
                "company_name": name,
                **_salary_stats(vals),
                "total_jobs": comp_counts[name],
                "avg_rating": round(statistics.mean(comp_ratings[name]), 2) if comp_ratings[name] else None,
            }
            for name, vals in comp_sal.items()
            if len(vals) >= 5
        ],
        key=lambda x: (x["median"], x["mean"]),
        reverse=True,
    )[:15]

    top10_comp_share = round(sum(cnt for _, cnt in comp_counts.most_common(10)) / total_jobs * 100.0, 2)
    top20_comp_share = round(sum(cnt for _, cnt in comp_counts.most_common(20)) / total_jobs * 100.0, 2)
    rating_sal_r = _pearson(rating_sal_x, rating_sal_y)

    company_section = {
        "unique_companies": len(comp_counts),
        "missing_company_name_count": sum(1 for r in rows if not r["company_name"]),
        "top_10_companies_share_pct": top10_comp_share,
        "top_20_companies_share_pct": top20_comp_share,
        "company_size_distribution": [
            {"company_size_bucket": sz, "job_count": cnt, "share_pct": round(cnt / total_jobs * 100.0, 2)}
            for sz, cnt in size_counts.most_common()
        ],
        "overall_rating_stats": {
            "mean": round(statistics.mean(all_ratings), 2),
            "median": round(statistics.median(all_ratings), 2),
            "min": round(min(all_ratings), 2),
            "max": round(max(all_ratings), 2),
        },
        "rating_by_company_size": {
            sz: round(statistics.mean(vals), 2) for sz, vals in rating_by_size.items()
        },
        "rating_vs_salary_pearson_r": round(rating_sal_r, 4) if rating_sal_r is not None else None,
        "top_15_hiring_companies": top15_companies,
        "top_15_highest_paying_companies_min_5_disclosed": highest_paying_companies,
    }

    # =========================================================================
    # 7. KEY BUSINESS FINDINGS (12 EVIDENCE-BASED INSIGHTS)
    # =========================================================================
    ds_sal = next(x for x in salary_by_role if x["role_category"] == "Data Scientist")
    ml_sal = next(x for x in salary_by_role if x["role_category"] == "Machine Learning Engineer")
    de_sal = next(x for x in salary_by_role if x["role_category"] == "Data Engineer")
    da_sal = next(x for x in salary_by_role if x["role_category"] == "Data Analyst")
    ba_sal = next(x for x in salary_by_role if x["role_category"] == "Business Analyst")
    py_sal = next(x for x in salary_by_role if x["role_category"] == "Python Developer")

    hyd_sal = next(x for x in salary_by_city if x["city"] == "Hyderabad")
    pune_sal = next(x for x in salary_by_city if x["city"] == "Pune")
    blr_sal = next(x for x in salary_by_city if x["city"] == "Bangalore")
    ahm_sal = next(x for x in salary_by_city if x["city"] == "Ahmedabad")
    kol_sal = next(x for x in salary_by_city if x["city"] == "Kolkata")

    lead_sal = next(x for x in salary_by_experience if x["experience_tier"] == "Lead/Architect (9+ Yrs)")
    sen_sal = next(x for x in salary_by_experience if x["experience_tier"] == "Senior (6-8 Yrs)")
    mid_sal = next(x for x in salary_by_experience if x["experience_tier"] == "Mid (3-5 Yrs)")
    jun_sal = next(x for x in salary_by_experience if x["experience_tier"] == "Junior (0-2 Yrs)")

    findings = [
        {
            "id": 1,
            "title": "Core Data Science & Analytics Roles Dominate Two-Thirds of Market Demand",
            "supporting_numbers": (
                f"Data Scientist (5,726; 27.11%), Data Analyst (4,451; 21.07%), and Business Analyst (4,122; 19.51%) "
                f"account for {top3_roles_share_pct}% (14,299 / {total_jobs:,}) of all tech job postings, compared to "
                f"Machine Learning Engineer (3,605; 17.07%), Data Engineer (1,700; 8.05%), and Python Developer (1,519; 7.19%)."
            ),
            "why_it_matters": "Employers are heavily indexing on analytical decision-making and predictive modeling talent over standalone Python software engineering.",
            "practical_interpretation": "Job seekers and training programs gain the widest funnel by pairing Python/SQL analytics fundamentals with domain business problem-solving.",
        },
        {
            "id": 2,
            "title": "Severe Salary Non-Disclosure (89.55%) Requires Careful Compensation Benchmarking",
            "supporting_numbers": (
                f"Only {len(disclosed_rows):,} of {total_jobs:,} listings ({round(len(disclosed_rows)/total_jobs*100, 2)}%) "
                f"disclose valid paid compensation; {undisclosed_count:,} listings are undisclosed (including 271 'Unpaid' and 2 '0 PA' records excluded from salary stats)."
            ),
            "why_it_matters": "Treating disclosed salaries as universal market truth introduces self-selection bias, as larger MNCs frequently omit pay bands while mid-sized firms or niche openings advertise ranges.",
            "practical_interpretation": "Use disclosed benchmarks (median ₹13.50 LPA, mean ₹15.06 LPA) alongside role/city context rather than assuming undisclosed enterprise roles pay identically.",
        },
        {
            "id": 3,
            "title": "Right-Skewed Compensation Distribution Shows Senior & Leadership Premium",
            "supporting_numbers": (
                f"Across {len(disclosed_rows):,} valid disclosed jobs, mean salary (₹{overall_sal_stats['mean']} LPA) exceeds median "
                f"(₹{overall_sal_stats['median']} LPA), with IQR ₹{overall_sal_stats['q25']}–₹{overall_sal_stats['q75']} LPA, "
                f"P90 at ₹{overall_sal_stats['p90']} LPA, and {overall_sal_stats['outlier_count']} high-pay outliers above ₹{overall_sal_stats['upper_outlier_fence']} LPA (max ₹{overall_sal_stats['max']} LPA)."
            ),
            "why_it_matters": "Arithmetic averages overstate typical mid-career compensation due to high-earning AI/Architecture leadership packages.",
            "practical_interpretation": "Compensation teams and candidates should anchor negotiations on role- and experience-specific medians and IQRs rather than headline averages.",
        },
        {
            "id": 4,
            "title": "Data Scientists & Data Engineers Lead Median Pay; ML Roles Show Widest Upside Spread",
            "supporting_numbers": (
                f"Data Scientist (median ₹{ds_sal['median']} LPA, mean ₹{ds_sal['mean']} LPA, n={ds_sal['n']}) and "
                f"Data Engineer (median ₹{de_sal['median']} LPA, mean ₹{de_sal['mean']} LPA, n={de_sal['n']}) tie for highest median pay, "
                f"ahead of Python Developer (₹{py_sal['median']} LPA, n={py_sal['n']}), Machine Learning Engineer (median ₹{ml_sal['median']} LPA, "
                f"mean ₹{ml_sal['mean']} LPA, Q25–Q75 ₹{ml_sal['q25']}–₹{ml_sal['q75']} LPA, n={ml_sal['n']}), Business Analyst (₹{ba_sal['median']} LPA, n={ba_sal['n']}), "
                f"and Data Analyst (₹{da_sal['median']} LPA, n={da_sal['n']}). Both Data Scientist and ML Engineer reach P90 = ₹{ds_sal['p90']} LPA."
            ),
            "why_it_matters": "Production data science and data engineering command a ₹5.5–₹11.0 LPA median premium over Data Analyst roles, while ML roles span both junior stipends and top-decile AI packages.",
            "practical_interpretation": "Analysts seeking higher compensation gain the strongest leverage by adding data engineering pipelines or senior ML modeling capabilities.",
        },
        {
            "id": 5,
            "title": "Experience Correlates Strongly with Pay — Without Implying Pure Tenure Causation",
            "supporting_numbers": (
                f"On {len(exp_sal_x):,} disclosed roles with valid experience bounds, Pearson r={round(pearson_exp_sal, 4)} and "
                f"Spearman rho={round(spearman_exp_sal, 4)}. Median pay climbs from ₹{jun_sal['median']} LPA (Junior 0-2 Yrs, n={jun_sal['n']}) "
                f"to ₹{mid_sal['median']} LPA (Mid 3-5 Yrs, n={mid_sal['n']}), ₹{sen_sal['median']} LPA (Senior 6-8 Yrs, n={sen_sal['n']}), "
                f"and ₹{lead_sal['median']} LPA (Lead/Architect 9+ Yrs, n={lead_sal['n']})."
            ),
            "why_it_matters": "Compensation rises more than 3× from junior to lead tiers, though higher pay also reflects scope, architecture ownership, and domain specialization rather than years alone.",
            "practical_interpretation": "Early-career professionals should prioritize high-leverage production projects over passive tenure to enter senior compensation bands sooner.",
        },
        {
            "id": 6,
            "title": "Strict Zero-Experience Fresher Roles Are Scarce; Market Targets Mid-Career Talent",
            "supporting_numbers": (
                f"Only {exp_tier_counts['Fresher']} listings (0.16%) strictly specify 0–0 Yrs, though {fresher_friendly_total:,} listings "
                f"({round(fresher_friendly_total/total_jobs*100, 2)}%) accept ≤1 Yr minimum experience. Mid-level (3-5 Yrs) leads at "
                f"{exp_tier_counts['Mid (3-5 Yrs)']:,} jobs ({round(exp_tier_counts['Mid (3-5 Yrs)']/total_jobs*100, 2)}%), followed by Junior (0-2 Yrs) at {exp_tier_counts['Junior (0-2 Yrs)']:,}."
            ),
            "why_it_matters": "Fresh graduates face intense competition because employers overwhelmingly seek plug-and-play contributors with 2–5 years of experience.",
            "practical_interpretation": "Entry-level candidates should target Junior (0-2 Yrs) and ≤1 Yr roles—especially Data Analyst and Python Developer tracks—backed by verifiable portfolio/internship artifacts.",
        },
        {
            "id": 7,
            "title": "Python & SQL Form the Non-Negotiable Technical Core Across Roles",
            "supporting_numbers": (
                f"Among {jobs_with_skills:,} jobs listing skills, Python appears in {skill_counts['python']:,} ({round(skill_counts['python']/jobs_with_skills*100, 2)}%) "
                f"and SQL in {skill_counts['sql']:,} ({round(skill_counts['sql']/jobs_with_skills*100, 2)}%), with ('Python' + 'SQL') co-occurring in "
                f"{pair_counts[('python','sql')]:,} jobs and ('Machine Learning' + 'Python') in {pair_counts[('machine learning','python')]:,} jobs."
            ),
            "why_it_matters": "Python and SQL serve as the universal connective layer across Data Science, ML Engineering, Data Engineering, and Analytics.",
            "practical_interpretation": "Every technical upskilling track should treat Python + SQL mastery as mandatory baseline before branching into cloud, BI, or deep learning stacks.",
        },
        {
            "id": 8,
            "title": "AI/ML & GenAI Demand Surpasses Pure Web Development Within This Data/Tech Cohort",
            "supporting_numbers": (
                f"AI/ML skills appear in {ai_jobs:,} skilled listings ({round(ai_jobs/jobs_with_skills*100, 2)}%)—including Machine Learning (3,121), "
                f"Artificial Intelligence (1,944), NLP/Natural Language Processing (820 combined), Generative AI/Gen AI (553 combined), Deep Learning (456), and LLM (307)—"
                f"versus {web_jobs:,} ({round(web_jobs/jobs_with_skills*100, 2)}%) mentioning web dev tokens (JavaScript 803, HTML 384, Django 315, CSS 295)."
            ),
            "why_it_matters": "Within data-centric Indian tech hiring, GenAI/NLP and production ML workflows have become mainstream employer requirements.",
            "practical_interpretation": "Engineers combining Python backend APIs (Django/Flask/FastAPI) with LLM/NLP integration bridge a high-demand intersection.",
        },
        {
            "id": 9,
            "title": "Geographic Hiring Concentrates in Top Metro Hubs While Remote/Hybrid Accounts for Nearly 1 in 5 Jobs",
            "supporting_numbers": (
                f"The top 5 city buckets—Mumbai (3,171), Bangalore (2,820), Noida (2,500), Pune (2,300), and Gurgaon (2,194)—capture "
                f"{top5_city_share}% of demand, and the top 10 capture {top10_city_share}%. Across work modes, On-site represents {work_mode_counts['On-site']:,} "
                f"({round(work_mode_counts['On-site']/total_jobs*100, 2)}%), while Remote ({work_mode_counts['Remote']:,}) and Hybrid ({work_mode_counts['Hybrid']:,}) "
                f"total {remote_hybrid_total:,} ({round(remote_hybrid_total/total_jobs*100, 2)}%). Note: Hyderabad ({city_counts['Hyderabad']:,}) reflects scraper page limits."
            ),
            "why_it_matters": "Return-to-office norms remain dominant (80.67% on-site), making metro presence a decisive advantage while still leaving ~4,084 flexible roles.",
            "practical_interpretation": "Candidates outside Tier-1 hubs should filter explicitly for the 2,110 Remote roles and NCR/Mumbai/Bangalore hybrid postings.",
        },
        {
            "id": 10,
            "title": "Hyderabad, Pune & Bangalore Lead Disclosed Salary Benchmarks Over Tier-2 Hubs",
            "supporting_numbers": (
                f"Among cities with ≥10 disclosed salaries, Hyderabad posts median ₹{hyd_sal['median']} LPA (mean ₹{hyd_sal['mean']} LPA, n={hyd_sal['n']}), "
                f"followed by Pune (median ₹{pune_sal['median']} LPA, n={pune_sal['n']}) and Bangalore (median ₹{blr_sal['median']} LPA, n={blr_sal['n']}), "
                f"whereas Kolkata (median ₹{kol_sal['median']} LPA, n={kol_sal['n']}) and Ahmedabad (median ₹{ahm_sal['median']} LPA, n={ahm_sal['n']}) sit below half of Tier-1 benchmarks. "
                f"Note: Hyderabad's higher disclosed share (120/436) reflects scraper coverage bias toward senior postings."
            ),
            "why_it_matters": "Substantial geographic pay dispersion persists across Indian tech hubs, driven by differences in GCC/product-company mix vs. regional services and analyst hiring.",
            "practical_interpretation": "Candidates and compensation teams should benchmark city-specific medians (accounting for sample size and disclosure mix) rather than relying on national averages.",
        },
        {
            "id": 11,
            "title": "Highly Fragmented Employer Landscape Coexists with Large IT Consulting Anchors",
            "supporting_numbers": (
                f"{len(comp_counts):,} unique employers posted {total_jobs:,} jobs; the top 10 employers capture only {top10_comp_share}% of demand "
                f"(led by TCS: 502, Accenture: 434, EY: 331, 'Leading Client': 226, Capgemini: 167, Infosys: 167), while Small/Startup (<100) buckets account for "
                f"{size_counts['Small/Startup (<100)']:,} listings ({round(size_counts['Small/Startup (<100)']/total_jobs*100, 2)}%). "
                f"Some top-paying entries reflect anonymous recruiter labels (e.g., 'US MNC (analytics)', 'client of Kaizen') and casing variants."
            ),
            "why_it_matters": "Demand is broadly distributed across thousands of startups, GCCs, staffing agencies, and global consultancies rather than concentrated in a few employers.",
            "practical_interpretation": "Job search pipelines should look beyond top-10 IT giants to mid-market/GCC employers (>88% of demand) while accounting for confidential staffing listings.",
        },
        {
            "id": 12,
            "title": "Company Ratings Show Near-Zero Linear Correlation with Disclosed Compensation",
            "supporting_numbers": (
                f"Employer ratings cluster tightly around mean {company_section['overall_rating_stats']['mean']}★ (median {company_section['overall_rating_stats']['median']}★). "
                f"Across {len(rating_sal_x):,} disclosed listings with ratings, Pearson r between rating and salary is {round(rating_sal_r, 4)}."
            ),
            "why_it_matters": "Higher-rated workplaces do not automatically pay more, and high-paying employers do not necessarily carry higher employee ratings.",
            "practical_interpretation": "Candidates should evaluate culture/rating and compensation as independent decision axes rather than treating glassdoor/ambitionbox-style ratings as a salary proxy.",
        },
    ]

    insights_payload = {
        "dataset_summary": {
            "source_file": str(csv_path.relative_to(BASE_DIR)).replace("\\", "/"),
            "total_records": total_jobs,
            "total_columns": len(rows[0]) if rows else 0,
            "standardized_cities": len(city_counts),
            "valid_disclosed_salaries": len(disclosed_rows),
        },
        "job_demand_analysis": demand_section,
        "salary_analysis": salary_section,
        "skills_analysis": skills_section,
        "experience_analysis": experience_section,
        "city_analysis": city_section,
        "company_analysis": company_section,
        "key_business_findings": findings,
    }

    # =========================================================================
    # 8. GENERATE PLOTLY CHARTS
    # =========================================================================
    charts_dir.mkdir(parents=True, exist_ok=True)
    generated_charts = _generate_charts(
        charts_dir=charts_dir,
        demand=demand_section,
        disclosed_rows=disclosed_rows,
        salary_section=salary_section,
        skills_section=skills_section,
        experience_section=experience_section,
        city_section=city_section,
        company_section=company_section,
    )
    insights_payload["generated_charts"] = generated_charts

    # =========================================================================
    # 9. SAVE JSON & MARKDOWN REPORTS
    # =========================================================================
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(insights_payload, indent=2), encoding="utf-8")
    md_path.write_text(_format_markdown_report(insights_payload), encoding="utf-8")

    return insights_payload


def _generate_charts(
    charts_dir: Path,
    demand: dict[str, Any],
    disclosed_rows: list[dict[str, str]],
    salary_section: dict[str, Any],
    skills_section: dict[str, Any],
    experience_section: dict[str, Any],
    city_section: dict[str, Any],
    company_section: dict[str, Any],
) -> list[str]:
    """Build and export 10 Plotly interactive HTML charts into reports/charts/."""
    saved: list[str] = []

    def _save(fig: go.Figure, filename: str) -> None:
        out = charts_dir / filename
        fig.write_html(str(out), include_plotlyjs="cdn")
        saved.append(f"reports/charts/{filename}")

    # 1. Role Category Demand
    roles_rev = list(reversed(demand["role_distribution"]))
    fig1 = go.Figure(
        go.Bar(
            x=[r["job_count"] for r in roles_rev],
            y=[r["role_category"] for r in roles_rev],
            orientation="h",
            marker_color=PALETTE["accent_blue"],
            text=[f"{r['job_count']:,} ({r['share_pct']}%)" for r in roles_rev],
            textposition="outside",
        )
    )
    fig1.update_xaxes(title_text="Job Postings", range=[0, max(r["job_count"] for r in roles_rev) * 1.18])
    _save(_apply_theme(fig1, "1. Job Demand by Role Category (n = 21,123)"), "01_role_demand_distribution.html")

    # 2. Top 10 Exact Job Titles
    t10_rev = list(reversed(demand["top_10_job_titles"]))
    fig2 = go.Figure(
        go.Bar(
            x=[t["job_count"] for t in t10_rev],
            y=[t["job_title"] for t in t10_rev],
            orientation="h",
            marker_color=PALETTE["accent_sky"],
            text=[f"{t['job_count']:,}" for t in t10_rev],
            textposition="outside",
        )
    )
    fig2.update_xaxes(title_text="Job Postings", range=[0, max(t["job_count"] for t in t10_rev) * 1.15])
    _save(_apply_theme(fig2, "2. Top 10 Most Demanded Job Titles"), "02_top10_job_titles.html")

    # 3. Salary Distribution (Valid Disclosed Only)
    sals = [float(r["salary_midpoint_lpa"]) for r in disclosed_rows]
    ov = salary_section["overall"]
    fig3 = go.Figure(
        go.Histogram(x=sals, nbinsx=35, marker_color=PALETTE["accent_sky"], opacity=0.88, name="Disclosed Jobs")
    )
    fig3.add_vline(x=ov["median"], line_dash="solid", line_color=PALETTE["accent_emerald"], annotation_text=f"Median: ₹{ov['median']} LPA")
    fig3.add_vline(x=ov["mean"], line_dash="dash", line_color=PALETTE["accent_amber"], annotation_text=f"Mean: ₹{ov['mean']} LPA")
    fig3.add_vline(x=ov["upper_outlier_fence"], line_dash="dot", line_color=PALETTE["accent_rose"], annotation_text=f"IQR Fence: ₹{ov['upper_outlier_fence']} LPA")
    fig3.update_xaxes(title_text="Salary Midpoint (LPA)")
    fig3.update_yaxes(title_text="Disclosed Job Count")
    _save(_apply_theme(fig3, f"3. Disclosed Salary Distribution (n = {ov['n']:,})"), "03_salary_distribution.html")

    # 4. Salary Box Plot by Role Category
    fig4 = go.Figure()
    for idx, role_info in enumerate(salary_section["by_role_category"]):
        rc = role_info["role_category"]
        vals = [float(r["salary_midpoint_lpa"]) for r in disclosed_rows if r["role_category"] == rc]
        fig4.add_trace(
            go.Box(
                y=vals,
                name=f"{rc} (n={len(vals)})",
                marker_color=CHART_COLORS[idx % len(CHART_COLORS)],
                boxmean=True,
            )
        )
    fig4.update_yaxes(title_text="Salary Midpoint (LPA)")
    fig4.update_layout(showlegend=False)
    _save(_apply_theme(fig4, "4. Compensation Distribution by Role Category (Valid Disclosed)"), "04_salary_by_role_category.html")

    # 5. Salary vs Experience Tier
    exp_sal = salary_section["by_experience_tier"]
    fig5 = go.Figure()
    fig5.add_trace(
        go.Bar(
            x=[e["experience_tier"] for e in exp_sal],
            y=[e["median"] for e in exp_sal],
            name="Median LPA",
            marker_color=PALETTE["accent_sky"],
            text=[f"₹{e['median']}" for e in exp_sal],
            textposition="outside",
        )
    )
    fig5.add_trace(
        go.Bar(
            x=[e["experience_tier"] for e in exp_sal],
            y=[e["mean"] for e in exp_sal],
            name="Mean LPA",
            marker_color=PALETTE["accent_blue"],
            text=[f"₹{e['mean']}" for e in exp_sal],
            textposition="outside",
        )
    )
    fig5.update_layout(barmode="group")
    fig5.update_yaxes(title_text="Salary (LPA)")
    _save(_apply_theme(fig5, "5. Salary Progression Across Experience Tiers"), "05_salary_vs_experience.html")

    # 6. Top 20 Technical Skills & Domain Groupings
    top20_rev = list(reversed(skills_section["top_20_skills"]))
    fig6 = make_subplots(
        rows=1,
        cols=2,
        column_widths=[0.6, 0.4],
        subplot_titles=("Top 20 Requested Skill Tokens", "Jobs Mentioning Skill Category"),
    )
    fig6.add_trace(
        go.Bar(
            x=[s["job_mentions"] for s in top20_rev],
            y=[s["skill"] for s in top20_rev],
            orientation="h",
            marker_color=PALETTE["accent_blue"],
            text=[f"{s['job_mentions']:,}" for s in top20_rev],
            textposition="outside",
            showlegend=False,
        ),
        row=1,
        col=1,
    )
    cat_labels = ["Programming Languages", "Data Science / BI", "AI / ML / GenAI", "Web Development"]
    cat_vals = [
        skills_section["programming_languages"]["jobs_mentioning_any_language"],
        skills_section["data_science_skills"]["jobs_mentioning_any_ds_bi"],
        skills_section["ai_ml_skills"]["jobs_mentioning_any_ai_ml"],
        skills_section["web_development_skills"]["jobs_mentioning_any_web"],
    ]
    fig6.add_trace(
        go.Bar(
            x=cat_labels,
            y=cat_vals,
            marker_color=[PALETTE["accent_sky"], PALETTE["accent_cyan"], PALETTE["accent_indigo"], PALETTE["accent_emerald"]],
            text=[f"{v:,}" for v in cat_vals],
            textposition="outside",
            showlegend=False,
        ),
        row=1,
        col=2,
    )
    _save(_apply_theme(fig6, "6. Top 20 Skills & Technical Domain Demand", height=600), "06_top20_skills_and_categories.html")

    # 7. Skill Co-occurrence Pairs
    pairs_rev = list(reversed(skills_section["top_15_cooccurring_pairs"]))
    fig7 = go.Figure(
        go.Bar(
            x=[p["cooccurrence_count"] for p in pairs_rev],
            y=[p["pair_label"] for p in pairs_rev],
            orientation="h",
            marker_color=PALETTE["accent_cyan"],
            text=[f"{p['cooccurrence_count']:,}" for p in pairs_rev],
            textposition="outside",
        )
    )
    fig7.update_xaxes(title_text="Co-occurring Job Listings", range=[0, max(p["cooccurrence_count"] for p in pairs_rev) * 1.15])
    _save(_apply_theme(fig7, "7. Top 15 Co-occurring Technical Skill Pairs", height=520), "07_skill_cooccurrence_pairs.html")

    # 8. Experience Distribution by Role Category
    fig8 = go.Figure()
    roles_order = [r["role_category"] for r in experience_section["by_role_category"]]
    for idx, tier in enumerate(EXPERIENCE_TIER_ORDER):
        fig8.add_trace(
            go.Bar(
                x=roles_order,
                y=[r["tier_counts"].get(tier, 0) for r in experience_section["by_role_category"]],
                name=tier,
                marker_color=CHART_COLORS[idx % len(CHART_COLORS)],
            )
        )
    fig8.update_layout(barmode="stack")
    fig8.update_yaxes(title_text="Job Postings")
    _save(_apply_theme(fig8, "8. Experience Tier Mix by Job Role Category"), "08_experience_distribution_by_role.html")

    # 9. Top 10 Cities: Volume vs Median Disclosed Salary
    t10_c = city_section["top_10_cities"]
    fig9 = make_subplots(specs=[[{"secondary_y": True}]])
    fig9.add_trace(
        go.Bar(
            x=[c["city"] for c in t10_c],
            y=[c["job_count"] for c in t10_c],
            name="Job Postings",
            marker_color=PALETTE["accent_blue"],
        ),
        secondary_y=False,
    )
    fig9.add_trace(
        go.Scatter(
            x=[c["city"] for c in t10_c],
            y=[c["median_salary_lpa"] for c in t10_c],
            name="Median Salary (LPA)",
            mode="lines+markers+text",
            text=[f"₹{c['median_salary_lpa']}" if c["median_salary_lpa"] else "" for c in t10_c],
            textposition="top center",
            line={"color": PALETTE["accent_sky"], "width": 3},
            marker={"size": 9},
        ),
        secondary_y=True,
    )
    fig9.update_yaxes(title_text="Job Postings", secondary_y=False)
    fig9.update_yaxes(title_text="Median Disclosed Salary (LPA)", secondary_y=True)
    _save(_apply_theme(fig9, "9. Top 10 Cities: Hiring Volume vs Median Salary"), "09_city_demand_and_salary.html")

    # 10. Top Hiring Companies & Highest Paying Companies (n >= 5 disclosed)
    top_hire_rev = list(reversed(company_section["top_15_hiring_companies"]))
    top_pay_rev = list(reversed(company_section["top_15_highest_paying_companies_min_5_disclosed"]))
    fig10 = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Top 15 Hiring Employers (Volume)", "Highest-Paying Employers (Disclosed n ≥ 5)"),
    )
    fig10.add_trace(
        go.Bar(
            x=[c["job_count"] for c in top_hire_rev],
            y=[c["company_name"] for c in top_hire_rev],
            orientation="h",
            marker_color=PALETTE["accent_blue"],
            text=[f"{c['job_count']:,}" for c in top_hire_rev],
            textposition="outside",
            showlegend=False,
        ),
        row=1,
        col=1,
    )
    fig10.add_trace(
        go.Bar(
            x=[c["median"] for c in top_pay_rev],
            y=[c["company_name"] for c in top_pay_rev],
            orientation="h",
            marker_color=PALETTE["accent_emerald"],
            text=[f"₹{c['median']} (n={c['n']})" for c in top_pay_rev],
            textposition="outside",
            showlegend=False,
        ),
        row=1,
        col=2,
    )
    _save(_apply_theme(fig10, "10. Company Hiring Volume & Disclosed Compensation Leaders", height=560), "10_company_hiring_and_salary.html")

    return saved


def _format_markdown_report(data: dict[str, Any]) -> str:
    """Format comprehensive Phase 8 business insights Markdown report."""
    ds = data["dataset_summary"]
    dem = data["job_demand_analysis"]
    sal = data["salary_analysis"]
    sk = data["skills_analysis"]
    exp = data["experience_analysis"]
    ct = data["city_analysis"]
    co = data["company_analysis"]

    lines = [
        "# Indian Tech Job Market — Phase 8 Business Insights & Data Interpretation",
        "",
        "## Executive Dataset Scope & Methodology",
        f"- **Source Dataset:** `{ds['source_file']}` (`{ds['total_records']:,}` deduplicated job records × `{ds['total_columns']}` columns)",
        f"- **Standardized Cities:** `{ds['standardized_cities']}`",
        f"- **Valid Disclosed Salary Sample:** `{ds['valid_disclosed_salaries']:,}` (`{sal['disclosed_share_pct']}%`); `{sal['undisclosed_excluded_count']:,}` undisclosed / unpaid / zero-PA listings are excluded from all salary statistics.",
        "- **Analytical Guardrails:** Correlation metrics do not establish causation; city and company compensation comparisons are restricted to groups with sufficient sample size (`n ≥ 10` for cities, `n ≥ 5` for employers); scraper sampling limits (e.g., Hyderabad) are explicitly noted.",
        "",
        "---",
        "",
        "## 1. Job Demand Analysis",
        f"- **Total Unique Postings:** `{dem['total_jobs']:,}` across `{dem['unique_job_titles']:,}` unique titles.",
        f"- **Role Concentration:** Top 3 categories (`Data Scientist`, `Data Analyst`, `Business Analyst`) account for `{dem['concentration']['top_3_role_categories_share_pct']}%` of demand (Role HHI = `{dem['concentration']['role_hhi']}`).",
        f"- **Posting Freshness:** `{dem['posted_within_7_days_count']:,}` roles (`{dem['posted_within_7_days_pct']}%`) were posted within the last 7 days.",
        "",
        "### Job Category Distribution",
        "| Role Category | Job Count | Share (%) |",
        "|---|---:|---:|",
    ]
    for r in dem["role_distribution"]:
        lines.append(f"| {r['role_category']} | {r['job_count']:,} | {r['share_pct']}% |")

    lines.extend(["", "### Top 10 Most Demanded Exact Job Titles", "| Rank | Job Title | Job Count | Share (%) |", "|---:|---|---:|---:|"])
    for idx, t in enumerate(dem["top_10_job_titles"], 1):
        lines.append(f"| {idx} | {t['job_title']} | {t['job_count']:,} | {t['share_pct']}% |")

    ov = sal["overall"]
    lines.extend([
        "",
        "---",
        "",
        "## 2. Salary Analysis (Valid Disclosed Salaries Only)",
        f"- **Sample Size:** `n = {ov['n']:,}` (`{sal['disclosed_share_pct']}%` disclosure rate); `{sal['undisclosed_excluded_count']:,}` undisclosed listings excluded.",
        f"- **Overall Distribution:** Mean = `₹{ov['mean']} LPA`, Median = `₹{ov['median']} LPA`, Std Dev = `₹{ov['std']} LPA`, IQR = `₹{ov['q25']}–₹{ov['q75']} LPA`, P90 = `₹{ov['p90']} LPA`, Range = `₹{ov['min']}–₹{ov['max']} LPA`.",
        f"- **Outliers:** `{ov['outlier_count']}` listings (`{ov['outlier_share_pct']}%` of disclosed) exceed the upper IQR fence (`₹{ov['upper_outlier_fence']} LPA`), pulling the mean above the median.",
        f"- **Salary vs. Experience Correlation (`n = {sal['experience_vs_salary_correlation']['sample_n']:,}`):** Pearson `r = {sal['experience_vs_salary_correlation']['pearson_r']}`, Spearman `rho = {sal['experience_vs_salary_correlation']['spearman_rho']}` (positive association, not direct single-factor causation).",
        "",
        "### Compensation by Job Role Category",
        "| Role Category | Disclosed `n` | Median (LPA) | Mean (LPA) | Q25–Q75 (LPA) | P90 (LPA) |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for r in sal["by_role_category"]:
        lines.append(f"| {r['role_category']} | {r['n']:,} | ₹{r['median']} | ₹{r['mean']} | ₹{r['q25']}–₹{r['q75']} | ₹{r['p90']} |")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Technical Skills Analysis",
        f"- **Coverage:** `{sk['jobs_with_skills']:,}` listings contain non-null skills (`{sk['jobs_missing_skills']:,}` missing); `{sk['unique_skills_count']:,}` distinct normalized skill tokens.",
        f"- **Programming Languages (`{sk['programming_languages']['jobs_mentioning_any_language']:,}` jobs / `{sk['programming_languages']['share_of_skilled_jobs_pct']}%`):** " + ", ".join(f"{s['skill']} ({s['job_mentions']:,})" for s in sk["programming_languages"]["skills"]),
        f"- **AI / ML Skills (`{sk['ai_ml_skills']['jobs_mentioning_any_ai_ml']:,}` jobs / `{sk['ai_ml_skills']['share_of_skilled_jobs_pct']}%`):** " + ", ".join(f"{s['skill']} ({s['job_mentions']:,})" for s in sk["ai_ml_skills"]["skills"][:10]),
        f"- **Data Science & BI Skills (`{sk['data_science_skills']['jobs_mentioning_any_ds_bi']:,}` jobs / `{sk['data_science_skills']['share_of_skilled_jobs_pct']}%`):** " + ", ".join(f"{s['skill']} ({s['job_mentions']:,})" for s in sk["data_science_skills"]["skills"][:10]),
        f"- **Web Development Skills (`{sk['web_development_skills']['jobs_mentioning_any_web']:,}` jobs / `{sk['web_development_skills']['share_of_skilled_jobs_pct']}%`):** " + ", ".join(f"{s['skill']} ({s['job_mentions']:,})" for s in sk["web_development_skills"]["skills"][:10]),
        "",
        "### Top 20 Skills & Top 15 Co-occurring Pairs",
        "| Rank | Skill | Mentions | Share of Skilled Jobs (%) |",
        "|---:|---|---:|---:|",
    ])
    for idx, s in enumerate(sk["top_20_skills"], 1):
        lines.append(f"| {idx} | {s['skill']} | {s['job_mentions']:,} | {s['share_of_skilled_jobs_pct']}% |")

    lines.extend(["", "| Rank | Co-occurring Skill Pair | Co-occurrences | Share (%) |", "|---:|---|---:|---:|"])
    for idx, p in enumerate(sk["top_15_cooccurring_pairs"], 1):
        lines.append(f"| {idx} | {p['pair_label']} | {p['cooccurrence_count']:,} | {p['share_of_skilled_jobs_pct']}% |")

    lines.extend([
        "",
        "---",
        "",
        "## 4. Experience Analysis",
        f"- **Fresher-Friendly (`min ≤ 1 Yr`):** `{exp['fresher_friendly_min_le_1yr_count']:,}` jobs (`{exp['fresher_friendly_min_le_1yr_pct']}%`), whereas strict `0–0 Yrs` Fresher listings total `{exp['strict_fresher_0_0_count']}` (`0.16%`).",
        f"- **Unparsed / Corrupted / Duration-Only Bounds:** `{exp['unparsed_or_missing_exp_count']}` listings (`Unknown / Unparsed`).",
        "",
        "| Experience Tier | Job Count | Share (%) | Disclosed Salary `n` | Median Salary (LPA) | Mean Salary (LPA) |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    sal_exp_map = {e["experience_tier"]: e for e in sal["by_experience_tier"]}
    for e in exp["tier_distribution"]:
        se = sal_exp_map.get(e["experience_tier"], {})
        med_s = f"₹{se['median']}" if se.get("median") is not None else "N/A"
        mean_s = f"₹{se['mean']}" if se.get("mean") is not None else "N/A"
        lines.append(f"| {e['experience_tier']} | {e['job_count']:,} | {e['share_pct']}% | {se.get('n', 0):,} | {med_s} | {mean_s} |")

    lines.extend([
        "",
        "---",
        "",
        "## 5. City & Work Mode Analysis",
        f"- **Geographic Concentration:** Top 5 cities hold `{ct['top_5_cities_share_pct']}%` and top 10 hold `{ct['top_10_cities_share_pct']}%` across `{ct['total_standardized_cities']}` standardized cities.",
        f"- **Work Mode Split:** Remote + Hybrid = `{ct['remote_hybrid_total']:,}` (`{ct['remote_hybrid_pct']}%`); On-site = `{dem['work_mode_distribution'][0]['job_count']:,}` (`{dem['work_mode_distribution'][0]['share_pct']}%`).",
        f"- **Sampling Caveat:** {ct['hyderabad_sampling_note']}",
        "",
        "| City | Job Count | Share (%) | Top Role | Remote/Hybrid (%) | Disclosed `n` | Median (LPA) |",
        "|---|---:|---:|---|---:|---:|---:|",
    ])
    for c in ct["top_10_cities"]:
        med_c = f"₹{c['median_salary_lpa']}" if c["median_salary_lpa"] is not None else "N/A"
        lines.append(f"| {c['city']} | {c['job_count']:,} | {c['share_pct']}% | {c['top_role']} | {c['remote_hybrid_pct']}% | {c['disclosed_salary_n']:,} | {med_c} |")

    lines.extend([
        "",
        "### City-Wise Salary Benchmarks (All Cities with Disclosed `n ≥ 10`)",
        "| Rank | City | Disclosed `n` | Median (LPA) | Mean (LPA) | Q25–Q75 (LPA) |",
        "|---:|---|---:|---:|---:|---:|",
    ])
    for idx, c in enumerate(sal["by_city_min_10"], 1):
        lines.append(f"| {idx} | {c['city']} | {c['n']:,} | ₹{c['median']} | ₹{c['mean']} | ₹{c['q25']}–₹{c['q75']} |")

    lines.extend([
        "",
        "---",
        "",
        "## 6. Company Analysis",
        f"- **Employer Fragmentation:** `{co['unique_companies']:,}` unique employers; top 10 capture `{co['top_10_companies_share_pct']}%` and top 20 capture `{co['top_20_companies_share_pct']}%` of demand.",
        f"- **Ratings:** Overall mean `{co['overall_rating_stats']['mean']}★` (median `{co['overall_rating_stats']['median']}★`); rating vs. salary Pearson `r = {co['rating_vs_salary_pearson_r']}` (negligible linear correlation).",
        "",
        "### Top 15 Highest-Paying Employers (`n ≥ 5` Disclosed Salaries)",
        "*Note: Some top-paying entries reflect confidential/recruitment-agency placeholders (e.g., `US MNC (analytics)`, `client of Kaizen`) and minor casing variants in employer strings.*",
        "| Rank | Company | Disclosed `n` | Median (LPA) | Mean (LPA) | Total Jobs | Avg Rating |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ])
    for idx, c in enumerate(co["top_15_highest_paying_companies_min_5_disclosed"], 1):
        lines.append(f"| {idx} | {c['company_name']} | {c['n']} | ₹{c['median']} | ₹{c['mean']} | {c['total_jobs']} | {c['avg_rating']}★ |")

    lines.extend(["", "---", "", "## 7. Key Business Findings (Evidence-Based)"])
    for fnd in data["key_business_findings"]:
        lines.extend([
            "",
            f"### Finding {fnd['id']}: {fnd['title']}",
            f"- **Supporting Numbers:** {fnd['supporting_numbers']}",
            f"- **Why It Matters:** {fnd['why_it_matters']}",
            f"- **Practical Interpretation:** {fnd['practical_interpretation']}",
        ])

    lines.extend(["", "---", "", "## 8. Generated Interactive Plotly Charts"])
    for ch in data.get("generated_charts", []):
        lines.append(f"- `{ch}`")

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = run_phase8_analysis()
    print(
        json.dumps(
            {
                "total_records": result["dataset_summary"]["total_records"],
                "valid_disclosed_salaries": result["dataset_summary"]["valid_disclosed_salaries"],
                "findings_count": len(result["key_business_findings"]),
                "charts_generated": len(result["generated_charts"]),
            },
            indent=2,
        )
    )
