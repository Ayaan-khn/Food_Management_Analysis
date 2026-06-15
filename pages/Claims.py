"""
Claims page – track, filter, and analyse all food claims.
"""
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.loader import load_all
from utils.filters import render_sidebar_filters, apply_filters
from utils.helpers import searchable_table, page_header, section_divider, format_date, page_header, section_divider
from utils import charts


def main() -> None:
    with st.spinner("Loading data…"):
        providers, receivers, food, claims = load_all()

    filters = render_sidebar_filters(providers, receivers, food, claims)
    fp, fr, ff, fc = apply_filters(providers, receivers, food, claims, filters)

    page_header("📋 Claims", "Monitor all food claim activity, statuses, and trends")

    # ── KPIs ────────────────────────────────────────────────────────────────
    total = len(fc)
    completed = int((fc["Status"] == "Completed").sum())
    pending   = int((fc["Status"] == "Pending").sum())
    cancelled = int((fc["Status"] == "Cancelled").sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📋 Total Claims",     f"{total:,}")
    c2.metric("✅ Completed",         f"{completed:,}")
    c3.metric("⏳ Pending",           f"{pending:,}")
    c4.metric("❌ Cancelled",         f"{cancelled:,}")

    st.markdown("---")

    # ── Tabs ────────────────────────────────────────────────────────────────
    tab_table, tab_trends, tab_breakdown = st.tabs(
        ["📋 Claims Table", "📈 Trends", "🔍 Breakdown"]
    )

    # ── Table tab ───────────────────────────────────────────────────────────
    with tab_table:
        enriched = (
            fc.merge(ff[["Food_ID", "Food_Name", "Food_Type", "Meal_Type", "Location"]], on="Food_ID", how="left")
              .merge(fr[["Receiver_ID", "Name"]].rename(columns={"Name": "Receiver_Name"}), on="Receiver_ID", how="left")
        )
        enriched["Timestamp"] = enriched["Timestamp"].apply(format_date)
        display_cols = ["Claim_ID", "Food_Name", "Food_Type", "Meal_Type",
                        "Location", "Receiver_Name", "Status", "Timestamp"]
        display = enriched[display_cols].copy()
        display.columns = ["Claim ID", "Food Item", "Food Type", "Meal Type",
                           "Location", "Receiver", "Status", "Date"]
        searchable_table(display, "Claims")

    # ── Trends tab ──────────────────────────────────────────────────────────
    with tab_trends:
        st.plotly_chart(charts.line_claims_over_time(fc), use_container_width=True)

        # Weekly claim volume
        if not fc.empty and not fc["Timestamp"].isna().all():
            df_weekly = fc.copy()
            df_weekly["Week"] = df_weekly["Timestamp"].dt.to_period("W").astype(str)
            weekly = df_weekly.groupby(["Week", "Status"]).size().reset_index(name="Count")
            fig = px.bar(weekly, x="Week", y="Count", color="Status", barmode="stack",
                         title="📅 Weekly Claims Volume",
                         color_discrete_map={
                             "Completed": "#2ECC71",
                             "Pending":   "#F39C12",
                             "Cancelled": "#E74C3C",
                         })
            fig.update_layout(template="plotly_white", height=400,
                              margin=dict(l=20, r=20, t=50, b=20))
            fig.update_xaxes(tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

    # ── Breakdown tab ────────────────────────────────────────────────────────
    with tab_breakdown:
        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(charts.donut_claim_status(fc), use_container_width=True)

        with col2:
            # Claims by food type
            ft_claims = (
                fc.merge(ff[["Food_ID", "Food_Type"]], on="Food_ID", how="left")
                  .groupby("Food_Type").size().reset_index(name="Claims")
            )
            fig2 = px.bar(ft_claims, x="Food_Type", y="Claims",
                          color="Food_Type",
                          title="🥗 Claims by Food Type",
                          color_discrete_sequence=px.colors.qualitative.Set2,
                          text="Claims")
            fig2.update_traces(textposition="outside", showlegend=False)
            fig2.update_layout(template="plotly_white", height=380,
                               margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig2, use_container_width=True)

        # Claims by meal type
        meal_claims = (
            fc.merge(ff[["Food_ID", "Meal_Type"]], on="Food_ID", how="left")
              .groupby(["Meal_Type", "Status"]).size().reset_index(name="Count")
        )
        fig3 = px.bar(meal_claims, x="Meal_Type", y="Count", color="Status",
                      barmode="group",
                      title="🍽️ Claims by Meal Type and Status",
                      color_discrete_map={
                          "Completed": "#2ECC71",
                          "Pending":   "#F39C12",
                          "Cancelled": "#E74C3C",
                      })
        fig3.update_layout(template="plotly_white", height=400,
                           margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig3, use_container_width=True)

        st.plotly_chart(charts.bar_most_claimed_items(ff, fc), use_container_width=True)


main()
