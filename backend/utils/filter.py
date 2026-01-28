from __future__ import annotations

import math


class LowPassFilter:
    def __init__(self, initial_value: float | None = None) -> None:
        self._value = initial_value

    def apply(self, value: float, alpha: float) -> float:
        if self._value is None:
            self._value = value
        else:
            self._value = alpha * value + (1.0 - alpha) * self._value
        return self._value


class OneEuroFilter:
    def __init__(
        self,
        min_cutoff: float = 1.0,
        beta: float = 0.0,
        d_cutoff: float = 1.0,
    ) -> None:
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self._x_filter = LowPassFilter()
        self._dx_filter = LowPassFilter(0.0)
        self._last_time: float | None = None
        self._last_value: float | None = None

    def _alpha(self, cutoff: float, dt: float) -> float:
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def filter(self, value: float, timestamp: float) -> float:
        if self._last_time is None:
            self._last_time = timestamp
            self._last_value = value
            return self._x_filter.apply(value, 1.0)
        dt = max(timestamp - self._last_time, 1e-6)
        previous = self._last_value if self._last_value is not None else value
        dx = (value - previous) / dt
        edx = self._dx_filter.apply(dx, self._alpha(self.d_cutoff, dt))
        cutoff = self.min_cutoff + self.beta * abs(edx)
        filtered = self._x_filter.apply(value, self._alpha(cutoff, dt))
        self._last_time = timestamp
        self._last_value = filtered
        return filtered


class OneEuroFilter2D:
    def __init__(
        self,
        min_cutoff: float = 1.0,
        beta: float = 0.0,
        d_cutoff: float = 1.0,
    ) -> None:
        self._fx = OneEuroFilter(min_cutoff, beta, d_cutoff)
        self._fy = OneEuroFilter(min_cutoff, beta, d_cutoff)

    def filter(self, x: float, y: float, timestamp: float) -> tuple[float, float]:
        return self._fx.filter(x, timestamp), self._fy.filter(y, timestamp)
