"""
Receivers page – receiver behaviour and distribution analytics.
"""
import streamlit as st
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

    page_header("👥 Receivers", "Understand who is receiving food donations and their claim patterns")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👥 Total Receivers", f"{len(fr):,}")
    c2.metric("🏙️ Cities", f"{fr['City'].nunique():,}")
    c3.metric("🏷️ Receiver Types", f"{fr['Type'].nunique():,}")
    c4.metric("📋 Total Claims", f"{len(fc):,}")

    st.markdown("---")

    tab_table, tab_charts = st.tabs(["📋 Receiver List", "📊 Analytics"])

    with tab_table:
        receiver_stats = (
            fc.groupby("Receiver_ID")
            .agg(Total_Claims=("Claim_ID", "count"),
                 Completed=("Status", lambda x: (x == "Completed").sum()),
                 Pending=("Status", lambda x: (x == "Pending").sum()),
                 Cancelled=("Status", lambda x: (x == "Cancelled").sum()))
            .reset_index()
        )
        display = fr.merge(receiver_stats, on="Receiver_ID", how="left").fillna(0)
        display["Completion %"] = (
            (display["Completed"] / display["Total_Claims"] * 100)
            .replace([float("inf"), float("nan")], 0)
            .round(1)
        )
        show = display[["Name", "Type", "City", "Total_Claims", "Completed", "Pending", "Cancelled", "Completion %"]].copy()
        show.columns = ["Name", "Type", "City", "Claims", "Completed", "Pending", "Cancelled", "Completion %"]
        searchable_table(show, "Receiver Performance")

    with tab_charts:
        st.plotly_chart(charts.bar_top_receivers(fc, fr), use_container_width=True)

        # Receiver type distribution
        type_dist = fr["Type"].value_counts().reset_index()
        type_dist.columns = ["Type", "Count"]
        col1, col2 = st.columns(2)
        with col1:
            fig = px.pie(type_dist, names="Type", values="Count",
                         title="👥 Receiver Type Distribution",
                         color_discrete_sequence=px.colors.qualitative.Pastel, hole=0.4)
            fig.update_layout(template="plotly_white", height=380,
                              margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig, use_container_width=True)

        # Claims by receiver type
        with col2:
            rt_claims = (
                fc.merge(fr[["Receiver_ID", "Type"]], on="Receiver_ID", how="left")
                .groupby("Type").size().reset_index(name="Claims")
            )
            fig2 = px.bar(rt_claims, x="Type", y="Claims", color="Type",
                          title="📋 Claims by Receiver Type",
                          color_discrete_sequence=px.colors.qualitative.Set2,
                          text="Claims")
            fig2.update_traces(textposition="outside", showlegend=False)
            fig2.update_layout(template="plotly_white", height=380,
                               margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig2, use_container_width=True)

        # Receiver city distribution (top 10)
        city_count = fr.groupby("City").size().reset_index(name="Receivers").sort_values("Receivers", ascending=False).head(10)
        fig3 = px.bar(city_count, x="Receivers", y="City", orientation="h",
                      title="🏙️ Top 10 Cities by Receivers",
                      color="Receivers", color_continuous_scale="Blues", text="Receivers")
        fig3.update_traces(textposition="outside")
        fig3.update_layout(template="plotly_white", height=420,
                           margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig3, use_container_width=True)


main()
