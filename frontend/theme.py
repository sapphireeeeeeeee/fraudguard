"""Mint-chocolate look for FraudGuard AI (styling only)."""

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

PAGE = "#DDF5EA"
CARD = "#FFFFFF"
BORDER = "#B5E0CE"
CHOCOLATE = "#3B241C"
BUTTON = "#4A2C20"
BUTTON_HOVER = "#63402F"
MUTED = "#6E5348"
MINT = "#A8E6CF"
GREEN = "#237A5E"
CARAMEL = "#C98A2E"
ORANGE = "#C9622E"
BERRY = "#B83A4B"

# Chart colours: only mint and chocolate shades
CHART_MINT = "#7FD6B2"
CHART_DEEP_MINT = "#2F9473"
CHART_MILK_CHOC = "#A6715A"
CHART_DARK_CHOC = "#4A2C20"

RISK_COLORS = {
    "LOW": CHART_MINT,
    "MEDIUM": CHART_MILK_CHOC,
    "HIGH": CHART_DARK_CHOC,
}
ACTION_COLORS = {
    "APPROVE": CHART_MINT,
    "MONITOR": CHART_DEEP_MINT,
    "REVIEW": CHART_MILK_CHOC,
    "BLOCK": CHART_DARK_CHOC,
}
MATRIX_SCALE = ["#EAF8F2", CHART_MINT, CHART_DEEP_MINT]

CSS = f"""
<style>
.block-container {{ max-width: 1200px; padding-top: 3.5rem; padding-bottom: 3rem; }}
h1, h2, h3 {{ color: {CHOCOLATE}; letter-spacing: -0.01em; }}
h1 {{ font-weight: 700; }}
[data-testid="stCaptionContainer"] {{ color: {MUTED}; }}
hr {{ border-color: {BORDER}; }}
header[data-testid="stHeader"] {{ background: {PAGE}; }}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background: {CHOCOLATE};
}}
section[data-testid="stSidebar"] :is(h1, p, span, svg) {{ color: {PAGE}; }}
section[data-testid="stSidebar"] h1 {{
    font-size: 2.1rem !important;
    font-weight: 800;
    line-height: 1.2;
}}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{ font-size: 1rem; }}
section[data-testid="stSidebar"] hr {{ border-color: {BUTTON_HOVER}; }}
section[data-testid="stSidebar"] [data-testid="stAlert"] > div {{ background: {BUTTON}; }}
section[data-testid="stSidebar"] [role="radiogroup"] {{ gap: 0.25rem; }}
section[data-testid="stSidebar"] [role="radiogroup"] label {{
    width: 100%;
    padding: 0.5rem 0.75rem;
    border-radius: 10px;
}}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: {BUTTON}; }}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: {BUTTON_HOVER};
    box-shadow: inset 3px 0 0 {MINT};
}}

/* Site title */
section[data-testid="stSidebar"] h1 {{
    font-size: 2.6rem;
    font-weight: 800;
    line-height: 1.15;
}}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ opacity: 1; }}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{ font-size: 0.95rem; }}

/* Readable captions and no white box inside charts */
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {{ opacity: 1 !important; color: {MUTED} !important; }}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{ color: {PAGE} !important; }}
.js-plotly-plot .bglayer .bg {{ fill-opacity: 0 !important; }}

/* Metric cards */
[data-testid="stMetric"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 14px;
    padding: 1rem 1.25rem;
    height: 100%;
}}
[data-testid="stMetricLabel"] {{ color: {MUTED}; }}
[data-testid="stMetricValue"] {{ color: {GREEN}; font-size: 1.75rem; }}

/* Primary button */
button[kind="primary"], [data-testid="stBaseButton-primary"] {{
    background: {BUTTON};
    border: none;
    border-radius: 999px;
    font-weight: 600;
}}
button[kind="primary"] p, [data-testid="stBaseButton-primary"] p {{ color: {PAGE}; }}
button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {{ background: {BUTTON_HOVER}; }}

/* Charts, tables, alerts */
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {{
    border: 1px solid {BORDER};
    border-radius: 14px;
    overflow: hidden;
}}
[data-testid="stAlert"] > div {{ border-radius: 12px; }}
</style>
"""


def apply_theme():
    """Add the CSS and register the 'mint_cocoa' chart template."""
    st.markdown(CSS, unsafe_allow_html=True)

    template = go.layout.Template(pio.templates["plotly_white"])
    template.layout.update(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=CHOCOLATE),
        colorway=[CHART_DEEP_MINT, CHART_DARK_CHOC, CHART_MILK_CHOC, CHART_MINT],
        margin=dict(l=40, r=30, t=60, b=40),
        xaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER),
        yaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER),
    )
    pio.templates["mint_cocoa"] = template
    # Plotly Express picks trace colours when a chart is created
    pio.templates.default = "mint_cocoa"
