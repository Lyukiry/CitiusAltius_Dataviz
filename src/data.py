"""
data.py
-------
Loading + filtering of the clean data, with Streamlit caching so the CSV is
read only once and the heavy aggregations are not recomputed at each click.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from src import metrics

ROOT = Path(__file__).resolve().parents[1]
CLEAN_FILE = ROOT / "data" / "athletes_clean.csv"
RAW_FILE = ROOT / "data" / "dataset.csv"
LOG_FILE = ROOT / "data" / "cleaning_log.csv"


@st.cache_data(show_spinner="Loading data…")
def load_data():
    # If the clean file is not there (fresh clone), rebuild it from the raw file
    if not CLEAN_FILE.exists():
        from src import prepare_data
        prepare_data.main()
    df = pd.read_csv(CLEAN_FILE, parse_dates=["birth_date", "start_date", "end_date"])
    for col in ["country_fr", "country_en", "discipline_fr", "discipline_en", "gender", "role"]:
        df[col] = df[col].astype("category")
    return df


@st.cache_data
def load_raw():
    return pd.read_csv(RAW_FILE, sep=";", encoding="utf-8-sig")


@st.cache_data
def load_log():
    return pd.read_csv(LOG_FILE)


@st.cache_data
def filtered(genders, disciplines, age_range, competed_only):
    """Apply the sidebar filters. Arguments are tuples so they can be cached."""
    df = load_data()
    mask = df["gender"].isin(genders) & df["age"].between(*age_range)
    if disciplines:
        mask &= df["discipline_fr"].isin(disciplines)
    if competed_only:
        mask &= df["competed"]
    return df[mask]


@st.cache_data
def country_table(df, min_athletes=1):
    return metrics.country_table(df, min_athletes)


@st.cache_data
def discipline_table(df, country=None):
    return metrics.discipline_table(df, country)


def current_data():
    """Data filtered with the current sidebar values (stored in session_state)."""
    s = st.session_state
    return filtered(tuple(s.get("genders", ["F", "M"])),
                    tuple(s.get("disciplines", [])),
                    tuple(s.get("age_range", (11, 69))),
                    s.get("competed_only", True))


def full_competed():
    """All athletes who competed, no filter (used for the fixed evidence of the
    Decision Support page, so the recommendations don't change with filters)."""
    df = load_data()
    return df[df["competed"]]
