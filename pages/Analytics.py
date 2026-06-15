"""
Analytics page – comprehensive visual analytics across all dimensions.
"""

import streamlit as st

from utils.loader import load_all
from utils.filters import render_sidebar_filters, apply_filters
from utils.helpers import page_header
from utils import charts


def black_heading(text: str):
    st.markdown(
        f"""
        <h3 style="
            color:#000000;
            font-weight:700;
            margin-top:0.5rem;
            margin-bottom:1rem;
        ">
            {text}
        </h3>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    with st.spinner("Loading data…"):
        providers, receivers, food, claims = load_all()

    filters = render_sidebar_filters(
        providers, receivers, food, claims
    )
    fp, fr, ff, fc = apply_filters(
        providers, receivers, food, claims, filters
    )

    page_header(
        "📈 Analytics",
        "Deep-dive visualisations across providers, food types, claims, and geography",
    )

    # ──────────────────────────────────────────────────────────────
    # Provider Analytics
    # ──────────────────────────────────────────────────────────────
    black_heading("🏢 Provider Analytics")

    st.plotly_chart(
        charts.bar_quantity_by_provider(ff, fp),
        use_container_width=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            charts.bar_top_providers_by_claims(ff, fp, fc),
            use_container_width=True,
        )

    with col2:
        st.plotly_chart(
            charts.bar_completion_by_provider_type(ff, fc),
            use_container_width=True,
        )

    st.divider()

    # ──────────────────────────────────────────────────────────────
    # Food Analytics
    # ──────────────────────────────────────────────────────────────
    black_heading("🍱 Food Analytics")

    col3, col4 = st.columns(2)

    with col3:
        st.plotly_chart(
            charts.pie_food_type(ff),
            use_container_width=True,
        )

    with col4:
        st.plotly_chart(
            charts.bar_meal_popularity(ff),
            use_container_width=True,
        )

    col5, col6 = st.columns(2)

    with col5:
        st.plotly_chart(
            charts.histogram_quantity(ff),
            use_container_width=True,
        )

    with col6:
        st.plotly_chart(
            charts.boxplot_quantity(ff),
            use_container_width=True,
        )

    st.plotly_chart(
        charts.bar_most_claimed_items(ff, fc),
        use_container_width=True,
    )

    st.divider()

    # ──────────────────────────────────────────────────────────────
    # Claims Analytics
    # ──────────────────────────────────────────────────────────────
    black_heading("📋 Claims Analytics")

    st.plotly_chart(
        charts.line_claims_over_time(fc),
        use_container_width=True,
    )

    col7, col8 = st.columns(2)

    with col7:
        st.plotly_chart(
            charts.donut_claim_status(fc),
            use_container_width=True,
        )

    with col8:
        st.plotly_chart(
            charts.bar_top_receivers(fc, fr),
            use_container_width=True,
        )

    st.plotly_chart(
        charts.scatter_quantity_vs_claims(ff, fc),
        use_container_width=True,
    )

    st.divider()

    # ──────────────────────────────────────────────────────────────
    # Geographic Analytics
    # ──────────────────────────────────────────────────────────────
    black_heading("🏙️ Geographic Analytics")

    st.plotly_chart(
        charts.hbar_top_cities(ff),
        use_container_width=True,
    )

    st.plotly_chart(
        charts.stacked_bar_meal_by_city(ff),
        use_container_width=True,
    )

    st.plotly_chart(
        charts.bubble_city_provider(ff, fp),
        use_container_width=True,
    )

    st.divider()

    # ──────────────────────────────────────────────────────────────
    # Hierarchy
    # ──────────────────────────────────────────────────────────────
    black_heading("🌐 Hierarchy & Composition")

    col9, col10 = st.columns(2)

    with col9:
        st.plotly_chart(
            charts.sunburst_hierarchy(ff),
            use_container_width=True,
        )

    with col10:
        st.plotly_chart(
            charts.treemap_provider(ff, fp),
            use_container_width=True,
        )

    st.divider()

    # ──────────────────────────────────────────────────────────────
    # Expiry Analytics
    # ──────────────────────────────────────────────────────────────
    black_heading("📅 Time & Expiry Analytics")

    st.plotly_chart(
        charts.area_food_availability(ff),
        use_container_width=True,
    )

    st.plotly_chart(
        charts.bar_monthly_expiry(ff),
        use_container_width=True,
    )

    st.divider()

    # ──────────────────────────────────────────────────────────────
    # Correlation
    # ──────────────────────────────────────────────────────────────
    black_heading("🔗 Correlation Analysis")

    st.plotly_chart(
        charts.heatmap_correlation(ff, fc),
        use_container_width=True,
    )

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:24px 0 8px;
            color:#000000;
            font-size:0.85rem;
            font-weight:500;
        ">
            FoodBridge Analytics Platform · All charts update dynamically with sidebar filters
        </div>
        """,
        unsafe_allow_html=True,
    )


main()

