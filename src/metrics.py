"""
metrics.py
----------
All KPI and aggregation functions in one place, so every page computes the
numbers the same way.

Key definitions (also explained in the app):
- medallist       = athlete who won at least one medal
- medallist rate  = medallists / athletes
- expected medallists of a country = for each of its athletes, the medallist
  rate of their discipline and gender among ALL nations, summed up.
  -> "how many medallists would an average nation have with exactly the
     same athletes in the same disciplines?"
- performance index (PI) = actual medallists / expected medallists
  PI = 1 means "as expected", 1.5 means 50% more medallists than expected.

Why the PI? Team sports give 12-18 medallists per podium, so a country with
many team-sport athletes mechanically has a high medallist rate. Comparing to
the discipline baseline removes that effect.
"""

import numpy as np
import pandas as pd


def add_expected(df):
    """Add the column 'expected' (probability of medal for the athlete's
    discipline + gender, computed on the data given)."""
    df = df.copy()
    base = df.groupby(["discipline_fr", "gender"])["medallist"].transform("mean")
    df["expected"] = base
    return df


def headline_kpis(df):
    """KPIs for the executive overview (df = filtered data)."""
    n = len(df)
    if n == 0:
        return None
    medallists = int(df["medallist"].sum())
    by_country = df.groupby("country_fr")["medallist"].sum().sort_values(ascending=False)
    top10_share = by_country.head(10).sum() / medallists if medallists else np.nan
    return {
        "athletes": n,
        "nations": df["country_fr"].nunique(),
        "disciplines": df["discipline_fr"].nunique(),
        "medallists": medallists,
        "medallist_rate": medallists / n,
        "women_share": (df["gender"] == "F").mean(),
        "median_age": df["age"].median(),
        "nations_with_medal": int((by_country > 0).sum()),
        "top10_share": top10_share,
        "records": int(df["record"].sum()),
        "gold_medallists": int((df["gold"] > 0).sum()),
    }


def country_table(df, min_athletes=1):
    """One row per nation with all the benchmark indicators."""
    d = add_expected(df)
    g = d.groupby(["country_fr", "country_en", "iso3"], dropna=False).agg(
        athletes=("name", "size"),
        medallists=("medallist", "sum"),
        gold_medallists=("gold", lambda s: (s > 0).sum()),
        expected=("expected", "sum"),
        women_share=("gender", lambda s: (s == "F").mean()),
        median_age=("age", "median"),
        disciplines=("discipline_fr", "nunique"),
        records=("record", "sum"),
    ).reset_index()
    g["medallist_rate"] = g["medallists"] / g["athletes"]
    g["performance_index"] = np.where(g["expected"] > 0, g["medallists"] / g["expected"], np.nan)
    g["gap_vs_expected"] = g["medallists"] - g["expected"]
    g = g[g["athletes"] >= min_athletes]
    # rank on medallists (ties -> same rank)
    g["rank_medallists"] = g["medallists"].rank(ascending=False, method="min").astype(int)
    return g.sort_values("medallists", ascending=False).reset_index(drop=True)


def discipline_table(df, country=None):
    """Per discipline: actual vs expected medallists, for one country
    (or for all nations if country is None)."""
    d = add_expected(df)
    if country is not None:
        d = d[d["country_fr"] == country]
    g = d.groupby(["discipline_fr", "discipline_en"]).agg(
        athletes=("name", "size"),
        medallists=("medallist", "sum"),
        expected=("expected", "sum"),
        women_share=("gender", lambda s: (s == "F").mean()),
        median_age=("age", "median"),
    ).reset_index()
    g["medallist_rate"] = g["medallists"] / g["athletes"]
    g["gap_vs_expected"] = g["medallists"] - g["expected"]
    g["performance_index"] = np.where(g["expected"] > 0, g["medallists"] / g["expected"], np.nan)
    return g.sort_values("gap_vs_expected", ascending=False).reset_index(drop=True)


def daily_presence(df):
    """Number of athletes whose competition window covers each day of the Games.
    (Window = first event -> last event. Rest days inside the window are
    counted, so it is an upper bound of the athletes really competing.)"""
    d = df.dropna(subset=["start_date", "end_date"])
    days = pd.date_range("2024-07-24", "2024-08-11", freq="D")
    rows = []
    for day in days:
        active = d[(d["start_date"] <= day) & (d["end_date"] >= day)]
        rows.append({"day": day, "athletes": len(active),
                     "women": int((active["gender"] == "F").sum()),
                     "men": int((active["gender"] == "M").sum())})
    return pd.DataFrame(rows)


def venue_table(df):
    d = df.dropna(subset=["lat", "lon", "venue"])
    g = d.groupby(["venue", "lat", "lon"]).agg(
        athletes=("name", "size"),
        medallists=("medallist", "sum"),
        disciplines=("discipline_fr", lambda s: ", ".join(sorted(s.unique()))),
        disciplines_en=("discipline_en", lambda s: ", ".join(sorted(s.unique()))),
        nations=("country_fr", "nunique"),
    ).reset_index()
    return g.sort_values("athletes", ascending=False)
