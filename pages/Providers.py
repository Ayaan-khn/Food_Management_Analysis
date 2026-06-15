"""
Providers page – provider performance and contribution analytics.
"""
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.loader import load_all
from utils.filters import render_sidebar_filters, apply_filters
from utils.helpers import searchable_table, page_header, section_divider
from utils import charts


def main() -> None:
    with st.spinner("Loading data…"):
        providers, receivers, food, claims = load_all()

    filters = render_sidebar_filters(providers, receivers, food, claims)
    fp, fr, ff, fc = apply_filters(providers, receivers, food, claims, filters)

    page_header("🏢 Providers", "Track and analyse food provider contributions, types, and performance")

    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🏢 Total Providers", f"{len(fp):,}")
    c2.metric("🏙️ Cities Covered", f"{fp['City'].nunique():,}")
    c3.metric("📦 Total Donated Qty", f"{ff['Quantity'].sum():,}")
    c4.metric("🏷️ Provider Types", f"{fp['Type'].nunique():,}")

    st.markdown("---")

    tab_table, tab_perf, tab_geo = st.tabs(["📋 Provider List", "📊 Performance", "🗺️ Treemap"])

    with tab_table:
        # Enrich providers with stats
        provider_stats = (
            ff.groupby("Provider_ID")
            .agg(Listings=("Food_ID", "count"), Total_Quantity=("Quantity", "sum"))
            .reset_index()
        )
        claim_stats = (
            fc.merge(ff[["Food_ID", "Provider_ID"]], on="Food_ID")
            .groupby("Provider_ID")
            .agg(Total_Claims=("Claim_ID", "count"),
                 Completed=("Status", lambda x: (x == "Completed").sum()))
            .reset_index()
        )
        display = (
            fp.merge(provider_stats, on="Provider_ID", how="left")
            .merge(claim_stats, on="Provider_ID", how="left")
            .fillna(0)
        )
        display["Completion %"] = (
            (display["Completed"] / display["Total_Claims"] * 100)
            .replace([float("inf"), float("nan")], 0)
            .round(1)
        )
        show_cols = ["Name", "Type", "City", "Listings", "Total_Quantity", "Total_Claims", "Completion %"]
        display_renamed = display[show_cols].copy()
        display_renamed.columns = ["Name", "Type", "City", "Listings", "Total Qty", "Claims", "Completion %"]
        searchable_table(display_renamed, "Provider Performance")

    with tab_perf:
        st.plotly_chart(charts.bar_quantity_by_provider(ff, fp), use_container_width=True)
        st.plotly_chart(charts.bar_top_providers_by_claims(ff, fp, fc), use_container_width=True)
        st.plotly_chart(charts.bar_completion_by_provider_type(ff, fc), use_container_width=True)

        # Provider type distribution
        type_dist = fp["Type"].value_counts().reset_index()
        type_dist.columns = ["Type", "Count"]
        fig = px.pie(type_dist, names="Type", values="Count", title="🏷️ Provider Type Split",
                     color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4)
        fig.update_layout(template="plotly_white", height=380,
                          margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with tab_geo:
        st.plotly_chart(charts.treemap_provider(ff, fp), use_container_width=True)
        st.plotly_chart(charts.sunburst_hierarchy(ff), use_container_width=True)


main()
