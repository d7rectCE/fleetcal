"""Immediate evidence for increased average conditional loss, including at a native flag.

See docs/risk.md for the null, joint reference/test guarantee and proof. This
does NOT test the rarity of the detector output conditional on a flag.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from numbers import Integral, Real
from typing import Literal

import numpy as np


def _count(name: str, x: int, minimum: int = 1) -> int:
    if isinstance(x, bool) or not isinstance(x, Integral) or x < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return int(x)


def _unit(name: str, x: Real) -> float:
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, Real) or not 0 <= x <= 1:
        raise ValueError(f"{name} must be a finite number in [0, 1]")
    return float(x)


def _stakes(m: int, horizon: int) -> tuple[np.ndarray, np.ndarray]:
    """Cross two grids chosen solely by design, never by observed losses."""
    odds = np.array([1 / 32, 1 / 8, 1 / 2, 1.5, 4.0]) * (horizon / m)
    return np.minimum(odds / (1 + odds), 0.99), np.array([0.25, 0.75, 2.0, 6.0, 18.0])


def _log_bound(m: int, n: np.ndarray, a: np.ndarray, b: np.ndarray, delta: float) -> np.ndarray:
    """Maximum log denominator under the null, shape (lengths, ref bets, live bets)."""
    length = n[:, None, None]
    left, right = a[None, :, None], b[None, None, :]
    x = np.clip((length / left - m * (1 / right + delta)) / (length + m), 0.0, 1.0 - delta)
    return m * np.log1p(-left * x) + length * np.log1p(right * (x + delta))


@dataclass(frozen=True, slots=True)
class RiskReading:
    """All times are local, 1-based, with both ends included. One release per address."""

    address: str
    tick: int
    flag: bool
    last_flag: int | None
    start: int
    reference_mean: float
    window_mean: float
    delta: float
    p_value: float
    fleet_p_value: float
    eligible: bool
    alert: bool
    first_alert: int | None


@dataclass(slots=True)
class _Stream:
    reference_mean: float
    log_reference: np.ndarray
    tick: int = 0
    last_flag: int | None = None
    first_alert: int | None = None
    total: float = 0.0
    log_total: np.ndarray = field(default_factory=lambda: np.zeros(5))
    # Prefix snapshots immediately before the predeclared starts.
    offsets: list[float] = field(default_factory=list)
    snapshots: list[np.ndarray] = field(default_factory=list)


class RiskMonitor:
    """Test bounded losses against a separate, fixed-length earlier sample.

    Freeze addresses, lengths, loss, delta and observation policy before the
    reference. For every address pass *all* observations once, in order, even
    with no flag. In flags mode, followup=0 restricts release to native flags.
    A positive followup allows that many later observations while keeping
    the latest flag inside the reported interval. Monitoring continues after
    the first release, without another grant of alpha.

    p_value pays for all looks and starts for this address. fleet_p_value
    also pays for all addresses. The guarantee averages over both samples,
    not conditionally on a particular reference or on a detector firing.
    """

    def __init__(
        self,
        references: Mapping[str, Sequence[float] | np.ndarray],
        *,
        horizon: int = 720,
        stride: int = 24,
        delta: float = 0.0,
        alpha: float = 0.05,
        mode: Literal["flags", "standalone"] = "flags",
        followup: int = 0,
    ):
        if not isinstance(references, Mapping) or not references:
            raise ValueError("references must be a nonempty address mapping")
        self._horizon = _count("horizon", horizon)
        self._stride = _count("stride", stride)
        self._followup = _count("followup", followup, 0)
        self._delta = _unit("delta", delta)
        self._alpha = _unit("alpha", alpha)
        if self._delta >= 1 or not 0 < self._alpha < 1:
            raise ValueError("delta must be in [0,1) and alpha in (0,1)")
        if mode not in ("flags", "standalone") or (mode == "standalone" and self._followup):
            raise ValueError("choose flags or standalone, followup is only for flags")
        self._mode = mode
        self._starts = 1 + (self._horizon - 1) // self._stride
        self._streams: dict[str, _Stream] = {}
        self._m = 0
        for address, values in references.items():
            if not isinstance(address, str) or not address.strip():
                raise ValueError("addresses must be nonempty strings")
            if (
                not isinstance(values, (Sequence, np.ndarray))
                or isinstance(values, (str, bytes))
                or (isinstance(values, np.ndarray) and values.ndim != 1)
                or not len(values)
            ):
                raise ValueError("each reference must be a nonempty ordered vector")
            if not self._m:
                self._m = len(values)
                self._a, self._b = _stakes(self._m, self._horizon)
            if len(values) != self._m:
                raise ValueError("all references must have the same length")
            losses = np.fromiter((_unit("reference loss", x) for x in values), dtype=float, count=self._m)
            log_reference = np.log1p(-losses[:, None] * self._a).sum(axis=0)
            self._streams[address] = _Stream(float(losses.mean()), log_reference)
        self._log_cost = math.log(self._starts) + math.log(len(self._a) * len(self._b))
        # One shared table, bounded even when a very long horizon is specified.
        self._bounds = self._bound(np.arange(1, min(self._horizon, 4096) + 1))

    def _bound(self, n: np.ndarray) -> np.ndarray:
        return _log_bound(self._m, n, self._a, self._b, self._delta)

    def update(self, address: str, loss: float, *, flag: bool = False, tick: int | None = None) -> RiskReading:
        """Consume one observation. Invalid inputs never advance the stream."""
        if not isinstance(address, str) or address not in self._streams:
            raise ValueError("unknown address")
        stream = self._streams[address]
        t = stream.tick + 1
        if t > self._horizon:
            raise ValueError("horizon exhausted, no automatic budget reset")
        if tick is not None and _count("tick", tick) != t:
            raise ValueError(f"expected tick {t} for {address!r}")
        y = _unit("loss", loss)
        if not isinstance(flag, (bool, np.bool_)):
            raise TypeError("flag must be boolean")
        flag = bool(flag)
        if (t - 1) % self._stride == 0:
            stream.offsets.append(stream.total)
            stream.snapshots.append(stream.log_total)
        stream.tick = t
        stream.total += y
        stream.log_total = stream.log_total + np.log1p(self._b * y)
        if flag:
            stream.last_flag = t
        active = stream.last_flag is not None and t - stream.last_flag <= self._followup
        eligible = self._mode == "standalone" or active
        latest = stream.last_flag if self._mode == "flags" and active else t
        count = 1 + (latest - 1) // self._stride
        lengths = t - self._stride * np.arange(count)
        bound = self._bounds[lengths - 1] if t <= len(self._bounds) else self._bound(lengths)
        live = stream.log_total - stream.snapshots[:count]
        values = stream.log_reference[None, :, None] + live[:, None, :] - bound
        # Mix bets *within* a start. Maximize across starts so the witness
        # interval is meaningful even if other intervals violate their nulls.
        peaks = values.max(axis=(1, 2))
        sums = np.exp(values - peaks[:, None, None]).sum(axis=(1, 2))
        log_scores = peaks + np.log(sums) - self._log_cost
        winner = int(log_scores.argmax())
        log_score = float(log_scores[winner])
        log_k = math.log(len(self._streams))
        floor = math.nextafter(0.0, 1.0)
        p = max(floor, math.exp(-max(0.0, log_score)))
        adjusted = max(floor, math.exp(-max(0.0, log_score - log_k)))
        # A rounded subnormal probability must never decide a release.
        alert = eligible and stream.first_alert is None and log_score >= log_k - math.log(self._alpha)
        if alert:
            stream.first_alert = t
        return RiskReading(
            address,
            t,
            flag,
            stream.last_flag,
            1 + winner * self._stride,
            stream.reference_mean,
            (stream.total - stream.offsets[winner]) / int(lengths[winner]),
            self._delta,
            p,
            adjusted,
            eligible,
            alert,
            stream.first_alert,
        )
