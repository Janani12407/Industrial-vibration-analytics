import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from datetime import datetime
import time

from services.features import compute_features

# ────────────────────────────────────────────────
# Page configuration (MUST be first Streamlit command)
# ────────────────────────────────────────────────
st.set_page_config(
    page_title="Vibration Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ────────────────────────────────────────────────
# Theme & Professional UI Enhancements
# ────────────────────────────────────────────────

# Initialize session state for theme
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'  # default
if 'last_theme' not in st.session_state:
    st.session_state.last_theme = 'light'

# CSS for professional look + light/dark modes (fixed text visibility)
theme_css = f"""
<style>
    /* Base professional look */
    .stApp {{
        font-family: 'Segoe UI', system-ui, sans-serif;
    }}
    .block-container {{
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1400px;
    }}
    h1, h2, h3 {{
        font-weight: 600;
        letter-spacing: -0.5px;
    }}
    section[data-testid="stSidebar"] > div {{
        padding-top: 2rem;
    }}

    /* Metric cards - card-like appearance */
    .stMetric {{
        background: {'rgba(255,255,255,0.9)' if st.session_state.theme == 'light' else 'rgba(30,40,55,0.9)'};
        border-radius: 12px;
        padding: 1.2rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border: 1px solid {'#e0e0e0' if st.session_state.theme == 'light' else '#444'};
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    .stMetric:hover {{
        transform: translateY(-4px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }}

    /* Buttons */
    .stButton > button {{
        border-radius: 8px;
        padding: 0.6rem 1.2rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }}
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0,0,0,0.15);
    }}

    /* Fade-in animation for main content (limited opacity issues) */
    @keyframes fadeInUp {{
        from {{ opacity: 0; transform: translateY(20px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}
    .fade-in {{
        animation: fadeInUp 0.8s ease-out forwards;
    }}

    /* Theme-specific colors (fixed text visibility - dark text in light, light in dark) */
    .stApp {{
        background-color: {'#f8f9fa' if st.session_state.theme == 'light' else '#0d1117'};
        color: {'#212529' if st.session_state.theme == 'light' else '#c9d1d9'};
    }}
    h1, h2, h3 {{
        color: {'#1a3c5e' if st.session_state.theme == 'light' else '#58a6ff'};
    }}
    .stSidebar {{
        background-color: {'#ffffff' if st.session_state.theme == 'light' else '#161b22'};
        border-right: 1px solid {'#dee2e6' if st.session_state.theme == 'light' else '#30363d'};
    }}
    a {{
        color: {'#0d6efd' if st.session_state.theme == 'light' else '#58a6ff'};
    }}
    /* Ensure captions and text are visible */
    .stCaption {{
        color: {'#495057' if st.session_state.theme == 'light' else '#adb5bd'};
    }}
    p, div, span {{
        color: {'#212529' if st.session_state.theme == 'light' else '#c9d1d9'} !important;
    }}
</style>
"""

st.markdown(theme_css, unsafe_allow_html=True)

# Toast when theme changes
if st.session_state.last_theme != st.session_state.theme:
    icon = "🌙" if st.session_state.theme == 'dark' else "☀️"
    st.toast(f"Switched to **{st.session_state.theme.capitalize()}** mode", icon=icon)
    st.session_state.last_theme = st.session_state.theme

# ────────────────────────────────────────────────
# Title & Fade-in wrapper start (applied only to main content to avoid opacity issues during animation)
# ────────────────────────────────────────────────
st.markdown('<div class="fade-in">', unsafe_allow_html=True)

st.title("Industrial Vibration Analytics Dashboard")
st.markdown("Time-domain analysis & feature extraction for vibration monitoring")

# ────────────────────────────────────────────────
# Dataset folder (absolute path – no more "not found" error)
# ────────────────────────────────────────────────
DATASET_DIR = Path(r"C:\Users\skjan\OneDrive\Desktop\industrial-dashboard\datasets")

if not DATASET_DIR.is_dir():
    st.error(f"Dataset folder not found at:\n{DATASET_DIR}\n\nPlease check:\n1. Folder exists\n2. Path is correct (case-sensitive)\n3. You have read permissions")
    st.stop()

# ────────────────────────────────────────────────
# Cached file listing
# ────────────────────────────────────────────────
@st.cache_data(ttl=1800, show_spinner=False)
def get_dataset_files():
    return sorted([f.name for f in DATASET_DIR.glob("*.xlsx")])

files = get_dataset_files()

if not files:
    st.error("No .xlsx files found in the datasets folder.")
    st.stop()

# ────────────────────────────────────────────────
# Sidebar controls
# ────────────────────────────────────────────────
with st.sidebar:
    # Theme toggle
    st.subheader("Appearance")
    theme_choice = st.radio(
        "Theme",
        options=["Light", "Dark"],
        index=0 if st.session_state.theme == 'light' else 1,
        horizontal=True,
        key="theme_radio"
    )

    # Apply theme choice
    new_theme = 'light' if theme_choice == "Light" else 'dark'
    if new_theme != st.session_state.theme:
        st.session_state.theme = new_theme
        st.rerun()

    # Data selection
    st.subheader("Data Selection")
    selected_file = st.selectbox("Select dataset", files, index=0)

    # Animation controls
    st.subheader("Animation Controls")
    reveal_step = st.slider("Points revealed per step", 100, 2000, 400, step=100)
    reveal_delay = st.slider("Delay between steps (seconds)", 0.05, 1.5, 0.3, step=0.05)

    st.markdown("---")
    st.caption(f"Folder: `{DATASET_DIR}`")
    st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ────────────────────────────────────────────────
# Fast & cached full data loading
# ────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading vibration data...", persist=True)
def load_vibration_data(filename: str) -> pd.DataFrame:
    path = DATASET_DIR / filename
    try:
        df = pd.read_excel(
            path,
            usecols=["Timestamp", "Vibration Value"],
            engine="openpyxl",
            dtype={"Vibration Value": "float32"}
        )
    except Exception as e:
        st.error(f"Failed to read file {filename}\n{str(e)}")
        st.stop()
    
    df.columns = df.columns.str.strip()
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df = df.dropna(subset=["Timestamp", "Vibration Value"])
    df = df.sort_values("Timestamp").reset_index(drop=True)
    return df

with st.spinner(f"Loading full dataset: {selected_file} ..."):
    df = load_vibration_data(selected_file)

# Basic info
row_count = len(df)
time_span = (df["Timestamp"].max() - df["Timestamp"].min()).total_seconds() / 3600 if row_count > 1 else 0

st.caption(
    f"**{selected_file}**  •  **{row_count:,}** points  •  "
    f"**{df['Timestamp'].min():%Y-%m-%d %H:%M}** → **{df['Timestamp'].max():%Y-%m-%d %H:%M}**  •  "
    f"≈ {time_span:.1f} hours"
)

# ────────────────────────────────────────────────
# Progressive / dynamic visualization with pause
# ────────────────────────────────────────────────
st.subheader("Dynamic Vibration Time Series (Progressive Reveal)")

plot_placeholder = st.empty()

if 'is_playing' not in st.session_state:
    st.session_state.is_playing = False
if 'current_end' not in st.session_state:
    st.session_state.current_end = 0

col_play, col_pause = st.columns(2)
if col_play.button("▶ Play"):
    st.session_state.is_playing = True
    st.session_state.current_end = 0  # Reset to start

if col_pause.button("⏸ Pause"):
    st.session_state.is_playing = False

if st.session_state.is_playing:
    total = len(df)
    while st.session_state.is_playing and st.session_state.current_end < total:
        st.session_state.current_end = min(st.session_state.current_end + reveal_step, total)
        df_show = df.iloc[:st.session_state.current_end]
        
        fig = px.line(
            df_show,
            x="Timestamp",
            y="Vibration Value",
            title=f"Vibration Signal  –  Showing {len(df_show):,} / {total:,} points",
            height=520,
            template="plotly_white" if st.session_state.theme == 'light' else "plotly_dark"
        )
        fig.update_traces(line=dict(width=1.4))
        fig.update_layout(
            hovermode="x unified",
            xaxis_rangeslider_visible=True,
            xaxis_title=None,
            yaxis_title="Vibration Value",
            margin=dict(l=50, r=30, t=60, b=60),
            showlegend=False
        )
        
        plot_placeholder.plotly_chart(fig, use_container_width=True)
        time.sleep(reveal_delay)
        st.rerun()  # Rerun to check pause state
    
    if st.session_state.current_end >= total:
        st.success("Progressive reveal completed!")
        st.session_state.is_playing = False

# Static full plot fallback
with st.expander("View full static plot", expanded=False):
    fig_full = px.line(
        df,
        x="Timestamp",
        y="Vibration Value",
        title="Full Vibration Signal",
        height=520,
        template="plotly_white" if st.session_state.theme == 'light' else "plotly_dark"
    )
    fig_full.update_traces(line=dict(width=1.2))
    fig_full.update_layout(
        hovermode="x unified",
        xaxis_rangeslider_visible=True,
        xaxis_title=None,
        yaxis_title="Vibration Value",
        margin=dict(l=50, r=30, t=50, b=50)
    )
    st.plotly_chart(fig_full, use_container_width=True)

# ────────────────────────────────────────────────
# Additional visual data representation: Histogram of Vibration Values
# ────────────────────────────────────────────────
st.subheader("Vibration Value Distribution (Histogram)")

fig_hist = px.histogram(
    df,
    x="Vibration Value",
    title="Distribution of Vibration Values",
    height=400,
    template="plotly_white" if st.session_state.theme == 'light' else "plotly_dark"
)
fig_hist.update_layout(
    xaxis_title="Vibration Value",
    yaxis_title="Count",
    margin=dict(l=50, r=30, t=60, b=60)
)
st.plotly_chart(fig_hist, use_container_width=True)

# ────────────────────────────────────────────────
# Features section
# ────────────────────────────────────────────────
@st.cache_data(show_spinner="Computing vibration features...", persist=True)
def get_features(_df: pd.DataFrame):
    return compute_features(_df)

with st.spinner("Extracting features..."):
    features = get_features(df)

if features is None or not isinstance(features, dict) or len(features) == 0:
    st.warning("Not enough data points to compute features (minimum ~10–20 recommended)")
else:
    st.subheader("Time-Domain Vibration Features (Full Dataset)")

    col1, col2, col3, col4 = st.columns(4)

    def show_metric(col, name, key, fmt=".4f", help_text=None):
        val = features.get(key)
        if val is not None:
            col.metric(label=name, value=f"{val:{fmt}}", help=help_text)

    show_metric(col1, "RMS", "RMS", ".4f", "Root Mean Square – overall vibration energy")
    show_metric(col2, "Peak", "Peak", ".4f", "Maximum absolute amplitude")
    show_metric(col3, "Peak-to-Peak", "Peak_to_Peak", ".4f", "Range between highest peak and lowest valley")
    show_metric(col4, "Crest Factor", "Crest Factor", ".3f", "Peak / RMS – sensitive to impacts")

    show_metric(col1, "Kurtosis", "Kurtosis", ".3f", "Peakedness – high values indicate impulses / faults (> 3 = non-Gaussian)")
    show_metric(col2, "Skewness", "Skewness", ".3f", "Asymmetry of distribution")
    show_metric(col3, "Std (Variance)", "Std", ".4f", "Standard deviation – signal variability")
    show_metric(col4, "Shape Factor", "Shape Factor", ".3f", "RMS / Mean(abs) – related to crest factor")

    if "Impulse Factor" in features:
        show_metric(col1, "Impulse Factor", "Impulse Factor", ".3f")
    if "Trend Slope" in features:
        show_metric(col3, "Linear Trend Slope", "Trend Slope", ".7f", "Simple linear regression slope over time")

    with st.expander("Raw features (debug)"):
        st.json(features)

# ────────────────────────────────────────────────
# Fade-in wrapper end + Footer
# ────────────────────────────────────────────────
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")
st.caption("Updated with fixed theme visibility, pause button, additional histogram, animations & reliable path • Feb 2026")