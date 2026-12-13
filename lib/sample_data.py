"""Deterministic sample datasets for the showcase pages. Replace with your own loaders."""
import numpy as np
import pandas as pd
import streamlit as st

REGIONS = ["North", "South", "East", "West"]
PRODUCTS = ["Laptops", "Phones", "Tablets", "Accessories"]


@st.cache_data
def monthly_sales() -> pd.DataFrame:
    """12 months × 4 regions: month, region, revenue (k$), orders."""
    rng = np.random.default_rng(7)
    months = pd.date_range("2026-01-01", periods=12, freq="MS")
    rows = [{"month": m, "region": r,
             "revenue": int(rng.integers(40, 120) * (1 + i / 20)),
             "orders": int(rng.integers(100, 400))}
            for i, m in enumerate(months) for r in REGIONS]
    return pd.DataFrame(rows)


@st.cache_data
def revenue_by_month() -> pd.DataFrame:
    """Wide table: one row per month, one column per region (good for ECharts dataset.source)."""
    df = monthly_sales().pivot_table(index="month", columns="region", values="revenue").reset_index()
    df["month"] = df["month"].dt.strftime("%b")
    df.columns.name = None
    return df


@st.cache_data
def product_mix() -> pd.DataFrame:
    """Revenue (k$) per product: columns product, revenue."""
    return pd.DataFrame({"product": PRODUCTS, "revenue": [420, 310, 160, 110]})


@st.cache_data
def scatter_points(n: int = 200) -> pd.DataFrame:
    """``n`` random points: ad_spend, revenue (correlated) and a customer segment."""
    rng = np.random.default_rng(3)
    x = rng.normal(50, 15, n)
    return pd.DataFrame({"ad_spend": x.round(1),
                         "revenue": (x * 2.1 + rng.normal(0, 18, n)).round(1),
                         "segment": rng.choice(["SMB", "Mid-market", "Enterprise"], n)})


@st.cache_data
def employees() -> pd.DataFrame:
    """Rich table for dataframe/column_config demos."""
    rng = np.random.default_rng(11)
    names = ["Asha", "Ben", "Chloé", "Dev", "Elif", "Farid", "Grace", "Hiro", "Ines", "Jonas"]
    return pd.DataFrame({
        "name": names,
        "team": rng.choice(["Platform", "Data", "Design", "Sales"], len(names)),
        "joined": pd.to_datetime("2020-01-01") + pd.to_timedelta(rng.integers(0, 2000, len(names)), unit="D"),
        "salary": rng.integers(55, 160, len(names)) * 1000,
        "rating": rng.integers(1, 6, len(names)),
        "utilisation": rng.uniform(0.4, 1.0, len(names)).round(2),
        "active": rng.choice([True, False], len(names), p=[0.8, 0.2]),
        "weekly_commits": [rng.integers(0, 30, 8).tolist() for _ in names],
        "skills": [rng.choice(["python", "sql", "ui", "ml", "cloud", "sales"], 2, replace=False).tolist()
                   for _ in names],
        "profile": [f"https://example.com/people/{n.lower()}" for n in names],
    })
