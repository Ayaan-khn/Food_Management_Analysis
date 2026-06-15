"""
Sidebar filter rendering and data-filtering logic.
"""
import pandas as pd
import streamlit as st
from typing import Tuple, Dict, Any


def render_sidebar_filters(
    providers: pd.DataFrame,
    receivers: pd.DataFrame,
    food: pd.DataFrame,
    claims: pd.DataFrame,
) -> Dict[str, Any]:
    """Render all sidebar filters and return selected values."""
    st.sidebar.markdown("## 🔍 Filters")
    st.sidebar.markdown("---")

    all_cities = sorted(food["Location"].dropna().unique().tolist())
    sel_cities = st.sidebar.multiselect("🏙️ City / Location", all_cities, placeholder="All cities")

    all_providers = sorted(providers["Name"].dropna().unique().tolist())
    sel_providers = st.sidebar.multiselect("🏢 Provider", all_providers, placeholder="All providers")

    all_provider_types = sorted(food["Provider_Type"].dropna().unique().tolist())
    sel_provider_types = st.sidebar.multiselect("🏷️ Provider Type", all_provider_types, placeholder="All types")

    all_food_types = sorted(food["Food_Type"].dropna().unique().tolist())
    sel_food_types = st.sidebar.multiselect("🥗 Food Type", all_food_types, placeholder="All food types")

    all_meal_types = sorted(food["Meal_Type"].dropna().unique().tolist())
    sel_meal_types = st.sidebar.multiselect("🍽️ Meal Type", all_meal_types, placeholder="All meal types")

    all_statuses = sorted(claims["Status"].dropna().unique().tolist())
    sel_statuses = st.sidebar.multiselect("📋 Claim Status", all_statuses, placeholder="All statuses")

    all_receivers = sorted(receivers["Name"].dropna().unique().tolist())
    sel_receivers = st.sidebar.multiselect("👥 Receiver", all_receivers, placeholder="All receivers")

    st.sidebar.markdown("---")
    st.sidebar.markdown("**📅 Expiry Date Range**")
    min_date = food["Expiry_Date"].min().date()
    max_date = food["Expiry_Date"].max().date()
    date_range = st.sidebar.date_input(
        "Select range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        label_visibility="collapsed",
    )

    st.sidebar.markdown("**📦 Quantity Range**")
    min_qty = int(food["Quantity"].min())
    max_qty = int(food["Quantity"].max())
    qty_range = st.sidebar.slider("Quantity", min_qty, max_qty, (min_qty, max_qty))

    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Reset Filters", use_container_width=True):
        st.rerun()

    return {
        "cities": sel_cities,
        "providers": sel_providers,
        "provider_types": sel_provider_types,
        "food_types": sel_food_types,
        "meal_types": sel_meal_types,
        "statuses": sel_statuses,
        "receivers": sel_receivers,
        "date_range": date_range,
        "qty_range": qty_range,
    }


def apply_filters(
    providers: pd.DataFrame,
    receivers: pd.DataFrame,
    food: pd.DataFrame,
    claims: pd.DataFrame,
    filters: Dict[str, Any],
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Apply sidebar filter selections to all dataframes."""
    f_food = food.copy()
    f_providers = providers.copy()
    f_receivers = receivers.copy()
    f_claims = claims.copy()

    if filters["cities"]:
        f_food = f_food[f_food["Location"].isin(filters["cities"])]

    if filters["provider_types"]:
        f_food = f_food[f_food["Provider_Type"].isin(filters["provider_types"])]

    if filters["food_types"]:
        f_food = f_food[f_food["Food_Type"].isin(filters["food_types"])]

    if filters["meal_types"]:
        f_food = f_food[f_food["Meal_Type"].isin(filters["meal_types"])]

    if filters["providers"]:
        matched_ids = providers[providers["Name"].isin(filters["providers"])]["Provider_ID"]
        f_food = f_food[f_food["Provider_ID"].isin(matched_ids)]
        f_providers = f_providers[f_providers["Provider_ID"].isin(matched_ids)]

    if filters["receivers"]:
        matched_ids = receivers[receivers["Name"].isin(filters["receivers"])]["Receiver_ID"]
        f_claims = f_claims[f_claims["Receiver_ID"].isin(matched_ids)]
        f_receivers = f_receivers[f_receivers["Receiver_ID"].isin(matched_ids)]

    if filters["statuses"]:
        f_claims = f_claims[f_claims["Status"].isin(filters["statuses"])]

    # Date range
    if len(filters["date_range"]) == 2:
        start, end = filters["date_range"]
        f_food = f_food[
            (f_food["Expiry_Date"].dt.date >= start) &
            (f_food["Expiry_Date"].dt.date <= end)
        ]

    # Quantity range
    qmin, qmax = filters["qty_range"]
    f_food = f_food[(f_food["Quantity"] >= qmin) & (f_food["Quantity"] <= qmax)]

    # Cascade: filter claims and providers to match filtered food
    f_claims = f_claims[f_claims["Food_ID"].isin(f_food["Food_ID"])]
    f_providers = f_providers[f_providers["Provider_ID"].isin(f_food["Provider_ID"])]

    return f_providers, f_receivers, f_food, f_claims
