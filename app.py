"""
Local Food Wastage Management System
Entry point — configures Streamlit, applies global theme, renders navigation.
"""
import streamlit as st

st.set_page_config(
    page_title="FoodBridge · Analytics Platform",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Reset & Base ─────────────────────────────────────────────────────── */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif !important;
    background: #f0f4f8 !important;
}

.block-container {
    padding: 1.8rem 2.5rem 3rem !important;
    max-width: 1400px !important;
}

/* ── Sidebar ──────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #0f172a 0%, #1e293b 60%, #0f2027 100%) !important;
    border-right: 1px solid rgba(255,255,255,0.06) !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
section[data-testid="stSidebar"] .stMultiSelect span { color: #0f172a !important; }
section[data-testid="stSidebar"] label { font-size: 0.75rem !important; font-weight: 600 !important; letter-spacing: 0.08em !important; text-transform: uppercase !important; color: #94a3b8 !important; }
section[data-testid="stSidebar"] .stSlider { padding: 0 4px; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.08) !important; margin: 12px 0 !important; }

/* ── Metric Cards ─────────────────────────────────────────────────────── */
[data-testid="metric-container"] {
    background: white !important;
    border: none !important;
    border-radius: 16px !important;
    padding: 20px 24px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,0,0,0.04) !important;
    transition: transform 0.2s, box-shadow 0.2s;
    position: relative;
    overflow: hidden;
}
[data-testid="metric-container"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0,0,0,0.1) !important;
}
[data-testid="metric-container"]::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #10b981, #3b82f6);
}
[data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 800 !important;
    color: #0f172a !important;
    letter-spacing: -0.02em !important;
    line-height: 1.1 !important;
}
[data-testid="stMetricLabel"] {
    font-size: 0.72rem !important;
    font-weight: 700 !important;
    color: #64748b !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
}
[data-testid="stMetricDelta"] { font-size: 0.78rem !important; }

/* ── Tabs ─────────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0px !important;
    background: white !important;
    border-radius: 12px !important;
    padding: 4px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06) !important;
    border: 1px solid #e2e8f0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 8px !important;
    padding: 8px 22px !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    color: #64748b !important;
    border: none !important;
    letter-spacing: 0.01em !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #10b981, #059669) !important;
    color: white !important;
    box-shadow: 0 2px 8px rgba(16,185,129,0.35) !important;
}

/* ── Dataframes ───────────────────────────────────────────────────────── */
[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid #e2e8f0 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
}

/* ── Buttons ──────────────────────────────────────────────────────────── */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    border: none !important;
    background: linear-gradient(135deg, #10b981, #059669) !important;
    color: white !important;
    padding: 8px 18px !important;
    transition: all 0.2s !important;
    box-shadow: 0 2px 8px rgba(16,185,129,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(16,185,129,0.4) !important;
}

/* ── Download button ──────────────────────────────────────────────────── */
.stDownloadButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.8rem !important;
    border: 1.5px solid #10b981 !important;
    background: white !important;
    color: #10b981 !important;
    padding: 6px 16px !important;
}

/* ── Text inputs ──────────────────────────────────────────────────────── */
.stTextInput > div > div > input {
    border-radius: 10px !important;
    border: 1.5px solid #e2e8f0 !important;
    font-size: 0.85rem !important;
    padding: 8px 14px !important;
    background: white !important;
}
.stTextInput > div > div > input:focus {
    border-color: #10b981 !important;
    box-shadow: 0 0 0 3px rgba(16,185,129,0.12) !important;
}

/* ── Multiselect ──────────────────────────────────────────────────────── */
[data-baseweb="select"] > div {
    border-radius: 10px !important;
    border: 1.5px solid rgba(255,255,255,0.12) !important;
    background: rgba(255,255,255,0.06) !important;
    font-size: 0.83rem !important;
}

/* ── Expander ─────────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
    background: white !important;
    border-radius: 12px !important;
    border: 1px solid #e2e8f0 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
    overflow: hidden !important;
}
[data-testid="stExpander"] summary {
    font-weight: 600 !important;
    color: #1e293b !important;
    font-size: 0.88rem !important;
    padding: 14px 18px !important;
}

/* ── Hide Streamlit chrome ────────────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden !important; }

/* ── Divider ──────────────────────────────────────────────────────────── */
hr {
    border: none !important;
    border-top: 1px solid #e2e8f0 !important;
    margin: 20px 0 !important;
}

/* ── Section headings ─────────────────────────────────────────────────── */
.section-title {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #94a3b8;
    margin: 20px 0 12px;
}

/* ── Spinner ──────────────────────────────────────────────────────────── */
[data-testid="stSpinner"] { color: #10b981 !important; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar branding ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:28px 20px 20px;text-align:center">
        <div style="width:54px;height:54px;border-radius:16px;
                    background:linear-gradient(135deg,#10b981,#059669);
                    display:flex;align-items:center;justify-content:center;
                    font-size:1.6rem;margin:0 auto 14px;
                    box-shadow:0 4px 14px rgba(16,185,129,0.4)">🌿</div>
        <div style="font-size:1.15rem;font-weight:800;color:#f1f5f9;
                    letter-spacing:0.04em">FoodBridge</div>
        <div style="font-size:0.65rem;font-weight:600;color:#64748b;
                    letter-spacing:0.14em;margin-top:3px">ANALYTICS PLATFORM</div>
    </div>
    <div style="height:1px;background:rgba(255,255,255,0.07);margin:0 16px 20px"></div>
    """, unsafe_allow_html=True)

# ── Pages ───────────────────────────────────────────────────────────────────
dashboard = st.Page("pages/Dashboard.py",     title="Dashboard",      icon="📊", default=True)
listings  = st.Page("pages/Food_Listings.py", title="Food Listings",  icon="🍱")
providers = st.Page("pages/Providers.py",     title="Providers",      icon="🏢")
receivers = st.Page("pages/Receivers.py",     title="Receivers",      icon="👥")
claims    = st.Page("pages/Claims.py",        title="Claims",         icon="📋")
analytics = st.Page("pages/Analytics.py",     title="Analytics",      icon="📈")

pg = st.navigation([dashboard, listings, providers, receivers, claims, analytics])
pg.run()
