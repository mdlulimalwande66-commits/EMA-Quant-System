import numpy as np
import pandas as pd
from .config import IndicatorConfig

REQUIRED_COLUMNS = ["datetime", "open", "high", "low", "close", "volume"]

def validate_ohlcv(data: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in data.columns]
    if missing:
        raise ValueError(f"Missing required OHLCV columns: {missing}")
    frame = data.copy()
    for col in ["open", "high", "low", "close", "volume"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    if frame[["open", "high", "low", "close", "volume"]].isna().any().any():
        raise ValueError("OHLCV contains missing or non-numeric values")
    if (frame[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("OHLC prices must be positive")
    if (frame["volume"] < 0).any():
        raise ValueError("Volume cannot be negative")
    frame["datetime"] = pd.to_datetime(frame["datetime"], errors="coerce", utc=True)
    if frame["datetime"].isna().any():
        raise ValueError("datetime contains invalid values")
    frame = frame.sort_values("datetime").drop_duplicates("datetime").reset_index(drop=True)
    if len(frame) < 3:
        raise ValueError("At least 3 candles are required")
    return frame

def _wilder_atr(frame: pd.DataFrame, period: int) -> pd.Series:
    prev_close = frame["close"].shift(1)
    tr = pd.concat([
        frame["high"] - frame["low"],
        (frame["high"] - prev_close).abs(),
        (frame["low"] - prev_close).abs()
    ], axis=1).max(axis=1)
    # Wilder-style smoothing; min_periods avoids pretending early values are fully warmed up.
    return tr.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()

def calculate_indicators(data: pd.DataFrame, config: IndicatorConfig = IndicatorConfig()) -> pd.DataFrame:
    """
    Calculate indicators from completed OHLCV candles.

    Derivatives are backward differences. Optional derivative_smoothing averages
    only current and prior derivative observations, avoiding look-ahead.
    """
    frame = validate_ohlcv(data)
    alpha = config.ema_smoothing / (1.0 + config.ema_period)
    if not 0 < alpha <= 1:
        raise ValueError("Computed EMA alpha must be in (0, 1]; adjust period/smoothing")

    frame["ema"] = frame["close"].ewm(alpha=alpha, adjust=False).mean()
    frame["atr"] = _wilder_atr(frame, config.atr_period)

    raw_slope = frame["ema"].diff()
    if config.derivative_smoothing > 1:
        slope = raw_slope.rolling(
            config.derivative_smoothing,
            min_periods=config.derivative_smoothing
        ).mean()
    else:
        slope = raw_slope

    raw_acceleration = slope.diff()
    if config.derivative_smoothing > 1:
        acceleration = raw_acceleration.rolling(
            config.derivative_smoothing,
            min_periods=config.derivative_smoothing
        ).mean()
    else:
        acceleration = raw_acceleration

    raw_jerk = acceleration.diff()
    if config.derivative_smoothing > 1:
        jerk = raw_jerk.rolling(
            config.derivative_smoothing,
            min_periods=config.derivative_smoothing
        ).mean()
    else:
        jerk = raw_jerk

    frame["ema_slope"] = slope
    frame["ema_acceleration"] = acceleration
    frame["ema_jerk"] = jerk

    safe_atr = frame["atr"].replace(0, np.nan)
    frame["normalized_slope"] = slope / safe_atr
    frame["normalized_acceleration"] = acceleration / safe_atr
    frame["normalized_jerk"] = jerk / safe_atr
    frame["price_ema_distance_atr"] = (frame["close"] - frame["ema"]) / safe_atr

    # Local second-order Taylor extrapolation:
    # EMA(t+h) ~= EMA(t) + slope(t)*h + 0.5*acceleration(t)*h^2.
    # This is a scenario estimate, not a probabilistic forecast.
    for h in config.taylor_horizons:
        frame[f"taylor_ema_{h}"] = (
            frame["ema"] + slope * h + 0.5 * acceleration * (h ** 2)
        )
        frame[f"taylor_delta_{h}"] = frame[f"taylor_ema_{h}"] - frame["ema"]

    frame["price_above_ema"] = frame["close"] > frame["ema"]
    frame["price_below_ema"] = frame["close"] < frame["ema"]
    return frame
