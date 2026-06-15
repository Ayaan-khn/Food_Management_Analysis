"""
Preprocessing utilities: merges, enrichment, and derived datasets.
"""
import pandas as pd
import numpy as np
from typing import Tuple


def build_master_df(
    providers: pd.DataFrame,
    receivers: pd.DataFrame,
    food: pd.DataFrame,
    claims: pd.DataFrame,
) -> pd.DataFrame:
    """
    Merge all datasets into a single enriched master DataFrame for analytics.
    """
    # Claims → Food → Provider
    df = claims.merge(food, on="Food_ID", how="left")
    df = df.merge(
        providers[["Provider_ID", "Name", "City"]].rename(
            columns={"Name": "Provider_Name", "City": "Provider_City"}
        ),
        on="Provider_ID",
        how="left",
    )
    df = df.merge(
        receivers[["Receiver_ID", "Name", "Type", "City"]].rename(
            columns={"Name": "Receiver_Name", "Type": "Receiver_Type", "City": "Receiver_City"}
        ),
        on="Receiver_ID",
        how="left",
    )

    # Derived temporal columns from claim timestamp
    df["Claim_Date"] = df["Timestamp"].dt.date
    df["Claim_Month"] = df["Timestamp"].dt.to_period("M").astype(str)
    df["Claim_Week"] = df["Timestamp"].dt.isocalendar().week.astype(int)
    df["Claim_Hour"] = df["Timestamp"].dt.hour

    # Days until expiry at time of claim
    df["Days_To_Expiry"] = (df["Expiry_Date"] - df["Timestamp"]).dt.days

    return df


def build_food_enriched(food: pd.DataFrame, providers: pd.DataFrame) -> pd.DataFrame:
    """Enrich food listings with provider city information."""
    df = food.merge(
        providers[["Provider_ID", "Name", "City"]].rename(
            columns={"Name": "Provider_Name", "City": "Provider_City"}
        ),
        on="Provider_ID",
        how="left",
    )
    df["Is_Expired"] = df["Expiry_Date"] < pd.Timestamp.now()
    df["Days_To_Expiry"] = (df["Expiry_Date"] - pd.Timestamp.now()).dt.days
    return df


def get_claim_stats_per_food(
    food: pd.DataFrame, claims: pd.DataFrame
) -> pd.DataFrame:
    """Compute how many claims each food listing has."""
    stats = (
        claims.groupby("Food_ID")
        .agg(
            Total_Claims=("Claim_ID", "count"),
            Completed=("Status", lambda x: (x == "Completed").sum()),
            Pending=("Status", lambda x: (x == "Pending").sum()),
            Cancelled=("Status", lambda x: (x == "Cancelled").sum()),
        )
        .reset_index()
    )
    return food.merge(stats, on="Food_ID", how="left").fillna(0)
