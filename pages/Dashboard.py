"""
Dashboard – premium redesign with hero banner, KPI cards, charts, insights.
"""
import streamlit as st
import pandas as pd
from datetime import datetime

from utils.loader import load_all
from utils.preprocessing import build_master_df
from utils.metrics import compute_kpis, compute_business_insights
from utils.filters import render_sidebar_filters, apply_filters
from utils import charts


# ── Styled components ────────────────────────────────────────────────────────

def hero_banner(kpis: dict) -> None:
    now = datetime.now().strftime("%A, %B %d %Y")
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#0f172a 0%,#1e3a5f 50%,#0f2027 100%);
                border-radius:20px;padding:32px 36px;margin-bottom:28px;
                box-shadow:0 8px 32px rgba(0,0,0,0.18);position:relative;overflow:hidden">
        <div style="position:absolute;top:-40px;right:-40px;width:200px;height:200px;
                    border-radius:50%;background:rgba(16,185,129,0.08)"></div>
        <div style="position:absolute;bottom:-60px;right:120px;width:160px;height:160px;
                    border-radius:50%;background:rgba(59,130,246,0.07)"></div>
        <div style="display:flex;justify-content:space-between;align-items:flex-start;position:relative">
            <div>
                <div style="font-size:0.72rem;font-weight:700;letter-spacing:0.14em;
                            color:#10b981;text-transform:uppercase;margin-bottom:8px">
                    🌿 FoodBridge Analytics Platform
                </div>
                <h1 style="margin:0 0 8px;font-size:2rem;font-weight:800;color:white;
                           letter-spacing:-0.02em;line-height:1.15">
                    Executive Dashboard
                </h1>
                <p style="margin:0;color:#94a3b8;font-size:0.9rem;max-width:480px">
                    Real-time intelligence on food donations, distribution efficiency,
                    and community impact across all regions.
                </p>
            </div>
            <div style="text-align:right;flex-shrink:0">
                <div style="font-size:0.7rem;color:#64748b;font-weight:600;letter-spacing:0.06em">
                    LAST UPDATED
                </div>
                <div style="font-size:0.85rem;color:#94a3b8;font-weight:500;margin-top:2px">{now}</div>
                <div style="margin-top:14px;display:flex;gap:8px;justify-content:flex-end">
                    <div style="background:rgba(16,185,129,0.15);border:1px solid rgba(16,185,129,0.3);
                                border-radius:20px;padding:4px 14px;font-size:0.72rem;
                                color:#10b981;font-weight:600">● Live</div>
                    <div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.1);
                                border-radius:20px;padding:4px 14px;font-size:0.72rem;
                                color:#94a3b8;font-weight:600">{kpis['num_cities']} Cities</div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def kpi_card(icon: str, label: str, value: str, color: str, bg: str, sub: str = "") -> str:
    return f"""
    <div style="background:white;border-radius:16px;padding:22px 20px;
                box-shadow:0 1px 3px rgba(0,0,0,0.06),0 4px 16px rgba(0,0,0,0.04);
                border:1px solid #f1f5f9;position:relative;overflow:hidden;
                transition:all 0.2s;height:100%">
        <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{color}"></div>
        <div style="display:flex;align-items:flex-start;justify-content:space-between">
            <div>
                <div style="font-size:0.68rem;font-weight:700;color:#94a3b8;
                            text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px">{label}</div>
                <div style="font-size:1.9rem;font-weight:800;color:#0f172a;
                            letter-spacing:-0.02em;line-height:1">{value}</div>
                {f'<div style="font-size:0.75rem;color:#64748b;margin-top:6px;font-weight:500">{sub}</div>' if sub else ''}
            </div>
            <div style="width:44px;height:44px;border-radius:12px;background:{bg};
                        display:flex;align-items:center;justify-content:center;
                        font-size:1.3rem;flex-shrink:0">{icon}</div>
        </div>
    </div>
    """


def render_kpi_grid(kpis: dict) -> None:
    """Render 3-row KPI grid with color-coded cards."""

    # Row 1 — Volume metrics
    st.markdown('<div style="font-size:0.68rem;font-weight:700;color:#94a3b8;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px">📦 Volume Overview</div>', unsafe_allow_html=True)
    c = st.columns(4)
    cards_r1 = [
        ("🏢", "Total Providers",   f"{kpis['total_providers']:,}",    "linear-gradient(135deg,#10b981,#059669)", "rgba(16,185,129,0.1)", ""),
        ("👥", "Total Receivers",   f"{kpis['total_receivers']:,}",    "linear-gradient(135deg,#3b82f6,#2563eb)", "rgba(59,130,246,0.1)", ""),
        ("🍱", "Food Listings",     f"{kpis['total_food_listings']:,}","linear-gradient(135deg,#f59e0b,#d97706)", "rgba(245,158,11,0.1)", ""),
        ("📦", "Total Quantity",    f"{kpis['total_quantity']:,}",     "linear-gradient(135deg,#8b5cf6,#7c3aed)", "rgba(139,92,246,0.1)", f"avg {kpis['avg_quantity']} per listing"),
    ]
    for col, (icon, label, val, color, bg, sub) in zip(c, cards_r1):
        with col:
            st.markdown(kpi_card(icon, label, val, color, bg, sub), unsafe_allow_html=True)

    st.markdown("<div style='margin:12px 0'></div>", unsafe_allow_html=True)

    # Row 2 — Claims metrics
    st.markdown('<div style="font-size:0.68rem;font-weight:700;color:#94a3b8;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px">📋 Claims Overview</div>', unsafe_allow_html=True)
    c2 = st.columns(4)
    cards_r2 = [
        ("📋", "Total Claims",     f"{kpis['total_claims']:,}",     "linear-gradient(135deg,#06b6d4,#0891b2)", "rgba(6,182,212,0.1)", ""),
        ("✅", "Completed",        f"{kpis['completed_claims']:,}", "linear-gradient(135deg,#10b981,#059669)", "rgba(16,185,129,0.1)", f"{kpis['completion_rate']}% rate"),
        ("⏳", "Pending",          f"{kpis['pending_claims']:,}",  "linear-gradient(135deg,#f59e0b,#d97706)", "rgba(245,158,11,0.1)", f"{kpis['pending_rate']}% rate"),
        ("❌", "Cancelled",        f"{kpis['cancelled_claims']:,}","linear-gradient(135deg,#ef4444,#dc2626)", "rgba(239,68,68,0.1)",  f"{kpis['cancellation_rate']}% rate"),
    ]
    for col, (icon, label, val, color, bg, sub) in zip(c2, cards_r2):
        with col:
            st.markdown(kpi_card(icon, label, val, color, bg, sub), unsafe_allow_html=True)

    st.markdown("<div style='margin:12px 0'></div>", unsafe_allow_html=True)

    # Row 3 — Food type metrics
    st.markdown('<div style="font-size:0.68rem;font-weight:700;color:#94a3b8;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px">🥗 Food Type Breakdown</div>', unsafe_allow_html=True)
    c3 = st.columns(4)
    cards_r3 = [
        ("🏙️", "Cities Served",    f"{kpis['num_cities']:,}",      "linear-gradient(135deg,#6366f1,#4f46e5)", "rgba(99,102,241,0.1)", ""),
        ("🥦", "Vegetarian",       f"{kpis['vegetarian']:,}",      "linear-gradient(135deg,#10b981,#059669)", "rgba(16,185,129,0.1)", ""),
        ("🍗", "Non-Vegetarian",   f"{kpis['non_vegetarian']:,}",  "linear-gradient(135deg,#f97316,#ea580c)", "rgba(249,115,22,0.1)", ""),
        ("🌱", "Vegan",            f"{kpis['vegan']:,}",           "linear-gradient(135deg,#84cc16,#65a30d)", "rgba(132,204,22,0.1)", ""),
    ]
    for col, (icon, label, val, color, bg, sub) in zip(c3, cards_r3):
        with col:
            st.markdown(kpi_card(icon, label, val, color, bg, sub), unsafe_allow_html=True)


def render_insights(kpis: dict, insights: dict) -> None:
    st.markdown("""
    <div style="font-size:0.68rem;font-weight:700;color:#94a3b8;
                text-transform:uppercase;letter-spacing:0.1em;margin-bottom:14px">
        💡 Business Insights
    </div>
    """, unsafe_allow_html=True)

    items = [
        ("#10b981", "🏆", "Top Donor",              insights["top_provider"],         f"{insights['top_provider_qty']:,} units donated"),
        ("#3b82f6", "🏙️", "Most Active City",       insights["top_city"],             f"{insights['top_city_qty']:,} units from this city"),
        ("#f59e0b", "🍽️", "Most Popular Meal",      insights["top_meal"],             f"{insights['top_meal_pct']}% of all listings"),
        ("#8b5cf6", "🥗", "Dominant Food Type",     insights["top_food_type"],        "Most listed food category"),
        ("#06b6d4", "🍱", "Most Claimed Item",      insights["top_food_item"],        "Highest demand food item"),
        ("#ef4444", "⚠️", "Providers — 0 Claims",  str(insights["providers_zero_claims"]), "May need outreach support"),
        ("#10b981", "✅", "Completion Rate",         f"{kpis['completion_rate']}%",   "Claims successfully fulfilled"),
        ("#f97316", "📅", "Expired Listings",        str(insights["expired_listings"]),f"{insights['active_listings']} still active"),
        ("#6366f1", "📊", "Avg Qty / Listing",       f"{kpis['avg_quantity']} units", "Mean donation size"),
    ]

    cols = st.columns(3)
    for i, (color, icon, title, val, detail) in enumerate(items):
        with cols[i % 3]:
            st.markdown(f"""
            <div style="background:white;border-radius:14px;padding:16px 18px;
                        margin-bottom:10px;border:1px solid #f1f5f9;
                        box-shadow:0 1px 3px rgba(0,0,0,0.05);
                        border-left:4px solid {color}">
                <div style="font-size:1.25rem;font-weight:800;color:#0f172a;
                            letter-spacing:-0.01em">{icon} {val}</div>
                <div style="font-size:0.7rem;font-weight:700;color:#64748b;
                            text-transform:uppercase;letter-spacing:0.08em;
                            margin:3px 0 2px">{title}</div>
                <div style="font-size:0.75rem;color:#94a3b8">{detail}</div>
            </div>
            """, unsafe_allow_html=True)


def section_header(title: str) -> None:
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;margin:28px 0 16px">
        <div style="font-size:0.95rem;font-weight:700;color:#1e293b">{title}</div>
        <div style="flex:1;height:1px;background:#e2e8f0"></div>
    </div>
    """, unsafe_allow_html=True)


# ── Main ────────────────────────────────────────────────────────────────────

def main() -> None:
    with st.spinner("Loading data…"):
        providers, receivers, food, claims = load_all()

    filters = render_sidebar_filters(providers, receivers, food, claims)
    fp, fr, ff, fc = apply_filters(providers, receivers, food, claims, filters)

    kpis = compute_kpis(fp, fr, ff, fc)

    # Hero banner
    hero_banner(kpis)

    # KPI grid
    render_kpi_grid(kpis)

    # Charts
    section_header("📊 Distribution Overview")
    col1, col2 = st.columns([1, 1])
    with col1:
        st.plotly_chart(charts.donut_claim_status(fc), use_container_width=True)
    with col2:
        st.plotly_chart(charts.pie_food_type(ff), use_container_width=True)

    section_header("🏙️ Geographic & Meal Insights")
    col3, col4 = st.columns([1, 1])
    with col3:
        st.plotly_chart(charts.hbar_top_cities(ff, top_n=8), use_container_width=True)
    with col4:
        st.plotly_chart(charts.bar_meal_popularity(ff), use_container_width=True)

    section_header("📈 Claims Trend Over Time")
    st.plotly_chart(charts.line_claims_over_time(fc), use_container_width=True)

    section_header("🏢 Top Provider Contributions")
    st.plotly_chart(charts.bar_quantity_by_provider(ff, fp, top_n=10), use_container_width=True)

    # Business insights
    section_header("💡 Business Insights")
    master = build_master_df(fp, fr, ff, fc)
    insights = compute_business_insights(fp, fr, ff, fc, master)
    render_insights(kpis, insights)

    # Footer
    st.markdown("""
    <div style="text-align:center;padding:32px 0 8px;
                color:#cbd5e1;font-size:0.75rem;font-weight:500">
        FoodBridge Analytics Platform &nbsp;·&nbsp; Reducing Food Waste, One Donation at a Time 🌿
    </div>
    """, unsafe_allow_html=True)


main()
