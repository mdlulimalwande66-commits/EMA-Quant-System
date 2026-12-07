from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class IndicatorConfig:
    ema_period: int = 20
    ema_smoothing: float = 2.0
    atr_period: int = 14
    derivative_smoothing: int = 1
    taylor_horizons: Tuple[int, ...] = (1, 2, 3, 5)

    def __post_init__(self):
        if self.ema_period < 1:
            raise ValueError("ema_period must be >= 1")
        if self.ema_smoothing <= 0:
            raise ValueError("ema_smoothing must be > 0")
        if self.atr_period < 1:
            raise ValueError("atr_period must be >= 1")
        if self.derivative_smoothing < 1:
            raise ValueError("derivative_smoothing must be >= 1")
        if not self.taylor_horizons or any(h < 1 for h in self.taylor_horizons):
            raise ValueError("Taylor horizons must be positive integers")
