"""Paired, time-uniform evidence of excess loss on shared outcomes.

Both predictions must precede the same outcome. Scores are for a selected
interval's mean conditional difference, not for the rarity of the flag.
See docs/paired.md. No historical calibration sample is needed.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from fleetcal.risk import _count, _unit

FRACTIONS = (0.25, 0.50, 0.75, 0.99)
WEIGHTS = (0.10, 0.20, 0.30, 0.40)


@dataclass(frozen=True, slots=True)
class PairedReading:
    """One-based inclusive interval ending now. Only alert authorizes a release."""

    address: str
    tick: int
    flag: bool
    last_flag: int | None
    start: int
    model_mean: float
    control_mean: float
    delta: float
    p_value: float
    fleet_p_value: float
    eligible: bool
    alert: bool
    first_alert: int | None


@dataclass(slots=True)
class _State:
    tick: int = 0
    last_flag: int | None = None
    first_alert: int | None = None
    model_sum: float = 0.0
    control_sum: float = 0.0
    log_total: np.ndarray = field(default_factory=lambda: np.zeros(len(FRACTIONS)))
    starts: list[tuple[float, float]] = field(default_factory=list)
    snapshots: list[np.ndarray] = field(default_factory=list)


class PairedMonitor:
    """Compare the live and control models on every jointly observed fact.

    Freeze the models' prediction rules, scoring policy, tolerance, addresses
    and schedule before data. Missing labels cannot be replaced with zero.
    The input is one pair of bounded losses per tick, never just flagged rows.
    The default permits releases only on native flags. followup allows later
    looks while the most recent flag is inside the selected window. In
    standalone mode every tick is eligible. All readings continue after the
    first release. One release per address, no implicit reset or renewal.
    """

    def __init__(
        self,
        addresses: Sequence[str],
        *,
        horizon: int = 720,
        stride: int = 24,
        delta: float = 0.0,
        alpha: float = 0.05,
        mode: Literal["flags", "standalone"] = "flags",
        followup: int = 0,
    ):
        if (
            not isinstance(addresses, Sequence)
            or isinstance(addresses, (str, bytes))
            or not addresses
            or any(not isinstance(key, str) or not key.strip() for key in addresses)
            or len(set(addresses)) != len(addresses)
        ):
            raise ValueError("use a non-empty sequence of unique model names")
        self._states = {key: _State() for key in addresses}
        self._log_k = math.log(len(self._states))
        self._horizon = _count("horizon", horizon)
        self._stride = _count("stride", stride)
        self._followup = _count("followup", followup, 0)
        if mode not in ("standalone", "flags") or (mode == "standalone" and self._followup):
            raise ValueError("followup requires flags mode, choose flags or standalone")
        self._standalone = mode == "standalone"
        self._delta = _unit("delta", delta)
        alpha = _unit("alpha", alpha)
        if not 0 < alpha < 1 or self._delta >= 1:
            raise ValueError("alpha must be in (0,1) and delta in [0,1)")
        self._threshold = self._log_k - math.log(alpha)
        self._rates = np.array(FRACTIONS) / (1 + self._delta)
        self._log_weights = np.log(WEIGHTS)
        starts = 1 + (self._horizon - 1) // self._stride
        self._log_other = -math.log(2) - math.log(starts)
        self._log_first = math.log(0.5 + 0.5 / starts)

    def update(
        self,
        address: str,
        loss: float,
        control_loss: float,
        *,
        flag: bool = False,
        tick: int | None = None,
    ) -> PairedReading:
        """Consume one matched outcome. Invalid input does not advance the state."""
        if not isinstance(address, str) or address not in self._states:
            raise ValueError("unknown address")
        state = self._states[address]
        t = state.tick + 1
        if t > self._horizon:
            raise ValueError("horizon exhausted, no automatic budget reset")
        if tick is not None and _count("tick", tick) != t:
            raise ValueError(f"expected tick {t} for {address!r}")
        if not isinstance(flag, (bool, np.bool_)):
            raise TypeError("flag must be boolean")
        y = _unit("loss", loss)
        control = _unit("control_loss", control_loss)
        flag = bool(flag)
        if (t - 1) % self._stride == 0:
            state.starts.append((state.model_sum, state.control_sum))
            state.snapshots.append(state.log_total)
        state.model_sum += y
        state.control_sum += control
        state.tick = t
        state.log_total = state.log_total + np.log1p(self._rates * (y - control - self._delta))
        if flag:
            state.last_flag = t
        active = state.last_flag is not None and t - state.last_flag <= self._followup
        eligible = self._standalone or active
        latest = state.last_flag if active and not self._standalone else t
        count = 1 + (latest - 1) // self._stride
        # Mix within a start. The weight over starts pays for the chosen
        # witness, even if other intervals already have large true excess.
        log_values = state.log_total - state.snapshots[:count] + self._log_weights
        peaks = log_values.max(axis=1)
        log_scores = peaks + np.log(np.exp(log_values - peaks[:, None]).sum(axis=1))
        log_scores[0] += self._log_first
        log_scores[1:] += self._log_other
        winner = int(log_scores.argmax())
        score = float(log_scores[winner])
        floor = math.nextafter(0.0, 1.0)
        p = max(floor, math.exp(-max(0.0, score)))
        adjusted = max(floor, math.exp(-max(0.0, score - self._log_k)))
        alert = eligible and state.first_alert is None and score >= self._threshold
        if alert:
            state.first_alert = t
        m0, c0 = state.starts[winner]
        n = t - winner * self._stride
        return PairedReading(
            address,
            t,
            flag,
            state.last_flag,
            winner * self._stride + 1,
            (state.model_sum - m0) / n,
            (state.control_sum - c0) / n,
            self._delta,
            p,
            adjusted,
            eligible,
            alert,
            state.first_alert,
        )
