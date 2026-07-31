"""Dataset profiling and null-handling logic, kept framework-free so it's easy to test."""
from __future__ import annotations

import pandas as pd

STRATEGIES = ("mean", "median", "mode", "forward_fill", "drop")


def profile_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return one row per column: dtype, null count, null percentage."""
    total = len(df)
    rows = []
    for col in df.columns:
        null_count = int(df[col].isna().sum())
        rows.append(
            {
                "column": col,
                "dtype": str(df[col].dtype),
                "null_count": null_count,
                "null_pct": round(100 * null_count / total, 2) if total else 0.0,
            }
        )
    return pd.DataFrame(rows)


def clean_column(df: pd.DataFrame, column: str, strategy: str) -> pd.DataFrame:
    """Apply one null-handling strategy to a single column, returning a new DataFrame."""
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy: {strategy!r}, expected one of {STRATEGIES}")
    out = df.copy()
    series = out[column]

    if strategy == "drop":
        return out.dropna(subset=[column]).reset_index(drop=True)
    if strategy == "forward_fill":
        out[column] = series.ffill()
        return out
    if strategy == "mode":
        modes = series.mode(dropna=True)
        fill_value = modes.iloc[0] if not modes.empty else series
        out[column] = series.fillna(fill_value)
        return out

    # mean / median require a numeric column
    numeric = pd.to_numeric(series, errors="coerce")
    if numeric.isna().all() and series.notna().any():
        raise ValueError(f"column {column!r} is not numeric, cannot apply strategy {strategy!r}")
    fill_value = numeric.mean() if strategy == "mean" else numeric.median()
    out[column] = numeric.fillna(fill_value)
    return out


def suggest_strategy(df: pd.DataFrame, column: str) -> str:
    """Cheap heuristic used for the AI-suggestion button: numeric -> median, else -> mode."""
    if pd.api.types.is_numeric_dtype(df[column]):
        return "median"
    return "mode"
