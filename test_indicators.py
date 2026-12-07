import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
import pytest
from ema_quant import IndicatorConfig, calculate_indicators

def sample_data(n=80):
    close = [100 + i * 0.5 for i in range(n)]
    return pd.DataFrame({
        "datetime": pd.date_range("2025-01-01", periods=n, freq="30min", tz="UTC"),
        "open": close,
        "high": [x + 1 for x in close],
        "low": [x - 1 for x in close],
        "close": close,
        "volume": [1000] * n,
    })

def test_indicator_columns_exist():
    result = calculate_indicators(sample_data())
    expected = [
        "ema", "atr", "ema_slope", "ema_acceleration", "ema_jerk",
        "normalized_slope", "normalized_acceleration", "normalized_jerk",
        "price_ema_distance_atr", "taylor_ema_1", "taylor_ema_5"
    ]
    assert all(c in result.columns for c in expected)

def test_rising_series_has_positive_ema_slope():
    result = calculate_indicators(sample_data())
    assert result["ema_slope"].iloc[-1] > 0

def test_taylor_formula_is_applied():
    result = calculate_indicators(sample_data())
    row = result.iloc[-1]
    expected = row["ema"] + row["ema_slope"] * 2 + 0.5 * row["ema_acceleration"] * 4
    assert row["taylor_ema_2"] == pytest.approx(expected)

def test_missing_columns_rejected():
    with pytest.raises(ValueError):
        calculate_indicators(pd.DataFrame({"close": [1, 2, 3]}))

def test_invalid_alpha_rejected():
    with pytest.raises(ValueError):
        calculate_indicators(sample_data(), IndicatorConfig(ema_period=2, ema_smoothing=10))
