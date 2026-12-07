import argparse
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ema_quant import IndicatorConfig, calculate_indicators

def main():
    parser = argparse.ArgumentParser(description="Calculate EMA derivatives and Taylor estimates.")
    parser.add_argument("csv", help="OHLCV CSV with datetime,open,high,low,close,volume")
    parser.add_argument("--ema-period", type=int, default=20)
    parser.add_argument("--atr-period", type=int, default=14)
    args = parser.parse_args()

    source = Path(args.csv)
    data = pd.read_csv(source)
    config = IndicatorConfig(ema_period=args.ema_period, atr_period=args.atr_period)
    result = calculate_indicators(data, config)

    output_dir = ROOT / "output"
    output_dir.mkdir(exist_ok=True)
    output = output_dir / f"{source.stem}_indicators.csv"
    result.to_csv(output, index=False)
    print(f"Saved: {output}")
    print(result.tail(5).to_string(index=False))

if __name__ == "__main__":
    main()
