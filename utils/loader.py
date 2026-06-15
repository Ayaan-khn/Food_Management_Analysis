"""
Data loading utilities with caching and validation.
"""
import pandas as pd
import streamlit as st
from pathlib import Path
from typing import Tuple

DATA_DIR = Path(__file__).parent.parent / "data"


@st.cache_data(show_spinner=False)
def load_providers() -> pd.DataFrame:
    """Load and validate providers dataset."""
    path = DATA_DIR / "providers_data.csv"
    df = pd.read_csv(path, dtype={"Provider_ID": int})
    df = _clean_dataframe(df)
    df["City"] = df["City"].str.strip().str.title()
    df["Type"] = df["Type"].str.strip()
    return df


@st.cache_data(show_spinner=False)
def load_receivers() -> pd.DataFrame:
    """Load and validate receivers dataset."""
    path = DATA_DIR / "receivers_data.csv"
    df = pd.read_csv(path, dtype={"Receiver_ID": int})
    df = _clean_dataframe(df)
    df["City"] = df["City"].str.strip().str.title()
    df["Type"] = df["Type"].str.strip()
    return df


@st.cache_data(show_spinner=False)
def load_food_listings() -> pd.DataFrame:
    """Load and validate food listings dataset."""
    path = DATA_DIR / "food_listings_data.csv"
    df = pd.read_csv(path, dtype={"Food_ID": int, "Provider_ID": int})
    df = _clean_dataframe(df)
    df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).astype(int)
    df["Food_Type"] = df["Food_Type"].str.strip()
    df["Meal_Type"] = df["Meal_Type"].str.strip()
    df["Provider_Type"] = df["Provider_Type"].str.strip()
    df["Location"] = df["Location"].str.strip().str.title()
    return df


@st.cache_data(show_spinner=False)
def load_claims() -> pd.DataFrame:
    """Load and validate claims dataset."""
    path = DATA_DIR / "claims_data.csv"
    df = pd.read_csv(path, dtype={"Claim_ID": int, "Food_ID": int, "Receiver_ID": int})
    df = _clean_dataframe(df)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df["Status"] = df["Status"].str.strip()
    return df


@st.cache_data(show_spinner=False)
def load_all() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load all datasets and return as a tuple."""
    providers = load_providers()
    receivers = load_receivers()
    food = load_food_listings()
    claims = load_claims()
    return providers, receivers, food, claims


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Apply common cleaning: drop duplicates, strip string columns."""
    df = df.drop_duplicates()
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()
    return df.reset_index(drop=True)
