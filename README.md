# EMA Quantitative Trading System — Stage 1

Research-only mathematical core for a single-EMA, M30 strategy across BTCUSD, XAUUSD and NAS100.

**This package does not place trades or connect to a broker.** It calculates indicators and local Taylor approximations for research/backtesting.

## Included
- Configurable single EMA (default period 20, conventional smoothing factor 2)
- ATR volatility normalization
- EMA slope, acceleration and jerk using backward differences
- Price-to-EMA distance
- First- and second-order Taylor EMA approximations at 1, 2, 3 and 5 candles
- Input validation and unit tests

## Important conventions
- All calculations use completed candles supplied to the engine.
- Derivatives are backward-looking; no centered rolling windows or future data.
- Taylor estimates are local extrapolations, not guaranteed forecasts.
- M30 means each row represents one 30-minute candle. The engine does not resample data.

## Setup
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows Git Bash:
source .venv/Scripts/activate
pip install -r requirements.txt
```

## Input CSV
Required columns: `datetime, open, high, low, close, volume`

```bash
python examples/run_indicators.py path/to/BTCUSD_M30.csv
```

The output is written to `output/indicators.csv`.

## Initial defaults
- Timeframe: M30 (data supplied by the user)
- EMA period: 20 (research default; configurable)
- EMA smoothing factor: 2
- ATR period: 14
- Taylor horizons: 1, 2, 3, 5 candles

These are starting research settings, not optimized parameters. They must be evaluated out-of-sample with realistic spread, commission and slippage before any demo execution.
