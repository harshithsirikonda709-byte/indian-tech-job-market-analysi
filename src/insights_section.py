"""Section 7 renderer: Business Insights integrated from Phase 8 JSON and Plotly charts."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

from src.config import INSIGHTS_JSON_PATH, INSIGHTS_MD_PATH, PALETTE
from src.data_loader import load_business_insights, load_chart_html, load_file_bytes
from src.styles import render_insight_box, render_kpi_cards, render_section_header


def _embed_chart(relative_path: str, height: int = 500) -> None:
    """Render a saved Plotly HTML chart inside a clean responsive iframe."""
    chart_html = load_chart_html(relative_path)
    if chart_html is None:
        st.warning(f"Chart file missing: `{relative_path}`")
        return
    st.iframe(chart_html, height=height)


def _render_finding_card(finding: dict[str, Any]) -> None:
    """Render a single evidence-based finding card in restrained SaaS dark navy styling."""
    title = html.escape(str(finding.get("title", "")))
    fid = html.escape(str(finding.get("id", "")))
    nums = html.escape(str(finding.get("supporting_numbers", "")))
    why = html.escape(str(finding.get("why_it_matters", "")))
    interp = html.escape(str(finding.get("practical_interpretation", "")))

    st.markdown(
        f"""
        <div style="
            background-color: {PALETTE['bg_card']};
            border: 1px solid {PALETTE['border']};
            border-left: 3px solid {PALETTE['accent_purple']};
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 2px 8px rgba(2, 6, 23, 0.3);
        ">
            <div style="color: {PALETTE['accent_violet']}; font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em;">
                Finding {fid}
            </div>
            <div style="color: {PALETTE['text_primary']}; font-size: 1.02rem; font-weight: 700; margin: 0.2rem 0 0.5rem 0;">
                {title}
            </div>
            <div style="color: #CBD5E1; font-size: 0.86rem; margin-bottom: 0.35rem; line-height: 1.5;">
                <strong>Supporting Numbers:</strong> {nums}
            </div>
            <div style="color: {PALETTE['text_secondary']}; font-size: 0.85rem; margin-bottom: 0.3rem; line-height: 1.5;">
                <strong>Why It Matters:</strong> {why}
            </div>
            <div style="color: #93C5FD; font-size: 0.85rem; line-height: 1.5;">
                <strong>Practical Interpretation:</strong> {interp}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_business_insights_section(snapshot_date: str | None = None) -> None:
    """Render Section 7: Business Insights backed strictly by reports/business_insights.json."""
    render_section_header(
        "7. Business Insights",
        "Phase 8 Intelligence • Historical Snapshot",
        subtitle="Executive synthesis, verified statistical findings, interactive visual reports, and career guidance.",
    )

    insights = load_business_insights()
    if not insights:
        st.error(
            "`reports/business_insights.json` was not found. "
            "Run `python -m src.phase8_analysis` to generate Phase 8 insights and charts."
        )
        return

    ds = insights.get("dataset_summary", {})
    dem = insights.get("job_demand_analysis", {})
    sal = insights.get("salary_analysis", {})
    sk = insights.get("skills_analysis", {})
    exp = insights.get("experience_analysis", {})
    ct = insights.get("city_analysis", {})
    co = insights.get("company_analysis", {})
    findings = insights.get("key_business_findings", [])

    snap_label = snapshot_date or "2025-06-10"
    total_records = ds.get("total_records", 0)
    disclosed_n = ds.get("valid_disclosed_salaries", 0)
    disclosed_pct = sal.get("disclosed_share_pct", 0.0)
    undisclosed_n = sal.get("undisclosed_excluded_count", 0)

    render_insight_box(
        f"Historical Snapshot Notice: These verified insights summarize {total_records:,} deduplicated "
        f"job postings captured on {snap_label} ({ds.get('source_file', 'data/final_dataset.csv')}). "
        f"Compensation findings use strictly the {disclosed_n:,} valid disclosed paid listings ({disclosed_pct}%), "
        f"excluding {undisclosed_n:,} undisclosed, unpaid, or zero-PA postings. "
        "Observed associations indicate statistical correlation rather than pure single-factor causation."
    )

    # Executive Summary & Report Downloads (vertically centered header + clean card)
    dl_col1, dl_col2, dl_col3 = st.columns([2.2, 1, 1], vertical_alignment="center")
    with dl_col1:
        st.markdown("### Executive Summary")
    with dl_col2:
        md_bytes = load_file_bytes(INSIGHTS_MD_PATH)
        if md_bytes is not None:
            st.download_button(
                label="⬇ Markdown Report",
                data=md_bytes,
                file_name="business_insights_report.md",
                mime="text/markdown",
                key="dl_insights_md",
                width="stretch",
            )
    with dl_col3:
        json_bytes = load_file_bytes(INSIGHTS_JSON_PATH)
        if json_bytes is not None:
            st.download_button(
                label="⬇ JSON Report",
                data=json_bytes,
                file_name="business_insights_report.json",
                mime="application/json",
                key="dl_insights_json",
                width="stretch",
            )

    top3_roles_share = dem.get("concentration", {}).get("top_3_role_categories_share_pct", 0.0)
    ov_sal = sal.get("overall", {})
    top_skill = sk.get("top_20_skills", [{}])[0]
    corr_info = sal.get("experience_vs_salary_correlation", {})
    top5_city_share = ct.get("top_5_cities_share_pct", 0.0)
    remote_hybrid_pct = ct.get("remote_hybrid_pct", 0.0)
    unique_comp = co.get("unique_companies", 0)
    top10_comp_share = co.get("top_10_companies_share_pct", 0.0)
    mid_tier = next(
        (t for t in exp.get("tier_distribution", []) if t.get("experience_tier") == "Mid (3-5 Yrs)"),
        {},
    )

    st.markdown(
        f"""
        <div style="
            background-color: {PALETTE['bg_card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 11px;
            padding: 0.9rem 1.15rem;
            margin: 0.35rem 0 0.95rem 0;
            color: #CBD5E1;
            font-size: 0.87rem;
            line-height: 1.62;
        ">
            <ul style="margin: 0; padding-left: 1.15rem;">
                <li><strong>Market Demand:</strong> Across <strong>{total_records:,}</strong> unique listings (<code>{dem.get('unique_job_titles', 0):,}</code> titles), <code>Data Scientist</code>, <code>Data Analyst</code>, and <code>Business Analyst</code> account for <strong>{top3_roles_share}%</strong> of postings.</li>
                <li><strong>Compensation Benchmark:</strong> Across <strong>{disclosed_n:,}</strong> valid disclosed roles, median salary is <strong>₹{ov_sal.get('median', 0)} LPA</strong> (mean <strong>₹{ov_sal.get('mean', 0)} LPA</strong>, IQR <strong>₹{ov_sal.get('q25', 0)}–₹{ov_sal.get('q75', 0)} LPA</strong>), showing strong positive correlation with experience (<code>r = {corr_info.get('pearson_r')}</code>, <code>rho = {corr_info.get('spearman_rho')}</code>).</li>
                <li><strong>Skills &amp; Experience:</strong> <strong>{html.escape(str(top_skill.get('skill', 'Python')))}</strong> leads at <strong>{top_skill.get('job_mentions', 0):,}</strong> unique jobs (<code>{top_skill.get('share_of_skilled_jobs_pct', 0)}%</code> of skilled postings), while <strong>Mid (3–5 Yrs)</strong> is the dominant experience tier (<strong>{mid_tier.get('job_count', 0):,}</strong> jobs / <strong>{mid_tier.get('share_pct', 0)}%</strong>).</li>
                <li><strong>Geography &amp; Employers:</strong> Top 5 city buckets represent <strong>{top5_city_share}%</strong> of demand (<code>{remote_hybrid_pct}%</code> Remote/Hybrid), and <strong>{unique_comp:,}</strong> unique employers show low concentration (top 10 = <strong>{top10_comp_share}%</strong>).</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_kpi_cards(
        [
            {
                "icon": "🎯",
                "label": "Top 3 Roles Share",
                "value": f"{top3_roles_share}%",
                "sub": f"{dem.get('unique_job_titles', 0):,} unique job titles",
                "accent": PALETTE["accent_blue"],
            },
            {
                "icon": "💰",
                "label": "Disclosed Median Pay",
                "value": f"₹{ov_sal.get('median', 0)} LPA",
                "sub": f"Mean ₹{ov_sal.get('mean', 0)} LPA • n = {disclosed_n:,} ({disclosed_pct}%)",
                "accent": PALETTE["accent_sky"],
            },
            {
                "icon": "📈",
                "label": "Exp–Salary Correlation",
                "value": f"r = {corr_info.get('pearson_r', 'N/A')}",
                "sub": f"Spearman rho = {corr_info.get('spearman_rho', 'N/A')} (n={corr_info.get('sample_n', 0):,})",
                "accent": PALETTE["accent_purple"],
            },
            {
                "icon": "🧠",
                "label": "#1 Technical Skill",
                "value": f"{top_skill.get('skill', 'Python')}",
                "sub": f"{top_skill.get('job_mentions', 0):,} jobs • AI/ML in {sk.get('ai_ml_skills', {}).get('share_of_skilled_jobs_pct', 0)}%",
                "accent": PALETTE["accent_indigo"],
            },
            {
                "icon": "🏙️",
                "label": "Top-5 Cities Share",
                "value": f"{top5_city_share}%",
                "sub": f"{remote_hybrid_pct}% Remote/Hybrid • {unique_comp:,} firms",
                "accent": PALETTE["accent_emerald"],
            },
        ]
    )

    st.markdown("### Domain Findings & Interactive Phase 8 Charts")
    sub_tabs = st.tabs(
        [
            "Job Demand",
            "Salary Insights",
            "Technical Skills",
            "Experience Insights",
            "City & Company Insights",
            f"All {len(findings)} Key Findings",
        ]
    )

    with sub_tabs[0]:
        role_rows = dem.get("role_distribution", [])
        if role_rows:
            lead_role = role_rows[0]
            render_insight_box(
                f"Job Demand Highlight: {lead_role['role_category']} leads with {lead_role['job_count']:,} postings "
                f"({lead_role['share_pct']}%), and {dem.get('posted_within_7_days_count', 0):,} listings "
                f"({dem.get('posted_within_7_days_pct', 0)}%) were posted within 7 days of the snapshot."
            )
        c1, c2 = st.columns(2)
        with c1:
            _embed_chart("reports/charts/01_role_demand_distribution.html", height=495)
        with c2:
            _embed_chart("reports/charts/02_top10_job_titles.html", height=495)

    with sub_tabs[1]:
        sal_roles = sal.get("by_role_category", [])
        top_sal_roles = ", ".join(
            f"{r['role_category']} (₹{r['median']} LPA, n={r['n']})" for r in sal_roles[:3]
        )
        render_insight_box(
            f"Salary Benchmark (Valid Disclosed n={disclosed_n:,}): Top median roles are {top_sal_roles}. "
            f"{ov_sal.get('outlier_count', 0)} listings ({ov_sal.get('outlier_share_pct', 0)}%) exceed the upper IQR fence "
            f"(₹{ov_sal.get('upper_outlier_fence', 0)} LPA), pulling mean pay above median."
        )
        c1, c2 = st.columns(2)
        with c1:
            _embed_chart("reports/charts/03_salary_distribution.html", height=495)
        with c2:
            _embed_chart("reports/charts/04_salary_by_role_category.html", height=495)
        _embed_chart("reports/charts/05_salary_vs_experience.html", height=495)

    with sub_tabs[2]:
        prog_n = sk.get("programming_languages", {}).get("jobs_mentioning_any_language", 0)
        prog_pct = sk.get("programming_languages", {}).get("share_of_skilled_jobs_pct", 0)
        ai_n = sk.get("ai_ml_skills", {}).get("jobs_mentioning_any_ai_ml", 0)
        ai_pct = sk.get("ai_ml_skills", {}).get("share_of_skilled_jobs_pct", 0)
        ds_n = sk.get("data_science_skills", {}).get("jobs_mentioning_any_ds_bi", 0)
        ds_pct = sk.get("data_science_skills", {}).get("share_of_skilled_jobs_pct", 0)
        web_n = sk.get("web_development_skills", {}).get("jobs_mentioning_any_web", 0)
        web_pct = sk.get("web_development_skills", {}).get("share_of_skilled_jobs_pct", 0)
        top_pair = sk.get("top_15_cooccurring_pairs", [{}])[0]
        render_insight_box(
            f"Skills Coverage ({sk.get('jobs_with_skills', 0):,} skilled listings; {sk.get('jobs_missing_skills', 0):,} missing): "
            f"Data Science/BI ({ds_n:,}; {ds_pct}%), Programming Languages ({prog_n:,}; {prog_pct}%), and AI/ML ({ai_n:,}; {ai_pct}%) "
            f"far exceed Web Dev tokens ({web_n:,}; {web_pct}%). Top pair: {top_pair.get('pair_label', '')} ({top_pair.get('cooccurrence_count', 0):,} jobs)."
        )
        _embed_chart("reports/charts/06_top20_skills_and_categories.html", height=615)
        _embed_chart("reports/charts/07_skill_cooccurrence_pairs.html", height=535)

    with sub_tabs[3]:
        render_insight_box(
            f"Experience Structure: Only {exp.get('strict_fresher_0_0_count', 0)} listings specify strict 0–0 Yrs, "
            f"while {exp.get('fresher_friendly_min_le_1yr_count', 0):,} ({exp.get('fresher_friendly_min_le_1yr_pct', 0)}%) "
            f"accept ≤1 Yr minimum experience. {exp.get('unparsed_or_missing_exp_count', 0)} unparsed/corrupted rows are isolated cleanly."
        )
        _embed_chart("reports/charts/08_experience_distribution_by_role.html", height=510)

    with sub_tabs[4]:
        rating_st = co.get("overall_rating_stats", {})
        render_insight_box(
            f"City & Employer Insights: {ct.get('hyderabad_sampling_note', '')} "
            f"Across {unique_comp:,} companies, average rating is {rating_st.get('mean', 0)}★ "
            f"and rating vs. disclosed salary correlation is r = {co.get('rating_vs_salary_pearson_r', 'N/A')} (negligible linear association)."
        )
        _embed_chart("reports/charts/09_city_demand_and_salary.html", height=500)
        _embed_chart("reports/charts/10_company_hiring_and_salary.html", height=575)

    with sub_tabs[5]:
        for finding in findings:
            _render_finding_card(finding)

    # Career Recommendations
    st.markdown("### Career Recommendations")
    st.caption(
        "Evidence-based guidance grounded in the historical snapshot above; statistical associations reflect observed market patterns rather than guaranteed causation."
    )

    jun_tier = next((e for e in sal.get("by_experience_tier", []) if e.get("experience_tier") == "Junior (0-2 Yrs)"), {})
    mid_sal_tier = next((e for e in sal.get("by_experience_tier", []) if e.get("experience_tier") == "Mid (3-5 Yrs)"), {})
    sen_tier = next((e for e in sal.get("by_experience_tier", []) if e.get("experience_tier") == "Senior (6-8 Yrs)"), {})
    lead_tier = next((e for e in sal.get("by_experience_tier", []) if e.get("experience_tier") == "Lead/Architect (9+ Yrs)"), {})
    top_roles_for_freshers = sorted(
        exp.get("by_role_category", []),
        key=lambda r: r.get("fresher_friendly_count", 0),
        reverse=True,
    )
    fresher_role_str = ", ".join(
        f"{r['role_category']} ({r['fresher_friendly_count']:,} roles / {r['fresher_friendly_pct']}%)"
        for r in top_roles_for_freshers[:3]
    )
    py_sql_pair = next(
        (p for p in sk.get("top_15_cooccurring_pairs", []) if p.get("pair_label") == "Python + SQL"),
        {},
    )
    ml_py_pair = next(
        (p for p in sk.get("top_15_cooccurring_pairs", []) if p.get("pair_label") == "Machine learning + Python"),
        {},
    )

    rec_col1, rec_col2 = st.columns(2)
    with rec_col1:
        st.markdown(
            f"""
            <div style="
                background-color: {PALETTE['bg_card']};
                border: 1px solid {PALETTE['border']};
                border-top: 3px solid {PALETTE['accent_blue']};
                border-radius: 12px;
                padding: 1.1rem 1.25rem;
                height: 100%;
                box-shadow: 0 2px 10px rgba(2, 6, 23, 0.3);
            ">
                <h4 style="color: {PALETTE['accent_sky']}; margin-top: 0;">For Freshers & Early-Career Candidates (0–2 Yrs)</h4>
                <ul style="color: #CBD5E1; font-size: 0.88rem; line-height: 1.58; padding-left: 1.15rem;">
                    <li><strong>Target ≤1 Yr & Junior Bands, Not Just 0–0 Yrs:</strong> Strict <code>0–0 Yrs</code> fresher listings total only <strong>{exp.get('strict_fresher_0_0_count', 0)}</strong> (0.16%), whereas <strong>{exp.get('fresher_friendly_min_le_1yr_count', 0):,}</strong> jobs ({exp.get('fresher_friendly_min_le_1yr_pct', 0)}%) accept ≤1 Yr minimum experience and <strong>{jun_tier.get('n', 0):,}</strong> disclosed Junior (0–2 Yrs) roles post a median of <strong>₹{jun_tier.get('median', 0)} LPA</strong>.</li>
                    <li><strong>Prioritize Highest Entry-Volume Tracks:</strong> Focus applications on {fresher_role_str}.</li>
                    <li><strong>Build the Python + SQL Core First:</strong> Python (<strong>{top_skill.get('job_mentions', 0):,}</strong> mentions) and SQL co-occur in <strong>{py_sql_pair.get('cooccurrence_count', 0):,}</strong> jobs, forming the baseline expected before specialized frameworks.</li>
                    <li><strong>Look Beyond Top-10 Employers:</strong> Top-10 companies account for only <strong>{top10_comp_share}%</strong> of demand; Small/Startup (&lt;100) buckets hold <strong>{next((s['share_pct'] for s in co.get('company_size_distribution', []) if 'Small' in s['company_size_bucket']), 0)}%</strong> of listings, and <strong>{ct.get('remote_hybrid_total', 0):,}</strong> Remote/Hybrid roles expand reach outside metro hubs.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with rec_col2:
        st.markdown(
            f"""
            <div style="
                background-color: {PALETTE['bg_card']};
                border: 1px solid {PALETTE['border']};
                border-top: 3px solid {PALETTE['accent_purple']};
                border-radius: 12px;
                padding: 1.1rem 1.25rem;
                height: 100%;
                box-shadow: 0 2px 10px rgba(2, 6, 23, 0.3);
            ">
                <h4 style="color: {PALETTE['accent_violet']}; margin-top: 0;">For Experienced Professionals (3+ Yrs)</h4>
                <ul style="color: #CBD5E1; font-size: 0.88rem; line-height: 1.58; padding-left: 1.15rem;">
                    <li><strong>Capitalize on Mid-to-Senior Demand Sweet Spot:</strong> Mid (3–5 Yrs) and Senior (6–8 Yrs) tiers together comprise <strong>{mid_tier.get('job_count', 0) + next((t.get('job_count', 0) for t in exp.get('tier_distribution', []) if t.get('experience_tier') == 'Senior (6-8 Yrs)'), 0):,}</strong> jobs, with disclosed medians advancing from <strong>₹{mid_sal_tier.get('median', 0)} LPA</strong> (Mid) to <strong>₹{sen_tier.get('median', 0)} LPA</strong> (Senior) and <strong>₹{lead_tier.get('median', 0)} LPA</strong> (Lead/Architect 9+ Yrs).</li>
                    <li><strong>Move Up the Role Compensation Curve:</strong> Data Scientist (<strong>₹{next((r['median'] for r in sal_roles if r['role_category'] == 'Data Scientist'), 0)} LPA</strong>) and Data Engineer (<strong>₹{next((r['median'] for r in sal_roles if r['role_category'] == 'Data Engineer'), 0)} LPA</strong>) lead median pay, while Data Scientist and ML Engineer both reach <strong>₹{next((r['p90'] for r in sal_roles if r['role_category'] == 'Data Scientist'), 0)} LPA</strong> at P90.</li>
                    <li><strong>Combine Python with Production ML / GenAI:</strong> <code>Machine learning + Python</code> is the #1 skill pair (<strong>{ml_py_pair.get('cooccurrence_count', 0):,}</strong> jobs), and AI/ML tokens appear in <strong>{ai_n:,}</strong> ({ai_pct}%) skilled listings.</li>
                    <li><strong>Benchmark Compensation Rigorously:</strong> Anchor negotiations on city- and role-specific disclosed medians (noting <strong>{disclosed_pct}%</strong> disclosure rate and negligible rating-to-salary correlation <code>r = {co.get('rating_vs_salary_pearson_r', 'N/A')}</code>) rather than headline averages or company star ratings.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
