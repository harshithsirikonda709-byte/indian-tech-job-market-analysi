"""Reusable SaaS dark navy UI styling and HTML components."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

from src.config import APP_SUBTITLE, APP_TITLE, PALETTE


def inject_custom_css() -> None:
    """Inject refined dark navy, electric blue, and subtle purple SaaS CSS."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: {PALETTE["text_primary"]};
        }}

        h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
        }}

        .stApp {{
            background-color: {PALETTE["bg_primary"]};
            color: {PALETTE["text_primary"]};
            overflow-x: hidden;
        }}

        /* Sidebar Styling (Compact & Comfortable Without Excess Scrolling) */
        section[data-testid="stSidebar"] {{
            background-color: {PALETTE["bg_secondary"]};
            border-right: 1px solid {PALETTE["border"]};
        }}

        section[data-testid="stSidebar"] .block-container {{
            padding-top: 0.85rem;
            padding-bottom: 1rem;
        }}

        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{
            gap: 0.48rem;
        }}

        .sidebar-brand {{
            display: flex;
            align-items: center;
            gap: 0.65rem;
            background: {PALETTE["bg_card"]};
            border: 1px solid {PALETTE["border"]};
            border-left: 3px solid {PALETTE["accent_blue"]};
            border-radius: 10px;
            padding: 0.62rem 0.78rem;
            margin-bottom: 0.35rem;
        }}

        .sidebar-logo {{
            width: 32px;
            height: 32px;
            border-radius: 8px;
            background: rgba(59, 130, 246, 0.12);
            border: 1px solid rgba(139, 92, 246, 0.32);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}

        .sidebar-brand-title {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.9rem;
            font-weight: 700;
            color: {PALETTE["text_primary"]};
            line-height: 1.15;
        }}

        .sidebar-brand-sub {{
            font-size: 0.71rem;
            color: {PALETTE["text_secondary"]};
            margin-top: 0.08rem;
        }}

        .sidebar-group-title {{
            color: {PALETTE["accent_sky"]};
            font-size: 0.69rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin: 0.45rem 0 0.12rem 0;
            padding-bottom: 0.2rem;
            border-bottom: 1px solid {PALETTE["border"]};
        }}

        /* Main container */
        .block-container {{
            padding-top: 0.85rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }}

        /* Refined Dashboard Header */
        .hero-header {{
            background-color: {PALETTE["bg_secondary"]};
            border: 1px solid {PALETTE["border"]};
            border-top: 3px solid {PALETTE["accent_blue"]};
            border-radius: 12px;
            padding: 0.95rem 1.25rem;
            margin-bottom: 0.7rem;
            box-shadow: 0 2px 10px rgba(2, 6, 23, 0.35);
        }}

        .hero-top-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 0.45rem;
        }}

        .hero-eyebrow {{
            display: inline-flex;
            align-items: center;
            background: rgba(59, 130, 246, 0.12);
            color: {PALETTE["accent_sky"]};
            border: 1px solid rgba(59, 130, 246, 0.28);
            border-radius: 999px;
            padding: 0.14rem 0.65rem;
            font-size: 0.69rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }}

        .hero-meta-pills {{
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.4rem;
        }}

        .meta-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.25rem;
            background: {PALETTE["bg_card"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 7px;
            padding: 0.18rem 0.58rem;
            font-size: 0.72rem;
            color: {PALETTE["text_secondary"]};
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }}

        .meta-pill strong {{
            color: {PALETTE["text_primary"]};
            font-weight: 600;
        }}

        .meta-pill-purple {{
            border-color: rgba(139, 92, 246, 0.35);
            background: rgba(139, 92, 246, 0.10);
            color: #DDD6FE;
        }}

        .hero-title {{
            font-size: clamp(1.32rem, 2vw, 1.72rem);
            font-weight: 800;
            letter-spacing: -0.015em;
            color: {PALETTE["text_primary"]};
            margin: 0;
            line-height: 1.2;
        }}

        .hero-subtitle {{
            color: {PALETTE["text_secondary"]};
            font-size: 0.85rem;
            margin-top: 0.28rem;
            margin-bottom: 0;
            line-height: 1.4;
        }}

        /* Balanced KPI Grid: 5 equal cards on wide screens, symmetric 3+2 on laptop */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.75rem;
            margin-bottom: 0.85rem;
            width: 100%;
        }}

        .kpi-card {{
            background-color: {PALETTE["bg_card"]};
            border: 1px solid {PALETTE["border"]};
            border-left: 3px solid {PALETTE["accent_blue"]};
            border-radius: 11px;
            padding: 0.85rem 0.95rem;
            min-height: 104px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 2px 8px rgba(2, 6, 23, 0.28);
            min-width: 0;
        }}

        .kpi-card:hover {{
            background-color: {PALETTE["bg_card_hover"]};
            border-color: rgba(59, 130, 246, 0.38);
        }}

        .kpi-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.4rem;
            margin-bottom: 0.35rem;
        }}

        .kpi-label {{
            color: {PALETTE["text_secondary"]};
            font-size: 0.70rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.045em;
            line-height: 1.25;
        }}

        .kpi-icon {{
            width: 26px;
            height: 26px;
            border-radius: 7px;
            background: rgba(59, 130, 246, 0.12);
            border: 1px solid rgba(59, 130, 246, 0.22);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 0.82rem;
            flex-shrink: 0;
        }}

        .kpi-value {{
            color: {PALETTE["text_primary"]};
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: clamp(1.18rem, 1.5vw, 1.45rem);
            font-weight: 700;
            font-variant-numeric: tabular-nums;
            line-height: 1.15;
            margin-bottom: 0.22rem;
            overflow-wrap: anywhere;
        }}

        .kpi-sub {{
            color: {PALETTE["text_secondary"]};
            font-size: 0.73rem;
            font-weight: 500;
            line-height: 1.3;
        }}

        /* Section Header with Subtitle */
        .section-header {{
            background-color: {PALETTE["bg_secondary"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 11px;
            padding: 0.78rem 1rem;
            margin-top: 0.2rem;
            margin-bottom: 0.75rem;
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.55rem;
        }}

        .section-header h2 {{
            color: {PALETTE["text_primary"]};
            font-size: 1.12rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.25;
        }}

        .section-subtitle {{
            color: {PALETTE["text_secondary"]};
            font-size: 0.82rem;
            margin: 0.18rem 0 0 0;
            line-height: 1.4;
        }}

        .section-tag {{
            color: #C4B5FD;
            background: rgba(139, 92, 246, 0.12);
            border: 1px solid rgba(139, 92, 246, 0.28);
            border-radius: 7px;
            padding: 0.2rem 0.6rem;
            font-size: 0.73rem;
            font-weight: 600;
            white-space: nowrap;
        }}

        /* Banners & Insight Cards */
        .notice-banner {{
            background: rgba(245, 158, 11, 0.08);
            border: 1px solid rgba(245, 158, 11, 0.25);
            border-left: 3px solid {PALETTE["accent_amber"]};
            border-radius: 9px;
            padding: 0.52rem 0.85rem;
            margin-bottom: 0.75rem;
            font-size: 0.80rem;
            color: #FDE68A;
        }}

        .notice-banner-clean {{
            background: rgba(16, 185, 129, 0.07);
            border: 1px solid rgba(16, 185, 129, 0.22);
            border-left: 3px solid {PALETTE["accent_emerald"]};
            border-radius: 9px;
            padding: 0.48rem 0.85rem;
            margin-bottom: 0.75rem;
            font-size: 0.80rem;
            color: #A7F3D0;
        }}

        .insight-box {{
            background-color: {PALETTE["bg_card"]};
            border: 1px solid {PALETTE["border"]};
            border-left: 3px solid {PALETTE["accent_purple"]};
            border-radius: 9px;
            padding: 0.72rem 0.95rem;
            margin-bottom: 0.8rem;
            font-size: 0.84rem;
            color: #CBD5E1;
            line-height: 1.48;
        }}

        /* Primary Horizontal Tabs (Single Clear Navigation) */
        div[data-testid="stTabs"] [role="tablist"] {{
            flex-wrap: wrap;
            gap: 0.35rem;
            border-bottom: 1px solid {PALETTE["border"]};
            padding-bottom: 0.4rem;
            margin-bottom: 0.5rem;
        }}

        div[data-testid="stTabs"] button[role="tab"] {{
            background-color: {PALETTE["bg_card"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 8px;
            color: {PALETTE["text_secondary"]};
            padding: 0.38rem 0.75rem;
            font-weight: 600;
            font-size: 0.80rem;
        }}

        div[data-testid="stTabs"] button[role="tab"]:hover {{
            border-color: rgba(59, 130, 246, 0.42);
            color: {PALETTE["text_primary"]};
        }}

        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
            background-color: {PALETTE["accent_electric"]};
            color: #FFFFFF;
            border-color: {PALETTE["accent_blue"]};
        }}

        /* Buttons */
        div[data-testid="stDownloadButton"] button {{
            background-color: {PALETTE["accent_electric"]};
            color: #FFFFFF;
            border: 1px solid rgba(59, 130, 246, 0.5);
            border-radius: 8px;
            font-weight: 600;
            font-size: 0.82rem;
            width: 100%;
        }}

        div[data-testid="stDownloadButton"] button:hover {{
            background-color: #1D4ED8;
            border-color: {PALETTE["accent_sky"]};
        }}

        div[data-testid="stButton"] button {{
            background-color: {PALETTE["bg_card"]};
            color: {PALETTE["text_primary"]};
            border: 1px solid rgba(139, 92, 246, 0.35);
            border-radius: 8px;
            font-weight: 600;
            font-size: 0.80rem;
        }}

        div[data-testid="stButton"] button:hover {{
            background-color: rgba(139, 92, 246, 0.14);
            border-color: {PALETTE["accent_purple"]};
        }}

        /* Responsive KPI Breakpoints:
           - >= 1280px: 5 equal cards in 1 row
           - 769px..1279px (Laptop with sidebar): Symmetric 3+2 full-row fill (no orphan card)
           - 481px..768px (Tablet): 2+2+1 full-width bottom card
           - <= 480px (Mobile): 1 column
        */
        @media (max-width: 1279px) {{
            .kpi-grid {{
                grid-template-columns: repeat(6, minmax(0, 1fr));
            }}
            .kpi-grid .kpi-card:nth-child(-n+3) {{
                grid-column: span 2;
            }}
            .kpi-grid .kpi-card:nth-child(n+4) {{
                grid-column: span 3;
            }}
            /* When a 4-card KPI grid (e.g., Salary section) renders on laptop, use 2x2 */
            .kpi-grid-4 .kpi-card:nth-child(n) {{
                grid-column: span 3;
            }}
        }}

        @media (max-width: 768px) {{
            .block-container {{
                padding-left: 0.85rem;
                padding-right: 0.85rem;
            }}
            .hero-header {{
                padding: 0.85rem 1rem;
            }}
            .kpi-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
            .kpi-grid .kpi-card:nth-child(n) {{
                grid-column: span 1;
            }}
            .kpi-grid .kpi-card:nth-child(5):last-child {{
                grid-column: 1 / -1;
            }}
        }}

        @media (max-width: 480px) {{
            .kpi-grid {{
                grid-template-columns: 1fr;
            }}
            .kpi-grid .kpi-card:nth-child(n) {{
                grid-column: span 1;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand() -> None:
    """Render a clean SaaS project identity & SVG logo block inside the sidebar."""
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="12" width="4" height="8" rx="1.2" fill="#38BDF8"/>
                    <rect x="10" y="7" width="4" height="13" rx="1.2" fill="#3B82F6"/>
                    <rect x="17" y="4" width="4" height="16" rx="1.2" fill="#8B5CF6"/>
                </svg>
            </div>
            <div>
                <div class="sidebar-brand-title">Indian Tech BI</div>
                <div class="sidebar-brand-sub">Job Market Intelligence Suite</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_header(
    source_name: str,
    filtered_count: int,
    total_count: int,
    snapshot_date: str | None = None,
    disclosed_count: int | None = None,
) -> None:
    """Render the refined dashboard header with aligned metadata pills."""
    snap_pill = (
        f'<span class="meta-pill meta-pill-purple">Snapshot: <strong>{html.escape(snapshot_date)}</strong></span>'
        if snapshot_date
        else ""
    )
    sal_pill = (
        f'<span class="meta-pill">Disclosed Pay: <strong>{disclosed_count:,}</strong></span>'
        if disclosed_count is not None
        else ""
    )
    st.markdown(
        f"""
        <div class="hero-header">
            <div class="hero-top-row">
                <span class="hero-eyebrow">Business Intelligence Platform</span>
                <div class="hero-meta-pills">
                    <span class="meta-pill">Records: <strong>{filtered_count:,} / {total_count:,}</strong></span>
                    <span class="meta-pill">Source: <strong>{html.escape(source_name)}</strong></span>
                    {snap_pill}
                    {sal_pill}
                </div>
            </div>
            <h1 class="hero-title">{html.escape(APP_TITLE)}</h1>
            <p class="hero-subtitle">{html.escape(APP_SUBTITLE)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(cards: list[dict[str, Any]]) -> None:
    """Render balanced responsive KPI cards with icons, accent borders, and tabular figures."""
    cards_html = []
    for card in cards:
        accent = card.get("accent", PALETTE["accent_blue"])
        icon = html.escape(str(card.get("icon", "📊")))
        label = html.escape(str(card["label"]))
        value = html.escape(str(card["value"]))
        sub = html.escape(str(card.get("sub", "")))
        cards_html.append(
            f'<div class="kpi-card" style="border-left-color: {accent};">'
            f'  <div class="kpi-header">'
            f'    <span class="kpi-label">{label}</span>'
            f'    <span class="kpi-icon">{icon}</span>'
            f'  </div>'
            f'  <div class="kpi-value">{value}</div>'
            f'  <div class="kpi-sub">{sub}</div>'
            f'</div>'
        )
    grid_class = "kpi-grid kpi-grid-4" if len(cards) == 4 else "kpi-grid"
    # If 4-card grid on wide screen, ensure 4 equal columns cleanly
    inline_style = ' style="grid-template-columns: repeat(4, minmax(0, 1fr));"' if len(cards) == 4 else ""
    st.markdown(f'<div class="{grid_class}"{inline_style}>{"".join(cards_html)}</div>', unsafe_allow_html=True)


def render_section_header(title: str, tag: str, subtitle: str = "") -> None:
    """Render a structured section heading with subtitle and badge."""
    sub_html = (
        f'<p class="section-subtitle">{html.escape(subtitle)}</p>'
        if subtitle
        else ""
    )
    st.markdown(
        f"""
        <div class="section-header">
            <div>
                <h2>{html.escape(title)}</h2>
                {sub_html}
            </div>
            <span class="section-tag">{html.escape(tag)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight_box(text: str) -> None:
    """Render a clean insight callout card."""
    st.markdown(f'<div class="insight-box">{html.escape(text)}</div>', unsafe_allow_html=True)
