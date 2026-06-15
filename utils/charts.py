"""
Chart rendering functions using Plotly.
All charts accept filtered DataFrames and return Plotly figures.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from typing import Optional

# ── Color palette ────────────────────────────────────────────────────────────
PALETTE = px.colors.qualitative.Set2
PRIMARY = "#2ECC71"
SECONDARY = "#3498DB"
ACCENT = "#E74C3C"
CHART_TEMPLATE = "plotly_white"
CHART_HEIGHT = 420

_LAYOUT = dict(
    template=CHART_TEMPLATE,
    height=CHART_HEIGHT,
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", size=12),
    legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
)


def _apply_layout(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(title=dict(text=title, font=dict(size=14, color="#2c3e50")), **_LAYOUT)
    return fig


# ── 1. Bar – Quantity by Provider ────────────────────────────────────────────
def bar_quantity_by_provider(food: pd.DataFrame, providers: pd.DataFrame, top_n: int = 15) -> go.Figure:
    df = (
        food.groupby("Provider_ID")["Quantity"].sum().reset_index()
        .merge(providers[["Provider_ID", "Name"]], on="Provider_ID")
        .sort_values("Quantity", ascending=False)
        .head(top_n)
    )
    fig = px.bar(df, x="Name", y="Quantity", color="Quantity",
                 color_continuous_scale="Greens", text="Quantity")
    fig.update_traces(textposition="outside")
    fig.update_xaxes(tickangle=-40)
    return _apply_layout(fig, f"🏢 Top {top_n} Providers by Food Quantity")


# ── 2. Horizontal Bar – Top Cities ───────────────────────────────────────────
def hbar_top_cities(food: pd.DataFrame, top_n: int = 10) -> go.Figure:
    df = food.groupby("Location")["Food_ID"].count().reset_index(name="Listings")
    df = df.sort_values("Listings").tail(top_n)
    fig = px.bar(df, x="Listings", y="Location", orientation="h",
                 color="Listings", color_continuous_scale="Blues", text="Listings")
    fig.update_traces(textposition="outside")
    return _apply_layout(fig, f"🏙️ Top {top_n} Cities by Food Listings")


# ── 3. Pie – Food Type Distribution ──────────────────────────────────────────
def pie_food_type(food: pd.DataFrame) -> go.Figure:
    df = food["Food_Type"].value_counts().reset_index()
    df.columns = ["Food_Type", "Count"]
    fig = px.pie(df, names="Food_Type", values="Count",
                 color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT])
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return _apply_layout(fig, "🥗 Food Type Distribution")


# ── 4. Donut – Claim Status ───────────────────────────────────────────────────
def donut_claim_status(claims: pd.DataFrame) -> go.Figure:
    df = claims["Status"].value_counts().reset_index()
    df.columns = ["Status", "Count"]
    colors = {"Completed": "#2ECC71", "Pending": "#F39C12", "Cancelled": "#E74C3C"}
    fig = px.pie(df, names="Status", values="Count",
                 color="Status", color_discrete_map=colors, hole=0.5)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return _apply_layout(fig, "📋 Claim Status Distribution")


# ── 5. Line – Claims Over Time ───────────────────────────────────────────────
def line_claims_over_time(claims: pd.DataFrame) -> go.Figure:
    if claims.empty or claims["Timestamp"].isna().all():
        return go.Figure()
    df = claims.copy()
    df["Date"] = df["Timestamp"].dt.date
    daily = df.groupby(["Date", "Status"]).size().reset_index(name="Count")
    fig = px.line(daily, x="Date", y="Count", color="Status",
                  color_discrete_map={"Completed": PRIMARY, "Pending": "#F39C12", "Cancelled": ACCENT})
    fig.update_traces(mode="lines+markers")
    return _apply_layout(fig, "📈 Claims Over Time")


# ── 6. Area – Food Availability Trend ────────────────────────────────────────
def area_food_availability(food: pd.DataFrame) -> go.Figure:
    if food.empty or food["Expiry_Date"].isna().all():
        return go.Figure()
    df = food.copy()
    df["Month"] = df["Expiry_Date"].dt.to_period("M").astype(str)
    monthly = df.groupby("Month")["Quantity"].sum().reset_index()
    fig = px.area(monthly, x="Month", y="Quantity",
                  color_discrete_sequence=[SECONDARY])
    fig.update_xaxes(tickangle=-45)
    return _apply_layout(fig, "📦 Food Quantity Trend by Expiry Month")


# ── 7. Histogram – Quantity Distribution ─────────────────────────────────────
def histogram_quantity(food: pd.DataFrame) -> go.Figure:
    fig = px.histogram(food, x="Quantity", nbins=20,
                       color_discrete_sequence=[PRIMARY])
    fig.update_traces(marker_line_width=1, marker_line_color="white")
    return _apply_layout(fig, "📊 Quantity Distribution")


# ── 8. Box Plot – Quantity Outlier Detection ──────────────────────────────────
def boxplot_quantity(food: pd.DataFrame) -> go.Figure:
    fig = px.box(food, x="Food_Type", y="Quantity", color="Food_Type",
                 color_discrete_sequence=PALETTE, points="outliers")
    return _apply_layout(fig, "📦 Quantity Outliers by Food Type")


# ── 9. Heatmap – Correlation ──────────────────────────────────────────────────
def heatmap_correlation(food: pd.DataFrame, claims: pd.DataFrame) -> go.Figure:
    df = food[["Quantity", "Provider_ID", "Food_ID"]].copy()
    claim_counts = claims.groupby("Food_ID").size().reset_index(name="Claim_Count")
    df = df.merge(claim_counts, on="Food_ID", how="left").fillna(0)
    corr = df[["Quantity", "Provider_ID", "Claim_Count"]].corr()
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
    )
    return _apply_layout(fig, "🔗 Numeric Correlation Heatmap")


# ── 10. Stacked Bar – Meal Type by City ──────────────────────────────────────
def stacked_bar_meal_by_city(food: pd.DataFrame, top_n: int = 10) -> go.Figure:
    top_cities = food["Location"].value_counts().head(top_n).index
    df = food[food["Location"].isin(top_cities)]
    df_agg = df.groupby(["Location", "Meal_Type"]).size().reset_index(name="Count")
    fig = px.bar(df_agg, x="Location", y="Count", color="Meal_Type",
                 barmode="stack", color_discrete_sequence=PALETTE)
    fig.update_xaxes(tickangle=-40)
    return _apply_layout(fig, f"🍽️ Meal Type Breakdown by City (Top {top_n})")


# ── 11. Sunburst – Provider Type → City → Food Type ─────────────────────────
def sunburst_hierarchy(food: pd.DataFrame) -> go.Figure:
    df = food.groupby(["Provider_Type", "Location", "Food_Type"]).size().reset_index(name="Count")
    fig = px.sunburst(
        df,
        path=["Provider_Type", "Location", "Food_Type"],
        values="Count",
        color_discrete_sequence=PALETTE,
    )
    fig.update_traces(textinfo="label+percent entry")
    return _apply_layout(fig, "🌐 Provider Type → City → Food Type Hierarchy")


# ── 12. Treemap – Provider Contribution ──────────────────────────────────────
def treemap_provider(food: pd.DataFrame, providers: pd.DataFrame) -> go.Figure:
    df = (
        food.groupby("Provider_ID")["Quantity"].sum().reset_index()
        .merge(providers[["Provider_ID", "Name", "Type"]], on="Provider_ID")
    )
    fig = px.treemap(
        df,
        path=["Type", "Name"],
        values="Quantity",
        color="Quantity",
        color_continuous_scale="Greens",
    )
    return _apply_layout(fig, "🗺️ Provider Contribution (Treemap)")


# ── 13. Scatter – Quantity vs Claims ─────────────────────────────────────────
def scatter_quantity_vs_claims(food: pd.DataFrame, claims: pd.DataFrame) -> go.Figure:
    claim_counts = claims.groupby("Food_ID").size().reset_index(name="Claim_Count")
    df = food.merge(claim_counts, on="Food_ID", how="left").fillna(0)
    fig = px.scatter(
        df, x="Quantity", y="Claim_Count",
        color="Food_Type", hover_data=["Food_Name"],
        color_discrete_sequence=PALETTE, opacity=0.7,
    )
    fig.update_traces(marker=dict(size=8))
    return _apply_layout(fig, "🔵 Quantity vs. Number of Claims")


# ── 14. Bubble – Quantity by City and Provider ───────────────────────────────
def bubble_city_provider(food: pd.DataFrame, providers: pd.DataFrame, top_n: int = 15) -> go.Figure:
    df = (
        food.groupby(["Location", "Provider_ID"])["Quantity"].sum().reset_index()
        .merge(providers[["Provider_ID", "Name"]], on="Provider_ID")
    )
    top_cities = food["Location"].value_counts().head(top_n).index
    df = df[df["Location"].isin(top_cities)]
    fig = px.scatter(
        df, x="Location", y="Name", size="Quantity",
        color="Quantity", color_continuous_scale="Viridis",
        hover_data=["Quantity"],
    )
    fig.update_xaxes(tickangle=-40)
    fig.update_layout(height=500)
    return _apply_layout(fig, f"🫧 Quantity Bubble: City vs Provider (Top {top_n} Cities)")


# ── 15. Monthly Expiry Analysis ───────────────────────────────────────────────
def bar_monthly_expiry(food: pd.DataFrame) -> go.Figure:
    if food.empty or food["Expiry_Date"].isna().all():
        return go.Figure()
    df = food.copy()
    df["Month"] = df["Expiry_Date"].dt.strftime("%Y-%m")
    monthly = df.groupby("Month")["Quantity"].sum().reset_index()
    fig = px.bar(monthly, x="Month", y="Quantity",
                 color="Quantity", color_continuous_scale="Oranges", text="Quantity")
    fig.update_traces(textposition="outside")
    fig.update_xaxes(tickangle=-45)
    return _apply_layout(fig, "📅 Monthly Expiry Quantity Analysis")


# ── 16. Top 10 Providers (by claims) ─────────────────────────────────────────
def bar_top_providers_by_claims(food: pd.DataFrame, providers: pd.DataFrame, claims: pd.DataFrame) -> go.Figure:
    df = (
        claims.merge(food[["Food_ID", "Provider_ID"]], on="Food_ID")
        .groupby("Provider_ID").size().reset_index(name="Claims")
        .merge(providers[["Provider_ID", "Name"]], on="Provider_ID")
        .sort_values("Claims", ascending=False)
        .head(10)
    )
    fig = px.bar(df, x="Claims", y="Name", orientation="h",
                 color="Claims", color_continuous_scale="Greens", text="Claims")
    fig.update_traces(textposition="outside")
    return _apply_layout(fig, "🏆 Top 10 Providers by Claims")


# ── 17. Top 10 Receivers ──────────────────────────────────────────────────────
def bar_top_receivers(claims: pd.DataFrame, receivers: pd.DataFrame) -> go.Figure:
    df = (
        claims.groupby("Receiver_ID").size().reset_index(name="Claims")
        .merge(receivers[["Receiver_ID", "Name"]], on="Receiver_ID")
        .sort_values("Claims", ascending=False)
        .head(10)
    )
    fig = px.bar(df, x="Claims", y="Name", orientation="h",
                 color="Claims", color_continuous_scale="Blues", text="Claims")
    fig.update_traces(textposition="outside")
    return _apply_layout(fig, "👥 Top 10 Receivers by Claims")


# ── 18. Most Claimed Food Items ───────────────────────────────────────────────
def bar_most_claimed_items(food: pd.DataFrame, claims: pd.DataFrame, top_n: int = 10) -> go.Figure:
    df = (
        claims.groupby("Food_ID").size().reset_index(name="Claims")
        .merge(food[["Food_ID", "Food_Name", "Food_Type"]], on="Food_ID")
        .sort_values("Claims", ascending=False)
        .head(top_n)
    )
    fig = px.bar(df, x="Food_Name", y="Claims", color="Food_Type",
                 color_discrete_sequence=PALETTE, text="Claims")
    fig.update_traces(textposition="outside")
    fig.update_xaxes(tickangle=-40)
    return _apply_layout(fig, f"🍱 Top {top_n} Most Claimed Food Items")


# ── 19. Meal Type Popularity ──────────────────────────────────────────────────
def bar_meal_popularity(food: pd.DataFrame) -> go.Figure:
    df = food["Meal_Type"].value_counts().reset_index()
    df.columns = ["Meal_Type", "Count"]
    fig = px.bar(df, x="Meal_Type", y="Count",
                 color="Meal_Type", color_discrete_sequence=PALETTE, text="Count")
    fig.update_traces(textposition="outside", showlegend=False)
    return _apply_layout(fig, "🍴 Meal Type Popularity")


# ── 20. Claim Completion Rate by Provider Type ────────────────────────────────
def bar_completion_by_provider_type(food: pd.DataFrame, claims: pd.DataFrame) -> go.Figure:
    df = claims.merge(food[["Food_ID", "Provider_Type"]], on="Food_ID", how="left")
    rate = (
        df.groupby("Provider_Type")["Status"]
        .apply(lambda x: (x == "Completed").sum() / len(x) * 100)
        .reset_index(name="Completion_Rate")
    )
    fig = px.bar(rate, x="Provider_Type", y="Completion_Rate",
                 color="Completion_Rate", color_continuous_scale="RdYlGn",
                 text=rate["Completion_Rate"].round(1))
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    return _apply_layout(fig, "✅ Claim Completion Rate by Provider Type")
