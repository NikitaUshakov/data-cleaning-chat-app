import pandas as pd
import pytest

from core.profiling import clean_column, profile_columns, suggest_strategy


@pytest.fixture
def sample_df():
    return pd.DataFrame(
        {
            "age": [25, None, 40, 35, None],
            "city": ["NYC", "LA", None, "LA", "NYC"],
            "score": [1.5, 2.5, None, 4.0, 5.0],
        }
    )


def test_profile_columns_counts_nulls(sample_df):
    profile = profile_columns(sample_df)
    row = profile.set_index("column")
    assert row.loc["age", "null_count"] == 2
    assert row.loc["city", "null_count"] == 1
    assert row.loc["age", "null_pct"] == 40.0


def test_clean_column_mean(sample_df):
    out = clean_column(sample_df, "age", "mean")
    assert out["age"].isna().sum() == 0
    assert out["age"].iloc[1] == pytest.approx(sample_df["age"].mean())


def test_clean_column_median(sample_df):
    out = clean_column(sample_df, "score", "median")
    assert out["score"].isna().sum() == 0


def test_clean_column_mode(sample_df):
    out = clean_column(sample_df, "city", "mode")
    assert out["city"].isna().sum() == 0
    # both NYC and LA appear twice; mode() returns the first alphabetically -> LA
    assert out["city"].iloc[2] in {"NYC", "LA"}


def test_clean_column_forward_fill(sample_df):
    out = clean_column(sample_df, "age", "forward_fill")
    assert out["age"].iloc[1] == 25
    assert out["age"].iloc[4] == 35


def test_clean_column_drop(sample_df):
    out = clean_column(sample_df, "age", "drop")
    assert len(out) == 3
    assert out["age"].isna().sum() == 0


def test_clean_column_unknown_strategy_raises(sample_df):
    with pytest.raises(ValueError):
        clean_column(sample_df, "age", "not_a_strategy")


def test_clean_column_non_numeric_mean_raises(sample_df):
    with pytest.raises(ValueError):
        clean_column(sample_df, "city", "mean")


def test_suggest_strategy(sample_df):
    assert suggest_strategy(sample_df, "age") == "median"
    assert suggest_strategy(sample_df, "city") == "mode"
