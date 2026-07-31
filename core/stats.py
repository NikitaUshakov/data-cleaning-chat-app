"""Summary stats and chart data helpers, kept separate from any UI framework."""
from __future__ import annotations

import pandas as pd


def describe_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Wraps pandas .describe(include='all') with a consistent, JSON-friendly shape."""
    return df.describe(include="all").transpose()


def series_for_plot(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        raise ValueError(f"unknown column: {column!r}")
    return df[column]


def naive_forecast(df: pd.DataFrame, column: str, periods: int = 5) -> pd.Series:
    """Flat-line forecast (last value repeated) - placeholder for the client's 'fast follow-up'.

    Kept intentionally simple: a real forecasting model is out of scope for the MVP,
    but the seam (this function) is where it plugs in later without touching the UI.
    """
    series = series_for_plot(df, column)
    numeric = pd.to_numeric(series, errors="coerce").dropna()
    if numeric.empty:
        raise ValueError(f"column {column!r} has no numeric data to forecast from")
    last_value = numeric.iloc[-1]
    return pd.Series([last_value] * periods, name=f"{column}_forecast")
