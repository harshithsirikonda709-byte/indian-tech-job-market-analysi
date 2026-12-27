"""Reusable Plotly chart builders styled for a clean dark navy & electric blue SaaS UI."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import BLUE_CONTINUOUS_SCALE, CHART_COLORS, PALETTE


def apply_dark_navy_theme(
    fig: go.Figure,
    title: str = "",
    height: int = 390,
    show_legend: bool | None = None,
    legend_bottom: bool = False,
) -> go.Figure:
    """Apply consistent dark navy SaaS styling with collision-free title and legend placement."""
    has_legend = bool(show_legend)
    if legend_bottom:
        top_margin = 58 if title else 24
        bottom_margin = 92 if has_legend else 24
        legend_cfg = {
            "orientation": "h",
            "yanchor": "top",
            "y": -0.08,
            "xanchor": "center",
            "x": 0.5,
            "bgcolor": "rgba(12, 22, 41, 0.78)",
            "bordercolor": "rgba(148, 163, 184, 0.16)",
            "borderwidth": 1,
            "font": {"color": PALETTE["text_primary"], "size": 11},
        }
    else:
        top_margin = (92 if has_legend else 54) if title else (46 if has_legend else 22)
        bottom_margin = 24
        legend_cfg = {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.03,
            "xanchor": "left",
            "x": 0.0,
            "bgcolor": "rgba(12, 22, 41, 0.78)",
            "bordercolor": "rgba(148, 163, 184, 0.16)",
            "borderwidth": 1,
            "font": {"color": PALETTE["text_primary"], "size": 11},
        }

    layout_kwargs: dict = {
        "template": "plotly_dark",
        "title": {
            "text": f"<b>{title}</b>" if title else "",
            "font": {"size": 14, "color": PALETTE["text_primary"], "family": "Plus Jakarta Sans, Inter, sans-serif"},
            "x": 0.01,
            "xanchor": "left",
            "y": 0.96,
            "yanchor": "top",
            "pad": {"b": 12},
        },
        "height": height,
        "paper_bgcolor": PALETTE["bg_secondary"],
        "plot_bgcolor": PALETTE["bg_primary"],
        "font": {"color": PALETTE["text_secondary"], "family": "Inter, sans-serif", "size": 12},
        "margin": {"l": 18, "r": 18, "t": top_margin, "b": bottom_margin},
        "legend": legend_cfg,
        "hoverlabel": {
            "bgcolor": "#0F1E3A",
            "bordercolor": PALETTE["accent_sky"],
            "font": {"color": "#F8FAFC", "size": 12},
        },
    }
    if show_legend is not None:
        layout_kwargs["showlegend"] = show_legend
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(
        automargin=True,
        gridcolor="rgba(148, 163, 184, 0.10)",
        zerolinecolor="rgba(148, 163, 184, 0.18)",
        tickfont={"color": PALETTE["text_secondary"], "size": 11},
        title_font={"color": PALETTE["text_primary"], "size": 12},
    )
    fig.update_yaxes(
        automargin=True,
        gridcolor="rgba(148, 163, 184, 0.10)",
        zerolinecolor="rgba(148, 163, 184, 0.18)",
        tickfont={"color": PALETTE["text_secondary"], "size": 11},
        title_font={"color": PALETTE["text_primary"], "size": 12},
    )
    return fig


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    orientation: str = "v",
    color: str | None = None,
    text_auto: str | bool = ".2s",
    height: int = 390,
    x_title: str = "",
    y_title: str = "",
    accent_color: str | None = None,
) -> go.Figure:
    """Create a themed bar chart with clean borders and readable labels."""
    fig = px.bar(
        df,
        x=x,
        y=y,
        orientation=orientation,
        color=color,
        color_discrete_sequence=CHART_COLORS,
        text_auto=text_auto,
    )
    if color is None:
        fill = accent_color or PALETTE["accent_blue"]
        fig.update_traces(
            marker_color=fill,
            marker_line_color="rgba(255, 255, 255, 0.12)",
            marker_line_width=0.8,
        )
    fig.update_traces(textposition="outside" if orientation == "v" else "auto", cliponaxis=False)
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    return apply_dark_navy_theme(fig, title=title, height=height, show_legend=bool(color))


def donut_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str,
    height: int = 390,
) -> go.Figure:
    """Create a themed donut chart with bottom legend and readable slice percentages."""
    fig = px.pie(
        df,
        names=names,
        values=values,
        hole=0.58,
        color_discrete_sequence=CHART_COLORS,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="<b>%{label}</b><br>Jobs: %{value:,}<br>Share: %{percent}<extra></extra>",
        marker={"line": {"color": PALETTE["bg_primary"], "width": 2}},
    )
    return apply_dark_navy_theme(fig, title=title, height=height, show_legend=True, legend_bottom=True)


def histogram_chart(
    df: pd.DataFrame,
    x: str,
    title: str,
    nbins: int = 30,
    color: str | None = None,
    x_title: str = "",
    y_title: str = "Job Count",
    height: int = 390,
) -> go.Figure:
    """Create a themed histogram."""
    fig = px.histogram(
        df,
        x=x,
        nbins=nbins,
        color=color,
        color_discrete_sequence=CHART_COLORS,
        opacity=0.90,
    )
    if color is None:
        fig.update_traces(
            marker_color=PALETTE["accent_sky"],
            marker_line_color=PALETTE["bg_primary"],
            marker_line_width=0.8,
        )
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    return apply_dark_navy_theme(fig, title=title, height=height, show_legend=bool(color))


def box_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str | None = None,
    x_title: str = "",
    y_title: str = "",
    height: int = 390,
) -> go.Figure:
    """Create a themed box plot for compensation distributions."""
    fig = px.box(
        df,
        x=x,
        y=y,
        color=color or x,
        color_discrete_sequence=CHART_COLORS,
        points="outliers",
    )
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    return apply_dark_navy_theme(fig, title=title, height=height, show_legend=False)


def heatmap_chart(
    pivot_df: pd.DataFrame,
    title: str,
    x_title: str = "",
    y_title: str = "",
    height: int = 400,
    fmt: str = ",d",
) -> go.Figure:
    """Create a dark-navy blue/purple heatmap from a pivoted matrix."""
    fig = go.Figure(
        data=go.Heatmap(
            z=pivot_df.values,
            x=pivot_df.columns.astype(str).tolist(),
            y=pivot_df.index.astype(str).tolist(),
            colorscale=BLUE_CONTINUOUS_SCALE,
            text=pivot_df.values,
            texttemplate=f"%{{text:{fmt}}}",
            textfont={"color": "#F8FAFC", "size": 11},
            hoverongaps=False,
            colorbar={"title": "Jobs", "tickfont": {"color": PALETTE["text_secondary"]}},
        )
    )
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    return apply_dark_navy_theme(fig, title=title, height=height, show_legend=False)


def scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str | None = None,
    hover_data: list[str] | None = None,
    x_title: str = "",
    y_title: str = "",
    height: int = 400,
) -> go.Figure:
    """Create a themed scatter plot."""
    fig = px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        hover_data=hover_data,
        color_discrete_sequence=CHART_COLORS,
        opacity=0.76,
    )
    fig.update_traces(marker={"size": 7, "line": {"width": 0.4, "color": PALETTE["bg_primary"]}})
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    return apply_dark_navy_theme(fig, title=title, height=height, show_legend=bool(color))
