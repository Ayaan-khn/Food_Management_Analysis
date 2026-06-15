"""
Food Listings page – browse and analyse food listing data.
"""
import streamlit as st
import pandas as pd

from utils.loader import load_all
from utils.preprocessing import build_food_enriched, get_claim_stats_per_food
from utils.filters import render_sidebar_filters, apply_filters
from utils.helpers import searchable_table, page_header, section_divider, format_date, page_header, section_divider
from utils import charts


def main() -> None:
    with st.spinner("Loading data…"):
        providers, receivers, food, claims = load_all()

    filters = render_sidebar_filters(providers, receivers, food, claims)
    fp, fr, ff, fc = apply_filters(providers, receivers, food, claims, filters)

    page_header("🍱 Food Listings", "Manage and explore all available food donations and their claim status")

    # Summary metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📦 Total Listings", f"{len(ff):,}")
    c2.metric("📊 Total Quantity", f"{ff['Quantity'].sum():,}")
    c3.metric("🌱 Vegan", f"{(ff['Food_Type'] == 'Vegan').sum():,}")
    c4.metric("⏳ Claimed Listings", f"{fc['Food_ID'].nunique():,}")

    st.markdown("---")

    # ── Tabs ────────────────────────────────────────────────────────────────
    tab_table, tab_charts, tab_expiry = st.tabs(["📋 Data Table", "📊 Charts", "📅 Expiry Analysis"])

    with tab_table:
        enriched = build_food_enriched(ff, fp)
        display_cols = ["Food_ID", "Food_Name", "Quantity", "Food_Type", "Meal_Type",
                        "Provider_Type", "Location", "Expiry_Date", "Is_Expired"]
        enriched_display = enriched[display_cols].copy()
        enriched_display["Expiry_Date"] = enriched_display["Expiry_Date"].apply(format_date)
        enriched_display["Is_Expired"] = enriched_display["Is_Expired"].map({True: "🔴 Expired", False: "🟢 Active"})
        enriched_display.columns = ["ID", "Food Name", "Qty", "Food Type", "Meal Type",
                                    "Provider Type", "Location", "Expiry Date", "Status"]
        searchable_table(enriched_display, "Food Listings")

    with tab_charts:
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(charts.pie_food_type(ff), use_container_width=True)
        with col2:
            st.plotly_chart(charts.bar_meal_popularity(ff), use_container_width=True)

        st.plotly_chart(charts.histogram_quantity(ff), use_container_width=True)
        st.plotly_chart(charts.boxplot_quantity(ff), use_container_width=True)
        st.plotly_chart(charts.stacked_bar_meal_by_city(ff), use_container_width=True)

    with tab_expiry:
        st.plotly_chart(charts.bar_monthly_expiry(ff), use_container_width=True)
        st.plotly_chart(charts.area_food_availability(ff), use_container_width=True)

        with st.expander("🔍 View Expiring Soon (within 7 days)"):
            now = pd.Timestamp.now()
            expiring = ff[
                (ff["Expiry_Date"] >= now) & (ff["Expiry_Date"] <= now + pd.Timedelta(days=7))
            ][["Food_ID", "Food_Name", "Quantity", "Food_Type", "Location", "Expiry_Date"]].copy()
            expiring["Expiry_Date"] = expiring["Expiry_Date"].apply(format_date)
            st.dataframe(expiring, use_container_width=True, hide_index=True)


main()
