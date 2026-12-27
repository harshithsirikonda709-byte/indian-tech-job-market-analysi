"""Dashboard section renderers for interactive Sections 1 through 6."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.charts import (
    apply_dark_navy_theme,
    bar_chart,
    box_chart,
    donut_chart,
    heatmap_chart,
    histogram_chart,
    scatter_chart,
)
from src.config import EXPERIENCE_TIER_ORDER, PALETTE, SALARY_TIER_ORDER
from src.data_loader import explode_skills
from src.styles import render_insight_box, render_kpi_cards, render_section_header


def _render_chart(fig) -> None:
    """Render Plotly figure preserving custom dark-navy margins, title, and legend coordinates."""
    st.plotly_chart(fig, width="stretch", theme=None)


def _empty_guard(df: pd.DataFrame, message: str = "No job listings match the active filters.") -> bool:
    """Display an informational message when filtered data is empty."""
    if df.empty:
        st.info(message)
        return True
    return False


def render_overview_section(df: pd.DataFrame, kpis: dict) -> None:
    """Section 1: Overview."""
    render_section_header(
        "1. Overview",
        f"{len(df):,} Active Listings",
        subtitle="High-level demand pulse across job categories, work modes, employer sizes, and posting recency.",
    )
    if _empty_guard(df):
        return

    top_role = (
        df["role_category"].mode().iloc[0]
        if "role_category" in df.columns and df["role_category"].notna().any()
        else "N/A"
    )
    top_city = (
        df["city_clean"].mode().iloc[0]
        if "city_clean" in df.columns and df["city_clean"].notna().any()
        else "N/A"
    )
    median_sal_str = f"₹{kpis['median_salary']:.1f} LPA" if kpis["median_salary"] is not None else "N/A"
    render_insight_box(
        f"Market Pulse: {top_role} leads demand across {kpis['unique_cities']} cities and "
        f"{kpis['unique_companies']:,} employers. Top hiring hub is {top_city}, "
        f"with a disclosed median salary of {median_sal_str} (from {kpis['disclosed_count']:,} valid disclosed roles)."
    )

    col1, col2 = st.columns([1.3, 1])
    with col1:
        if "role_category" in df.columns:
            role_counts = df["role_category"].dropna().value_counts().reset_index()
            role_counts.columns = ["role_category", "job_count"]
            fig = bar_chart(
                role_counts.sort_values("job_count", ascending=True),
                x="job_count",
                y="role_category",
                orientation="h",
                title="Hiring Volume by Job Category",
                x_title="Number of Job Postings",
                y_title="",
                text_auto=",.0f",
                height=390,
            )
            _render_chart(fig)

    with col2:
        if "work_mode" in df.columns:
            wm_counts = df["work_mode"].dropna().value_counts().reset_index()
            wm_counts.columns = ["work_mode", "job_count"]
            fig_wm = donut_chart(
                wm_counts,
                names="work_mode",
                values="job_count",
                title="Work Mode Split",
                height=390,
            )
            _render_chart(fig_wm)

    col3, col4 = st.columns(2)
    with col3:
        if "company_size_bucket" in df.columns:
            size_counts = df["company_size_bucket"].dropna().value_counts().reset_index()
            size_counts.columns = ["company_size_bucket", "job_count"]
            fig_size = bar_chart(
                size_counts,
                x="company_size_bucket",
                y="job_count",
                title="Demand by Company Size Bucket",
                x_title="Company Size",
                y_title="Job Count",
                text_auto=",.0f",
                height=390,
                accent_color=PALETTE["accent_purple"],
            )
            _render_chart(fig_size)

    with col4:
        if "days_since_posted" in df.columns and df["days_since_posted"].notna().any():
            fresh = df.dropna(subset=["days_since_posted"])
            fig_fresh = histogram_chart(
                fresh,
                x="days_since_posted",
                nbins=20,
                title="Job Posting Age (Days Since Posted)",
                x_title="Days Since Posted",
                y_title="Listings",
                height=390,
            )
            _render_chart(fig_fresh)

    with st.expander("Explore Filtered Job Listings (Top 200 Rows)", expanded=False):
        preview_cols = [
            c
            for c in [
                "job_title",
                "company_name",
                "role_category",
                "city_clean",
                "work_mode",
                "experience_raw",
                "salary_raw",
                "company_rating",
                "skills_required",
            ]
            if c in df.columns
        ]
        st.dataframe(df[preview_cols].head(200), width="stretch", hide_index=True)


def render_role_analysis_section(df: pd.DataFrame) -> None:
    """Section 2: Job Market Analysis."""
    render_section_header(
        "2. Job Market Analysis",
        "Role Categories, Titles & Seniority",
        subtitle="Role demand distribution, top exact job titles, work-mode flexibility, and skill intensity across tracks.",
    )
    if _empty_guard(df):
        return

    if "role_category" not in df.columns:
        st.warning("Column `role_category` is missing from this dataset.")
        return

    role_summary = (
        df.groupby("role_category", dropna=True)
        .agg(
            jobs=("job_id", "count") if "job_id" in df.columns else ("role_category", "count"),
            companies=("company_name", "nunique") if "company_name" in df.columns else ("role_category", "count"),
            avg_rating=("company_rating", "mean") if "company_rating" in df.columns else ("role_category", "count"),
            avg_skills=("parsed_skills_count", "mean"),
            senior_share=("is_senior", "mean") if "is_senior" in df.columns else ("role_category", "count"),
        )
        .reset_index()
        .sort_values("jobs", ascending=False)
    )

    top_cat = role_summary.iloc[0]
    top_title = (
        df["job_title"].dropna().value_counts().index[0]
        if "job_title" in df.columns and df["job_title"].notna().any()
        else "N/A"
    )
    render_insight_box(
        f"Role Concentration: {top_cat['role_category']} represents {top_cat['jobs']:,} postings across "
        f"{int(top_cat['companies']):,} employers, while '{top_title}' is the single most frequent exact job title."
    )

    col1, col2 = st.columns(2)
    with col1:
        if "is_senior" in df.columns:
            sen_df = (
                df.assign(seniority_label=df["is_senior"].map({True: "Senior Role", False: "Core / Mid-Junior"}))
                .groupby(["role_category", "seniority_label"], dropna=True)
                .size()
                .reset_index(name="job_count")
            )
            fig_sen = px.bar(
                sen_df,
                x="role_category",
                y="job_count",
                color="seniority_label",
                barmode="stack",
                color_discrete_sequence=[PALETTE["accent_blue"], PALETTE["accent_purple"]],
                text_auto=",.0f",
            )
            fig_sen.update_layout(legend_title_text="")
            fig_sen.update_xaxes(title_text="")
            fig_sen.update_yaxes(title_text="Job Count")
            _render_chart(
                apply_dark_navy_theme(fig_sen, title="Role Demand Stacked by Seniority Flag", height=390, show_legend=True)
            )

    with col2:
        if "job_title" in df.columns:
            top_titles = df["job_title"].dropna().value_counts().head(15).reset_index()
            top_titles.columns = ["job_title", "job_count"]
            fig_titles = bar_chart(
                top_titles.sort_values("job_count", ascending=True),
                x="job_count",
                y="job_title",
                orientation="h",
                title="Top 15 Exact Job Titles",
                x_title="Postings",
                y_title="",
                text_auto=",.0f",
                height=390,
                accent_color=PALETTE["accent_sky"],
            )
            _render_chart(fig_titles)

    col3, col4 = st.columns(2)
    with col3:
        if "work_mode" in df.columns:
            pivot_wm = pd.crosstab(df["role_category"], df["work_mode"])
            fig_hm = heatmap_chart(
                pivot_wm,
                title="Role Category × Work Mode Demand Matrix",
                x_title="Work Mode",
                y_title="Role Category",
                height=390,
            )
            _render_chart(fig_hm)

    with col4:
        fig_rate = bar_chart(
            role_summary.sort_values("avg_skills", ascending=True),
            x="avg_skills",
            y="role_category",
            orientation="h",
            title="Average Required Skills per Listing by Role",
            x_title="Mean Skills Listed",
            y_title="",
            text_auto=".1f",
            height=390,
            accent_color=PALETTE["accent_purple"],
        )
        _render_chart(fig_rate)

    display_summary = role_summary.copy()
    if "senior_share" in display_summary.columns and "is_senior" in df.columns:
        display_summary["senior_share"] = (display_summary["senior_share"] * 100).round(1)
    if "avg_rating" in display_summary.columns:
        display_summary["avg_rating"] = display_summary["avg_rating"].round(2)
    if "avg_skills" in display_summary.columns:
        display_summary["avg_skills"] = display_summary["avg_skills"].round(1)
    display_summary = display_summary.rename(
        columns={
            "role_category": "Role Category",
            "jobs": "Job Postings",
            "companies": "Unique Companies",
            "avg_rating": "Avg Company Rating",
            "avg_skills": "Avg Skills Count",
            "senior_share": "Senior Share (%)",
        }
    )
    st.dataframe(display_summary, width="stretch", hide_index=True)


def render_salary_analysis_section(df: pd.DataFrame) -> None:
    """Section 3: Salary Intelligence (strictly excludes undisclosed & zero salaries)."""
    render_section_header(
        "3. Salary Intelligence",
        "Disclosed Compensation Only (LPA)",
        subtitle="Compensation benchmarks, distributions, and percentile bands excluding undisclosed, unpaid, and zero-PA listings.",
    )
    if _empty_guard(df):
        return

    sal_df = df.loc[df["has_valid_salary"]].copy()
    total_n = len(df)
    disclosed_n = len(sal_df)
    excluded_n = total_n - disclosed_n

    if sal_df.empty:
        st.warning(
            f"All {total_n:,} filtered jobs have undisclosed or zero salary values. "
            "Adjust your filters or switch Salary Disclosure to view disclosed salaries."
        )
        return

    render_insight_box(
        f"Salary Transparency Guardrail: Metrics below are computed strictly on {disclosed_n:,} valid disclosed jobs "
        f"({disclosed_n / total_n * 100:.1f}% of active listings). "
        f"{excluded_n:,} undisclosed, unpaid, or zero-PA postings are excluded from all compensation math."
    )

    render_kpi_cards(
        [
            {
                "icon": "🧾",
                "label": "Disclosed Sample",
                "value": f"{disclosed_n:,}",
                "sub": f"{disclosed_n / total_n * 100:.1f}% of filtered jobs",
                "accent": PALETTE["accent_sky"],
            },
            {
                "icon": "💰",
                "label": "Median Salary",
                "value": f"₹{sal_df['salary_clean_lpa'].median():.1f} LPA",
                "sub": f"IQR: ₹{sal_df['salary_clean_lpa'].quantile(0.25):.1f}–{sal_df['salary_clean_lpa'].quantile(0.75):.1f} LPA",
                "accent": PALETTE["accent_emerald"],
            },
            {
                "icon": "📊",
                "label": "Mean Salary",
                "value": f"₹{sal_df['salary_clean_lpa'].mean():.1f} LPA",
                "sub": f"Std Dev: ₹{sal_df['salary_clean_lpa'].std():.1f} LPA",
                "accent": PALETTE["accent_blue"],
            },
            {
                "icon": "🚀",
                "label": "90th Percentile",
                "value": f"₹{sal_df['salary_clean_lpa'].quantile(0.90):.1f} LPA",
                "sub": f"Max Disclosed: ₹{sal_df['salary_clean_lpa'].max():.1f} LPA",
                "accent": PALETTE["accent_purple"],
            },
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        fig_hist = histogram_chart(
            sal_df,
            x="salary_clean_lpa",
            nbins=32,
            title="Midpoint Salary Distribution (LPA)",
            x_title="Salary Midpoint (LPA)",
            y_title="Disclosed Jobs",
            height=390,
        )
        _render_chart(fig_hist)

    with col2:
        if "role_category" in sal_df.columns:
            fig_box = box_chart(
                sal_df,
                x="role_category",
                y="salary_clean_lpa",
                title="Salary Distribution by Role Category (LPA)",
                x_title="",
                y_title="Salary Midpoint (LPA)",
                height=390,
            )
            _render_chart(fig_box)

    col3, col4 = st.columns(2)
    with col3:
        tier_order = [t for t in SALARY_TIER_ORDER if t != "Undisclosed"]
        tier_counts = (
            sal_df["salary_tier_clean"]
            .value_counts()
            .reindex(tier_order, fill_value=0)
            .reset_index()
        )
        tier_counts.columns = ["salary_tier", "job_count"]
        fig_tier = bar_chart(
            tier_counts,
            x="salary_tier",
            y="job_count",
            title="Disclosed Jobs by Salary Tier",
            x_title="Salary Tier",
            y_title="Disclosed Jobs",
            text_auto=",.0f",
            height=390,
            accent_color=PALETTE["accent_purple"],
        )
        _render_chart(fig_tier)

    with col4:
        if "experience_tier_clean" in sal_df.columns:
            exp_sal = (
                sal_df.groupby("experience_tier_clean", dropna=True)["salary_clean_lpa"]
                .agg(["median", "mean", "count"])
                .reset_index()
            )
            exp_sal["order"] = exp_sal["experience_tier_clean"].apply(
                lambda x: EXPERIENCE_TIER_ORDER.index(x) if x in EXPERIENCE_TIER_ORDER else 99
            )
            exp_sal = exp_sal.sort_values("order").rename(
                columns={"median": "Median LPA", "mean": "Mean LPA"}
            )
            fig_exp_sal = px.bar(
                exp_sal,
                x="experience_tier_clean",
                y=["Median LPA", "Mean LPA"],
                barmode="group",
                color_discrete_sequence=[PALETTE["accent_sky"], PALETTE["accent_purple"]],
                text_auto=".1f",
            )
            fig_exp_sal.update_layout(legend_title_text="")
            fig_exp_sal.update_xaxes(title_text="Experience Tier")
            fig_exp_sal.update_yaxes(title_text="Salary (LPA)")
            _render_chart(
                apply_dark_navy_theme(
                    fig_exp_sal,
                    title="Median vs Mean Salary by Experience Tier",
                    height=390,
                    show_legend=True,
                )
            )

    if "role_category" in sal_df.columns:
        sal_table = (
            sal_df.groupby("role_category")["salary_clean_lpa"]
            .agg(
                Disclosed_Jobs="count",
                Min_LPA="min",
                Q25_LPA=lambda s: s.quantile(0.25),
                Median_LPA="median",
                Mean_LPA="mean",
                Q75_LPA=lambda s: s.quantile(0.75),
                Max_LPA="max",
            )
            .reset_index()
            .sort_values("Median_LPA", ascending=False)
            .round(2)
        )
        st.dataframe(sal_table, width="stretch", hide_index=True)


def render_skills_analysis_section(df: pd.DataFrame) -> None:
    """Section 4: Skills Intelligence."""
    render_section_header(
        "4. Skills Intelligence",
        "Skill Demand, Domains & Compensation",
        subtitle="Most requested technical skills, domain clusters, role-specific skill frequency, and disclosed salary premiums.",
    )
    if _empty_guard(df):
        return

    exploded = explode_skills(df)
    if exploded.empty:
        st.info("No non-missing skill entries found in the filtered listings.")
        return

    unique_skills = int(exploded["skill_display"].nunique())
    jobs_with_skills = int((df["parsed_skills_count"] > 0).sum())
    avg_skills = float(df.loc[df["parsed_skills_count"] > 0, "parsed_skills_count"].mean()) if jobs_with_skills else 0.0
    top_sk = exploded["skill_display"].value_counts().index[0]
    top_sk_cnt = int(exploded["skill_display"].value_counts().iloc[0])

    render_insight_box(
        f"Skills Signal: Across {jobs_with_skills:,} jobs listing skills ({unique_skills:,} unique tokens; "
        f"avg {avg_skills:.1f} skills/job), '{top_sk}' leads demand with {top_sk_cnt:,} mentions."
    )

    top_n = st.slider("Top N Technical Skills to Display", min_value=10, max_value=35, value=20, step=5)

    col1, col2 = st.columns([1.3, 1])
    skills_chart_h = max(420, top_n * 21)
    with col1:
        top_skills = exploded["skill_display"].value_counts().head(top_n).reset_index()
        top_skills.columns = ["skill", "mentions"]
        fig_sk = bar_chart(
            top_skills.sort_values("mentions", ascending=True),
            x="mentions",
            y="skill",
            orientation="h",
            title=f"Top {top_n} Most Requested Technical Skills",
            x_title="Unique Jobs Requiring Skill",
            y_title="",
            text_auto=",.0f",
            height=skills_chart_h,
        )
        _render_chart(fig_sk)

    with col2:
        if "skill_domain" in df.columns:
            dom_counts = df["skill_domain"].dropna().value_counts().reset_index()
            dom_counts.columns = ["skill_domain", "job_count"]
            fig_dom = donut_chart(
                dom_counts,
                names="skill_domain",
                values="job_count",
                title=f"Skill Domain Share (Avg {avg_skills:.1f} Skills/Job)",
                height=skills_chart_h,
            )
            _render_chart(fig_dom)

    col3, col4 = st.columns(2)
    with col3:
        sal_sk = exploded.loc[exploded["has_valid_salary"] & exploded["salary_clean_lpa"].notna()]
        if not sal_sk.empty:
            sk_sal_stats = (
                sal_sk.groupby("skill_display")["salary_clean_lpa"]
                .agg(disclosed_jobs="count", median_lpa="median", mean_lpa="mean")
                .reset_index()
            )
            sk_sal_stats = (
                sk_sal_stats[sk_sal_stats["disclosed_jobs"] >= 10]
                .sort_values("median_lpa", ascending=False)
                .head(15)
            )
            if not sk_sal_stats.empty:
                fig_sk_sal = bar_chart(
                    sk_sal_stats.sort_values("median_lpa", ascending=True),
                    x="median_lpa",
                    y="skill_display",
                    orientation="h",
                    title="Highest-Paying Skills (Disclosed n ≥ 10)",
                    x_title="Median Salary (LPA)",
                    y_title="",
                    text_auto=".1f",
                    height=400,
                    accent_color=PALETTE["accent_purple"],
                )
                _render_chart(fig_sk_sal)
            else:
                st.info("Fewer than 10 disclosed salary observations per skill under current filters.")
        else:
            st.info("No disclosed salary records available for skill compensation analysis.")

    with col4:
        if "role_category" in exploded.columns:
            top12_names = exploded["skill_display"].value_counts().head(12).index.tolist()
            sub_exp = exploded[exploded["skill_display"].isin(top12_names)]
            piv = pd.crosstab(sub_exp["skill_display"], sub_exp["role_category"]).loc[top12_names]
            fig_sk_hm = heatmap_chart(
                piv,
                title="Top 12 Skills × Role Category Frequency",
                x_title="Role Category",
                y_title="Skill",
                height=400,
            )
            _render_chart(fig_sk_hm)


def render_experience_analysis_section(df: pd.DataFrame) -> None:
    """Section 5: Experience Analysis."""
    render_section_header(
        "5. Experience Analysis",
        "Career Tiers & Pay Progression",
        subtitle="Required experience distribution, entry-level accessibility, role seniority mix, and pay correlation.",
    )
    if _empty_guard(df):
        return

    top_tier = (
        df["experience_tier_clean"].mode().iloc[0]
        if "experience_tier_clean" in df.columns and df["experience_tier_clean"].notna().any()
        else "N/A"
    )
    entry_cnt = int(df["exp_min_clean"].fillna(99).le(1).sum()) if "exp_min_clean" in df.columns else 0
    render_insight_box(
        f"Experience Mix: '{top_tier}' is the dominant career band in this slice, while {entry_cnt:,} roles "
        f"({entry_cnt / len(df) * 100:.1f}%) accept ≤1 year minimum experience."
    )

    col1, col2 = st.columns(2)
    with col1:
        if "experience_tier_clean" in df.columns:
            exp_counts = df["experience_tier_clean"].value_counts().reset_index()
            exp_counts.columns = ["experience_tier", "job_count"]
            exp_counts["order"] = exp_counts["experience_tier"].apply(
                lambda x: EXPERIENCE_TIER_ORDER.index(x) if x in EXPERIENCE_TIER_ORDER else 99
            )
            exp_counts = exp_counts.sort_values("order")
            fig_exp = bar_chart(
                exp_counts,
                x="experience_tier",
                y="job_count",
                title="Job Demand by Experience Tier",
                x_title="Experience Tier",
                y_title="Postings",
                text_auto=",.0f",
                height=390,
            )
            _render_chart(fig_exp)

    with col2:
        if "exp_midpoint_yrs" in df.columns and df["exp_midpoint_yrs"].notna().any():
            valid_exp = df.dropna(subset=["exp_midpoint_yrs"])
            fig_exp_hist = histogram_chart(
                valid_exp,
                x="exp_midpoint_yrs",
                nbins=25,
                title="Midpoint Experience Distribution (Years)",
                x_title="Midpoint Required Experience (Years)",
                y_title="Listings",
                height=390,
            )
            _render_chart(fig_exp_hist)

    col3, col4 = st.columns(2)
    with col3:
        sal_exp = df.loc[
            df["has_valid_salary"] & df["salary_clean_lpa"].notna() & df["exp_midpoint_yrs"].notna()
        ].copy()
        if not sal_exp.empty:
            sample_scatter = sal_exp.sample(min(len(sal_exp), 2500), random_state=42)
            fig_sc = scatter_chart(
                sample_scatter,
                x="exp_midpoint_yrs",
                y="salary_clean_lpa",
                color="role_category" if "role_category" in sample_scatter.columns else None,
                hover_data=[
                    c
                    for c in ["job_title", "company_name", "city_clean", "experience_raw", "salary_raw"]
                    if c in sample_scatter.columns
                ],
                title=f"Experience vs Disclosed Salary (n={len(sal_exp):,})",
                x_title="Experience Midpoint (Years)",
                y_title="Salary Midpoint (LPA)",
                height=420,
            )
            fig_sc.update_layout(legend_title_text="", margin={"t": 112})
            _render_chart(fig_sc)
        else:
            st.info("No disclosed salary records with valid experience bounds under current filters.")

    with col4:
        if {"role_category", "experience_tier_clean"}.issubset(df.columns):
            piv_exp = pd.crosstab(df["role_category"], df["experience_tier_clean"])
            ordered_cols = [c for c in EXPERIENCE_TIER_ORDER if c in piv_exp.columns]
            piv_exp = piv_exp[ordered_cols]
            fig_exp_hm = heatmap_chart(
                piv_exp,
                title="Role Category × Experience Tier Matrix",
                x_title="Experience Tier",
                y_title="Role Category",
                height=420,
            )
            _render_chart(fig_exp_hm)

    if "is_fresher_friendly" in df.columns and "role_category" in df.columns:
        fresher_df = (
            df.assign(
                fresher_status=df["exp_min_clean"].fillna(99).le(1).map(
                    {True: "Entry / ≤1 Yr Min Exp", False: "2+ Yrs Required"}
                )
            )
            .groupby(["role_category", "fresher_status"])
            .size()
            .reset_index(name="count")
        )
        fig_fr = px.bar(
            fresher_df,
            x="role_category",
            y="count",
            color="fresher_status",
            barmode="group",
            color_discrete_sequence=[PALETTE["accent_emerald"], PALETTE["accent_blue"]],
            text_auto=",.0f",
        )
        fig_fr.update_layout(legend_title_text="")
        fig_fr.update_xaxes(title_text="")
        fig_fr.update_yaxes(title_text="Job Postings")
        _render_chart(
            apply_dark_navy_theme(
                fig_fr,
                title="Entry-Level Accessibility (Min Exp ≤ 1 Yr) by Role Category",
                height=390,
                show_legend=True,
            )
        )


def render_city_company_section(df: pd.DataFrame) -> None:
    """Section 6: Location & Company Analysis."""
    render_section_header(
        "6. Location & Company Analysis",
        "Regional Hubs & Top Employers",
        subtitle="City hiring concentration, geographic salary benchmarks, active employers, and company rating summaries.",
    )
    if _empty_guard(df):
        return

    top_city = (
        df["city_clean"].dropna().value_counts().index[0]
        if "city_clean" in df.columns and df["city_clean"].notna().any()
        else "N/A"
    )
    top_emp = (
        df["company_name"].dropna().value_counts().index[0]
        if "company_name" in df.columns and df["company_name"].notna().any()
        else "N/A"
    )
    render_insight_box(
        f"Regional & Employer Footprint: '{top_city}' leads hiring volume in this selection, "
        f"while '{top_emp}' has the highest number of active job listings."
    )

    col1, col2 = st.columns(2)
    with col1:
        if "city_clean" in df.columns:
            top_cities = df["city_clean"].dropna().value_counts().head(15).reset_index()
            top_cities.columns = ["city", "job_count"]
            fig_city = bar_chart(
                top_cities.sort_values("job_count", ascending=True),
                x="job_count",
                y="city",
                orientation="h",
                title="Top 15 Hiring Cities / Hubs",
                x_title="Job Postings",
                y_title="",
                text_auto=",.0f",
                height=400,
            )
            _render_chart(fig_city)

    with col2:
        if "city_clean" in df.columns:
            sal_city = df.loc[df["has_valid_salary"] & df["city_clean"].notna()]
            if not sal_city.empty:
                city_sal_stats = (
                    sal_city.groupby("city_clean")["salary_clean_lpa"]
                    .agg(disclosed_jobs="count", median_lpa="median", mean_lpa="mean")
                    .reset_index()
                )
                city_sal_stats = (
                    city_sal_stats[city_sal_stats["disclosed_jobs"] >= 5]
                    .sort_values("median_lpa", ascending=False)
                    .head(15)
                )
                if not city_sal_stats.empty:
                    fig_csal = bar_chart(
                        city_sal_stats.sort_values("median_lpa", ascending=True),
                        x="median_lpa",
                        y="city_clean",
                        orientation="h",
                        title="Top Cities by Median Disclosed Salary (n ≥ 5)",
                        x_title="Median Salary (LPA)",
                        y_title="",
                        text_auto=".1f",
                        height=400,
                        accent_color=PALETTE["accent_purple"],
                    )
                    _render_chart(fig_csal)
                else:
                    st.info("Insufficient disclosed salary samples per city (n ≥ 5) under current filters.")
            else:
                st.info("No disclosed salary listings under current filters.")

    col3, col4 = st.columns(2)
    with col3:
        if {"city_clean", "role_category"}.issubset(df.columns):
            top10_cities = df["city_clean"].dropna().value_counts().head(10).index.tolist()
            city_role_df = df[df["city_clean"].isin(top10_cities)]
            piv_cr = pd.crosstab(city_role_df["city_clean"], city_role_df["role_category"]).loc[top10_cities]
            fig_cr_hm = heatmap_chart(
                piv_cr,
                title="Top 10 Cities × Role Category Demand",
                x_title="Role Category",
                y_title="City",
                height=400,
            )
            _render_chart(fig_cr_hm)

    with col4:
        if "company_name" in df.columns:
            top_comp = (
                df.dropna(subset=["company_name"])
                .groupby("company_name")
                .agg(
                    job_count=("company_name", "count"),
                    avg_rating=("company_rating", "mean") if "company_rating" in df.columns else ("company_name", "count"),
                )
                .reset_index()
                .sort_values("job_count", ascending=False)
                .head(15)
            )
            fig_comp = bar_chart(
                top_comp.sort_values("job_count", ascending=True),
                x="job_count",
                y="company_name",
                orientation="h",
                title="Top 15 Hiring Companies by Active Listings",
                x_title="Open Positions",
                y_title="",
                text_auto=",.0f",
                height=400,
                accent_color=PALETTE["accent_sky"],
            )
            _render_chart(fig_comp)

    if "company_name" in df.columns:
        comp_tbl = (
            df.dropna(subset=["company_name"])
            .groupby("company_name")
            .agg(
                Open_Roles=("company_name", "count"),
                Avg_Rating=("company_rating", "mean") if "company_rating" in df.columns else ("company_name", "count"),
                Cities=("city_clean", "nunique") if "city_clean" in df.columns else ("company_name", "count"),
                Disclosed_Salaries=("has_valid_salary", "sum"),
                Median_LPA=("salary_clean_lpa", "median"),
            )
            .reset_index()
            .sort_values("Open_Roles", ascending=False)
            .head(25)
            .round(2)
        )
        comp_tbl = comp_tbl.rename(
            columns={
                "company_name": "Company Name",
                "Open_Roles": "Open Roles",
                "Avg_Rating": "Avg Rating",
                "Cities": "Cities Hiring",
                "Disclosed_Salaries": "Disclosed Salary Roles",
                "Median_LPA": "Median Salary (LPA)",
            }
        )
        st.dataframe(comp_tbl, width="stretch", hide_index=True)
