"""Configuration, paths, palette, and theme constants for the dashboard."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CLEANED_DATASET_PATH = DATA_DIR / "final_dataset.csv"
RAW_DATASET_PATH = DATA_DIR / "indian_tech_jobs_2026.csv"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
INSIGHTS_JSON_PATH = REPORTS_DIR / "business_insights.json"
INSIGHTS_MD_PATH = REPORTS_DIR / "business_insights.md"

APP_TITLE = "Indian Tech Job Market Analysis"
APP_SUBTITLE = (
    "Enterprise Business Intelligence Dashboard • Job Demand, Compensation Benchmarks, "
    "Skill Stacks, Experience & Regional Hiring"
)

# Deep Navy + Electric Blue + Subtle Purple SaaS Palette
PALETTE = {
    "bg_primary": "#070E1B",
    "bg_secondary": "#0C1629",
    "bg_card": "#111E36",
    "bg_card_hover": "#162644",
    "border": "rgba(148, 163, 184, 0.16)",
    "border_strong": "rgba(59, 130, 246, 0.35)",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "accent_blue": "#3B82F6",
    "accent_electric": "#2563EB",
    "accent_sky": "#38BDF8",
    "accent_purple": "#8B5CF6",
    "accent_violet": "#A78BFA",
    "accent_cyan": "#06B6D4",
    "accent_indigo": "#6366F1",
    "accent_emerald": "#10B981",
    "accent_amber": "#F59E0B",
    "accent_rose": "#F43F5E",
}

CHART_COLORS = [
    "#3B82F6",  # Electric Blue
    "#38BDF8",  # Sky Blue
    "#8B5CF6",  # Subtle Purple
    "#06B6D4",  # Cyan
    "#6366F1",  # Indigo
    "#A78BFA",  # Soft Violet
    "#10B981",  # Emerald
    "#60A5FA",  # Light Blue
    "#F59E0B",  # Amber
    "#2DD4BF",  # Teal
]

BLUE_CONTINUOUS_SCALE = [
    [0.0, "#0D1B35"],
    [0.35, "#1E40AF"],
    [0.7, "#3B82F6"],
    [1.0, "#7C3AED"],
]

EXPERIENCE_TIER_ORDER = [
    "Fresher",
    "Junior (0-2 Yrs)",
    "Mid (3-5 Yrs)",
    "Senior (6-8 Yrs)",
    "Lead/Architect (9+ Yrs)",
    "Unknown / Unparsed",
]

SALARY_TIER_ORDER = [
    "Entry (<3 LPA)",
    "Junior (3-6 LPA)",
    "Mid (6-10 LPA)",
    "Senior (10-20 LPA)",
    "Leadership (20+ LPA)",
    "Undisclosed",
]

DASHBOARD_SECTIONS = [
    "📊 1. Overview",
    "💼 2. Job Market Analysis",
    "💰 3. Salary Intelligence",
    "🧠 4. Skills Intelligence",
    "📈 5. Experience Analysis",
    "🏙️ 6. Location & Company Analysis",
    "💡 7. Business Insights",
]
