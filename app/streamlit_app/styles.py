"""CSS helpers for the local Streamlit workspace."""

from app.streamlit_app import theme


def build_page_css() -> str:
    return f"""
    <style>
    .stApp {{
        color: {theme.TEXT_PRIMARY};
        background: linear-gradient(180deg, {theme.PAGE_BACKGROUND} 0%, {theme.PAGE_BACKGROUND_ALT} 100%);
    }}
    .stApp, .stApp p, .stApp label, .stApp span, .stApp div, .stMarkdown, .stText {{
        color: {theme.TEXT_PRIMARY};
    }}
    .stMarkdown h1,
    .stMarkdown h2,
    .stMarkdown h3,
    .stMarkdown h4,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{
        color: {theme.BRAND_DARK};
        font-weight: 800;
        letter-spacing: 0.01em;
    }}
    .stCaption, .st-emotion-cache, small {{
        color: {theme.TEXT_MUTED};
    }}
    [data-testid="stSidebar"] {{
        background: {theme.SURFACE};
        border-right: 1px solid {theme.SURFACE_BORDER};
    }}
    [data-testid="stMetric"] {{
        background: {theme.SURFACE};
        border: 1px solid {theme.SURFACE_BORDER};
        border-radius: 12px;
        padding: 0.45rem 0.6rem;
    }}
    [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
        color: {theme.TEXT_PRIMARY};
        font-weight: 700;
    }}
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
    }}
    [data-testid="stExpander"] {{
        border: 1px solid {theme.SURFACE_BORDER};
        border-radius: 12px;
        background: {theme.SURFACE};
        margin-bottom: 0.65rem;
    }}
    [data-testid="stExpander"] details {{
        border-radius: 12px;
        overflow: hidden;
    }}
    [data-testid="stExpander"] summary {{
        background: {theme.BRAND_LIGHT};
        color: {theme.TEXT_PRIMARY};
        font-weight: 800;
        padding: 0.45rem 0.75rem;
    }}
    [data-testid="stExpander"] summary:hover {{
        background: {theme.CHIP_BG};
    }}
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span {{
        color: {theme.TEXT_PRIMARY} !important;
        font-weight: 800 !important;
    }}
    [data-testid="stExpander"] summary svg {{
        color: {theme.BRAND_DARK} !important;
    }}
    [data-testid="stExpander"] details[open] > summary {{
        border-bottom: 1px solid {theme.SURFACE_BORDER};
    }}
    [data-testid="stExpander"] details > div {{
        background: {theme.SURFACE};
    }}
    button[data-baseweb="tab"] {{
        color: {theme.TEXT_PRIMARY} !important;
        font-weight: 700;
        background: {theme.SURFACE};
        border: 1px solid {theme.SURFACE_BORDER};
        border-radius: 8px 8px 0 0;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        background: {theme.BRAND_LIGHT};
    }}
    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stDateInput input,
    .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div,
    [data-testid="stDataFrame"] {{
        background: {theme.SURFACE} !important;
        color: {theme.TEXT_PRIMARY} !important;
        border: 1px solid {theme.SURFACE_BORDER} !important;
        border-radius: 10px;
    }}
    .stButton button,
    .stDownloadButton button,
    [data-testid="baseButton-secondary"] {{
        background: {theme.SURFACE} !important;
        color: {theme.TEXT_PRIMARY} !important;
        border: 1px solid {theme.SURFACE_BORDER} !important;
        font-weight: 700;
    }}
    [data-testid="baseButton-primary"] {{
        background: {theme.BRAND_MID} !important;
        color: #ffffff !important;
        border: 1px solid {theme.BRAND_MID} !important;
        font-weight: 800;
    }}
    [data-testid="baseButton-primary"]:hover {{
        background: {theme.BRAND_DARK} !important;
        border-color: {theme.BRAND_DARK} !important;
    }}
    .hero-card {{
        background: {theme.BRAND_LIGHT};
        color: {theme.TEXT_PRIMARY};
        border: 1px solid {theme.SURFACE_BORDER};
        border-radius: 18px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 6px 14px rgba(60, 51, 39, 0.06);
    }}
    .hero-card h3 {{
        margin: 0 0 0.35rem 0;
        font-size: 1.1rem;
        color: {theme.BRAND_DARK};
        font-weight: 800;
    }}
    .hero-card p {{
        margin: 0;
        color: {theme.TEXT_MUTED};
    }}
    .summary-card {{
        background: {theme.SURFACE};
        border: 1px solid {theme.SURFACE_BORDER};
        border-radius: 16px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 6px 14px rgba(60, 51, 39, 0.05);
    }}
    .summary-card h4 {{
        margin: 0 0 0.5rem 0;
        color: {theme.BRAND_DARK};
        font-weight: 800;
    }}
    .summary-card p {{
        color: {theme.TEXT_PRIMARY};
    }}
    .summary-chip {{
        display: inline-block;
        padding: 0.25rem 0.55rem;
        margin: 0.15rem 0.25rem 0.15rem 0;
        border-radius: 999px;
        background: {theme.CHIP_BG};
        color: {theme.BRAND_DARK};
        font-size: 0.82rem;
        font-weight: 700;
    }}
    </style>
    """
