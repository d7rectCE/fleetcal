"""Replay a saved finite-horizon calibration without recalibrating on every hour."""

import json
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Calibration:
    maxima: np.ndarray
    center: float
    scale: float
    horizon: int
    window: int = 168
    minimum_window: int = 135
    allowance: float = 0.25
    margin: float = 1.0

    def __post_init__(self):
        maxima = np.array(self.maxima, dtype=float, copy=True)
        if maxima.ndim != 2 or maxima.shape[1] != 2 or len(maxima) == 0:
            raise ValueError("Store sorted bootstrap maxima with two score columns")
        if np.isnan(maxima).any() or np.isposinf(maxima).any() or np.any(maxima[1:] < maxima[:-1]):
            raise ValueError("Bootstrap maxima must be ordered within each score")
        if self.scale <= 0 or not np.isfinite(self.center) or not np.isfinite(self.scale):
            raise ValueError("Invalid reference location or scale")
        if not 1 <= self.minimum_window <= self.window <= self.horizon:
            raise ValueError("Invalid horizon, mean window or p-value multiplier")
        if not np.isfinite(self.margin) or self.margin < 1 or not np.isfinite(self.allowance):
            raise ValueError("Expected a finite CUSUM allowance and p-value margin >= 1")
        maxima.setflags(write=False)
        object.__setattr__(self, "maxima", maxima)

    def save(self, path, metadata):
        header = {
            "center": self.center,
            "scale": self.scale,
            "horizon": self.horizon,
            "window": self.window,
            "minimum_window": self.minimum_window,
            "allowance": self.allowance,
            "margin": self.margin,
        }
        temporary = path.with_suffix(".tmp.npz")
        np.savez_compressed(temporary, maxima=self.maxima, settings=json.dumps(header), metadata=json.dumps(metadata))
        temporary.replace(path)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            settings = json.loads(data["settings"].item())
            metadata = json.loads(data["metadata"].item())
            return cls(data["maxima"], **settings), metadata

    def thresholds(self, q):
        if not 0 < q < 1:
            raise ValueError("The local level must lie strictly between zero and one")
        size = len(self.maxima)
        level = self.margin * (np.arange(1, size + 1) / (size + 1))
        rank = np.searchsorted(level, q, side="right")
        return self.maxima[-rank] if rank else np.array([np.inf, np.inf])


class PeriodState:
    """Track first alarms for one model and one predeclared calendar period."""

    def __init__(self, calibration, q):
        self.calibration = calibration
        self.thresholds = calibration.thresholds(q)
        self.hour = 0
        self.running_cusum = 0.0
        self.window_sum = 0.0
        self.window_count = 0
        self.maxima = np.array([-np.inf, -np.inf])
        self.first = np.full(2, calibration.horizon, dtype=int)

    def update(self, residual):
        saved = self.calibration
        if self.hour >= saved.horizon:
            raise ValueError("Create a new state for the next calendar period")
        if np.isfinite(residual):
            value = (abs(residual) - saved.center) / saved.scale
            self.running_cusum = max(0.0, self.running_cusum + value - saved.allowance)
            self.maxima[0] = max(self.maxima[0], self.running_cusum)
            self.window_sum += value
            self.window_count += 1
        self.hour += 1
        if self.hour % saved.window == 0:
            if self.window_count >= saved.minimum_window:
                self.maxima[1] = max(self.maxima[1], self.window_sum / self.window_count)
            self.window_count = 0
            self.window_sum = 0.0
        fresh = (self.first == saved.horizon) & (self.maxima > self.thresholds)
        self.first[fresh] = self.hour - 1
        return fresh

    def p_values(self):
        saved = self.calibration
        size = len(saved.maxima)
        counts = [
            size - np.searchsorted(saved.maxima[:, idx], value, side="left") for idx, value in enumerate(self.maxima)
        ]
        return np.minimum(1, saved.margin * ((np.asarray(counts) + 1.0) / (size + 1)))
