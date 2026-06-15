"""
Business metrics and KPI calculations.
"""
import pandas as pd
from typing import Dict, Any


def compute_kpis(
    providers: pd.DataFrame,
    receivers: pd.DataFrame,
    food: pd.DataFrame,
    claims: pd.DataFrame,
) -> Dict[str, Any]:
    """Compute all top-level KPI values."""
    status_counts = claims["Status"].value_counts()
    total_claims = len(claims)

    completed = int(status_counts.get("Completed", 0))
    pending = int(status_counts.get("Pending", 0))
    cancelled = int(status_counts.get("Cancelled", 0))

    food_type_counts = food["Food_Type"].value_counts()

    return {
        "total_providers": len(providers),
        "total_receivers": len(receivers),
        "total_food_listings": len(food),
        "total_claims": total_claims,
        "completed_claims": completed,
        "pending_claims": pending,
        "cancelled_claims": cancelled,
        "total_quantity": int(food["Quantity"].sum()),
        "num_cities": food["Location"].nunique(),
        "vegetarian": int(food_type_counts.get("Vegetarian", 0)),
        "non_vegetarian": int(food_type_counts.get("Non-Vegetarian", 0)),
        "vegan": int(food_type_counts.get("Vegan", 0)),
        "completion_rate": round(completed / total_claims * 100, 1) if total_claims else 0,
        "pending_rate": round(pending / total_claims * 100, 1) if total_claims else 0,
        "cancellation_rate": round(cancelled / total_claims * 100, 1) if total_claims else 0,
        "avg_quantity": round(food["Quantity"].mean(), 1),
    }


def compute_business_insights(
    providers: pd.DataFrame,
    receivers: pd.DataFrame,
    food: pd.DataFrame,
    claims: pd.DataFrame,
    master: pd.DataFrame,
) -> Dict[str, Any]:
    """Generate business insights from the data."""
    # Top provider by total quantity
    top_provider_df = (
        food.groupby("Provider_ID")["Quantity"].sum().reset_index()
        .merge(providers[["Provider_ID", "Name"]], on="Provider_ID")
        .sort_values("Quantity", ascending=False)
    )
    top_provider = top_provider_df.iloc[0]["Name"] if len(top_provider_df) else "N/A"
    top_provider_qty = int(top_provider_df.iloc[0]["Quantity"]) if len(top_provider_df) else 0

    # City with max donations
    city_qty = food.groupby("Location")["Quantity"].sum().sort_values(ascending=False)
    top_city = city_qty.index[0] if len(city_qty) else "N/A"
    top_city_qty = int(city_qty.iloc[0]) if len(city_qty) else 0

    # Most common meal type
    top_meal = food["Meal_Type"].mode()[0] if len(food) else "N/A"
    top_meal_pct = round(
        food["Meal_Type"].value_counts(normalize=True).iloc[0] * 100, 1
    ) if len(food) else 0

    # Most common food category
    top_food_type = food["Food_Type"].mode()[0] if len(food) else "N/A"

    # Providers with zero claims
    claimed_providers = master["Provider_ID"].dropna().unique()
    providers_zero_claims = len(
        providers[~providers["Provider_ID"].isin(claimed_providers)]
    )

    # Expired vs active
    now = pd.Timestamp.now()
    expired = int((food["Expiry_Date"] < now).sum())
    active = int((food["Expiry_Date"] >= now).sum())

    # Most claimed food item
    top_food_id = claims["Food_ID"].value_counts().index[0] if len(claims) else None
    top_food_name = "N/A"
    if top_food_id is not None:
        match = food[food["Food_ID"] == top_food_id]
        top_food_name = match["Food_Name"].values[0] if len(match) else "N/A"

    return {
        "top_provider": top_provider,
        "top_provider_qty": top_provider_qty,
        "top_city": top_city,
        "top_city_qty": top_city_qty,
        "top_meal": top_meal,
        "top_meal_pct": top_meal_pct,
        "top_food_type": top_food_type,
        "providers_zero_claims": providers_zero_claims,
        "expired_listings": expired,
        "active_listings": active,
        "top_food_item": top_food_name,
    }
