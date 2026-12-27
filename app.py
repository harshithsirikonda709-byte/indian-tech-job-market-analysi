"""Main Streamlit application for Indian Tech Job Market Analysis."""

from __future__ import annotations

import html

import streamlit as st

from src.config import DASHBOARD_SECTIONS, EXPERIENCE_TIER_ORDER, PALETTE, SALARY_TIER_ORDER
from src.data_loader import (
    apply_filters,
    compute_kpis,
    load_dataset,
    prepare_download_csv,
)
from src.insights_section import render_business_insights_section
from src.sections import (
    render_city_company_section,
    render_experience_analysis_section,
    render_overview_section,
    render_role_analysis_section,
    render_salary_analysis_section,
    render_skills_analysis_section,
)
from src.styles import (
    inject_custom_css,
    render_hero_header,
    render_kpi_cards,
    render_sidebar_brand,
)


def _ordered_options(available: list[str], preferred_order: list[str]) -> list[str]:
    """Sort options according to preferred domain order while keeping extras."""
    rank = {name: i for i, name in enumerate(preferred_order)}
    return sorted(available, key=lambda x: (rank.get(x, 999), str(x)))


def main() -> None:
    """Entry point for the Streamlit Business Intelligence dashboard."""
    st.set_page_config(
        page_title="Indian Tech Job Market Analysis",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()

    try:
        df, status = load_dataset()
    except FileNotFoundError as exc:
        st.error(f"Dataset not found: {exc}")
        st.stop()

    snapshot_date = (
        str(df["scraped_at"].dropna().iloc[0])
        if "scraped_at" in df.columns and df["scraped_at"].notna().any()
        else None
    )

    # Precompute filter option lists strictly from real dataset values
    city_options = (
        df["city_clean"].dropna().value_counts().index.tolist()
        if "city_clean" in df.columns
        else []
    )
    category_options = (
        df["role_category"].dropna().value_counts().index.tolist()
        if "role_category" in df.columns
        else []
    )
    work_mode_options = (
        df["work_mode"].dropna().value_counts().index.tolist()
        if "work_mode" in df.columns
        else []
    )
    exp_tier_options = _ordered_options(
        df["experience_tier_clean"].dropna().unique().tolist()
        if "experience_tier_clean" in df.columns
        else [],
        EXPERIENCE_TIER_ORDER,
    )
    sal_tier_options = _ordered_options(
        df["salary_tier_clean"].dropna().unique().tolist()
        if "salary_tier_clean" in df.columns
        else [],
        SALARY_TIER_ORDER,
    )

    exp_max_bound = (
        float(df["exp_min_clean"].max(skipna=True))
        if "exp_min_clean" in df.columns and df["exp_min_clean"].notna().any()
        else 25.0
    )
    valid_sal_series = df.loc[df["has_valid_salary"], "salary_clean_lpa"].dropna()
    sal_min_bound = float(valid_sal_series.min()) if not valid_sal_series.empty else 0.0
    sal_max_bound = float(valid_sal_series.max()) if not valid_sal_series.empty else 100.0

    # Redesigned Sidebar (Single Clean Brand + Controls, No Duplicate Navigation)
    with st.sidebar:
        render_sidebar_brand()

        if st.button("↺ Reset All Filters", width="stretch"):
            for key in [
                "filter_cities",
                "filter_categories",
                "filter_work_modes",
                "filter_exp_tiers",
                "filter_exp_range",
                "filter_sal_mode",
                "filter_sal_tiers",
                "filter_sal_range",
            ]:
                st.session_state.pop(key, None)
            st.rerun()

        st.markdown('<div class="sidebar-group-title">Location & Work Mode</div>', unsafe_allow_html=True)
        selected_cities = st.multiselect(
            "City / Hub",
            options=city_options,
            default=[],
            key="filter_cities",
            placeholder="All Cities (40 hubs)",
        )
        selected_work_modes = st.multiselect(
            "Work Mode",
            options=work_mode_options,
            default=[],
            key="filter_work_modes",
            placeholder="On-site, Hybrid, Remote",
        )

        st.markdown('<div class="sidebar-group-title">Role & Experience</div>', unsafe_allow_html=True)
        selected_categories = st.multiselect(
            "Job Category",
            options=category_options,
            default=[],
            key="filter_categories",
            placeholder="All Role Categories",
        )
        selected_exp_tiers = st.multiselect(
            "Experience Tier",
            options=exp_tier_options,
            default=[],
            key="filter_exp_tiers",
            placeholder="All Experience Tiers",
        )
        exp_range = st.slider(
            "Minimum Experience (Years)",
            min_value=0.0,
            max_value=exp_max_bound,
            value=(0.0, exp_max_bound),
            step=1.0,
            key="filter_exp_range",
        )

        st.markdown('<div class="sidebar-group-title">Compensation Filters</div>', unsafe_allow_html=True)
        salary_disclosure_mode = st.radio(
            "Salary Disclosure",
            options=["All Jobs", "Disclosed Salaries Only", "Undisclosed Only"],
            index=0,
            key="filter_sal_mode",
        )
        selected_salary_tiers = st.multiselect(
            "Salary Tier",
            options=sal_tier_options,
            default=[],
            key="filter_sal_tiers",
            placeholder="All Salary Tiers",
        )
        salary_range = st.slider(
            "Salary Midpoint Range (LPA, Disclosed)",
            min_value=sal_min_bound,
            max_value=sal_max_bound,
            value=(sal_min_bound, sal_max_bound),
            step=0.5,
            key="filter_sal_range",
            help="Adjusting this range filters to listings with valid disclosed salaries inside the selected LPA bounds.",
        )

    # Filter dataframe & compute real KPIs
    filtered_df = apply_filters(
        df=df,
        selected_cities=selected_cities,
        selected_categories=selected_categories,
        selected_exp_tiers=selected_exp_tiers,
        exp_range=exp_range,
        salary_disclosure_mode=salary_disclosure_mode,
        selected_salary_tiers=selected_salary_tiers,
        salary_range=salary_range,
        full_salary_bounds=(sal_min_bound, sal_max_bound),
        selected_work_modes=selected_work_modes,
    )
    kpis = compute_kpis(filtered_df)

    with st.sidebar:
        st.markdown('<div class="sidebar-group-title">Data Export</div>', unsafe_allow_html=True)
        st.download_button(
            label=f"⬇ Download Filtered CSV ({len(filtered_df):,})",
            data=lambda: prepare_download_csv(filtered_df),
            file_name="indian_tech_jobs_filtered.csv",
            mime="text/csv",
            width="stretch",
        )

    # Dashboard Header
    render_hero_header(
        source_name=status.source_name,
        filtered_count=kpis["total_jobs"],
        total_count=status.total_raw_rows,
        snapshot_date=snapshot_date,
        disclosed_count=kpis["disclosed_count"],
    )

    # Dataset source status notice
    if status.cleaned_dataset_missing:
        st.markdown(
            f"""
            <div class="notice-banner">
                <strong>Cleaned Dataset Missing:</strong> <code>data/final_dataset.csv</code> was not found.
                Running directly on <code>{html.escape(status.source_name)}</code> ({status.total_raw_rows:,} rows × {status.total_columns} columns)
                with transparent runtime hygiene (no fabricated records).
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("Data Quality & Cleaning Requirements for data/final_dataset.csv", expanded=False):
            for note in status.missing_cleaned_notes:
                st.markdown(f"- {note}")
            if status.hygiene_applied:
                st.markdown("**Runtime Hygiene Applied Automatically:**")
                for item in status.hygiene_applied:
                    st.markdown(f"- {item}")
    else:
        st.markdown(
            f"""
            <div class="notice-banner-clean">
                <strong>Cleaned Dataset Active:</strong> <code>data/{html.escape(status.source_name)}</code>
                ({status.total_raw_rows:,} deduplicated records × {status.total_columns} columns • Undisclosed &amp; zero salaries excluded from compensation metrics).
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Dynamic Top KPI Cards
    median_str = f"₹{kpis['median_salary']:.1f} LPA" if kpis["median_salary"] is not None else "N/A"
    mean_str = f"₹{kpis['mean_salary']:.1f} LPA" if kpis["mean_salary"] is not None else "N/A"
    avg_exp_str = f"{kpis['avg_exp']:.1f} Yrs" if kpis["avg_exp"] is not None else "N/A"
    avg_rating_str = f"{kpis['avg_rating']:.2f} ★" if kpis["avg_rating"] is not None else "N/A"

    render_kpi_cards(
        [
            {
                "icon": "💼",
                "label": "Total Filtered Jobs",
                "value": f"{kpis['total_jobs']:,}",
                "sub": f"{kpis['unique_cities']} Cities • {kpis['remote_hybrid_pct']:.1f}% Remote/Hybrid",
                "accent": PALETTE["accent_blue"],
            },
            {
                "icon": "🏢",
                "label": "Hiring Companies",
                "value": f"{kpis['unique_companies']:,}",
                "sub": f"Avg Rating: {avg_rating_str}",
                "accent": PALETTE["accent_purple"],
            },
            {
                "icon": "💰",
                "label": "Median Salary (Disclosed)",
                "value": median_str,
                "sub": f"n = {kpis['disclosed_count']:,} ({kpis['disclosure_pct']:.1f}% disclosed)",
                "accent": PALETTE["accent_sky"],
            },
            {
                "icon": "📊",
                "label": "Mean Salary (Disclosed)",
                "value": mean_str,
                "sub": (
                    f"P90: ₹{kpis['p90_salary']:.1f} LPA"
                    if kpis["p90_salary"] is not None
                    else "Undisclosed excluded"
                ),
                "accent": PALETTE["accent_emerald"],
            },
            {
                "icon": "⏳",
                "label": "Avg Midpoint Experience",
                "value": avg_exp_str,
                "sub": "Corrupted & unparsed bounds excluded",
                "accent": PALETTE["accent_indigo"],
            },
        ]
    )

    # Top Download & Active Filter Scope Bar
    bar_left, bar_right = st.columns([3.3, 1])
    with bar_left:
        active_filters = []
        if selected_cities:
            active_filters.append(
                f"Cities: {', '.join(selected_cities[:3])}{'...' if len(selected_cities) > 3 else ''}"
            )
        if selected_categories:
            active_filters.append(
                f"Categories: {', '.join(selected_categories[:2])}{'...' if len(selected_categories) > 2 else ''}"
            )
        if selected_work_modes:
            active_filters.append(f"Mode: {', '.join(selected_work_modes)}")
        if selected_exp_tiers:
            active_filters.append(f"Exp Tiers: {len(selected_exp_tiers)}")
        if salary_disclosure_mode != "All Jobs":
            active_filters.append(salary_disclosure_mode)
        summary_text = (
            " | ".join(active_filters)
            if active_filters
            else "Showing full dataset (no filters applied)"
        )
        st.caption(f"Active Scope: {summary_text}")
    with bar_right:
        st.download_button(
            label="⬇ Export Filtered CSV",
            data=lambda: prepare_download_csv(filtered_df),
            file_name="indian_tech_jobs_filtered.csv",
            mime="text/csv",
            key="top_export_csv",
            width="stretch",
        )

    # 7 Interactive Dashboard Sections
    tabs = st.tabs(DASHBOARD_SECTIONS)
    with tabs[0]:
        render_overview_section(filtered_df, kpis)
    with tabs[1]:
        render_role_analysis_section(filtered_df)
    with tabs[2]:
        render_salary_analysis_section(filtered_df)
    with tabs[3]:
        render_skills_analysis_section(filtered_df)
    with tabs[4]:
        render_experience_analysis_section(filtered_df)
    with tabs[5]:
        render_city_company_section(filtered_df)
    with tabs[6]:
        render_business_insights_section(snapshot_date=snapshot_date)


if __name__ == "__main__":
    main()
