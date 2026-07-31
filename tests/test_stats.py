import pandas as pd
import pytest

from core.stats import describe_dataset, naive_forecast, series_for_plot


@pytest.fixture
def sample_df():
    return pd.DataFrame({"sales": [10, 20, 30, 40], "region": ["A", "B", "A", "B"]})


def test_describe_dataset_has_all_columns(sample_df):
    described = describe_dataset(sample_df)
    assert "sales" in described.index
    assert "region" in described.index


def test_series_for_plot(sample_df):
    series = series_for_plot(sample_df, "sales")
    assert list(series) == [10, 20, 30, 40]


def test_series_for_plot_unknown_column(sample_df):
    with pytest.raises(ValueError):
        series_for_plot(sample_df, "nope")


def test_naive_forecast_repeats_last_value(sample_df):
    forecast = naive_forecast(sample_df, "sales", periods=3)
    assert len(forecast) == 3
    assert (forecast == 40).all()


def test_naive_forecast_non_numeric_raises(sample_df):
    with pytest.raises(ValueError):
        naive_forecast(sample_df, "region")
