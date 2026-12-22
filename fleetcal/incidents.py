"""Binary incident monitor: require increased loss and more starts of error runs."""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from numbers import Real
from typing import Literal

import numpy as np

from fleetcal.risk import RiskMonitor, RiskReading, _count, _unit


def _bit(value: Real) -> int:
    if isinstance(value, (bool, np.bool_)):
        return int(value)
    if not isinstance(value, Real) or value not in (0, 1):
        raise ValueError("binary loss must be 0 or 1")
    return int(value)


@dataclass(frozen=True, slots=True)
class IncidentReading:
    """Two reported intervals, in original ticks, for one compound decision.

    onset_start..onset_end includes only observations following a zero.
    When ready is false there was too little reference support. Even when
    ready is true, the first opportunity may not yet have occurred.
    """

    address: str
    tick: int
    flag: bool
    last_flag: int | None
    ready: bool
    eligible: bool
    start: int
    onset_start: int | None
    onset_end: int | None
    onset_observations: int
    risk_p: float
    onset_p: float
    p_value: float
    fleet_p_value: float
    alert: bool
    first_alert: int | None


@dataclass(slots=True)
class _History:
    previous: int
    times: list[int] = field(default_factory=list)
    onset: RiskReading | None = None
    first_alert: int | None = None


class IncidentMonitor:
    """Gate action on both total error risk and run-onset risk increasing.

    Freeze the opportunity count before observing any reference. Feed every
    consecutive binary loss, including the first after the reference. The
    onset comparison uses only the first onset_count reference opportunities
    and starts a second clock for the same opportunities in monitoring.
    The two component p-values are diagnostics, only alert grants a release.
    This policy intentionally loses sensitivity to longer existing incidents.
    """

    def __init__(
        self,
        references: Mapping[str, Sequence[float] | np.ndarray],
        *,
        onset_count: int = 480,
        horizon: int = 720,
        stride: int = 24,
        alpha: float = 0.05,
        mode: Literal["flags", "standalone"] = "flags",
        followup: int = 0,
    ):
        count = _count("onset_count", onset_count)
        if not isinstance(references, Mapping) or not references:
            raise ValueError("references must be a nonempty address mapping")
        self._alpha = _unit("alpha", alpha)
        if self._alpha / (2 * len(references)) < sys.float_info.min:
            raise ValueError("the per-component level must be a normal positive float")
        all_bits = {}
        selected = {}
        self._history: dict[str, _History] = {}
        for address, values in references.items():
            if (
                not isinstance(values, (Sequence, np.ndarray))
                or isinstance(values, (str, bytes))
                or (isinstance(values, np.ndarray) and values.ndim != 1)
                or not len(values)
            ):
                raise ValueError("each reference must be a nonempty ordered vector")
            data = [_bit(y) for y in values]
            all_bits[address] = data
            self._history[address] = _History(data[-1])
            eligible = [data[i] for i in range(1, len(data)) if data[i - 1] == 0][:count]
            if len(eligible) == count:
                selected[address] = eligible
        self._risk = RiskMonitor(all_bits, horizon=horizon, stride=stride, mode=mode, followup=followup, alpha=alpha)
        self._supported = frozenset(selected)
        self._onset = RiskMonitor(selected, horizon=horizon, stride=stride, mode="standalone") if selected else None

    def update(self, address: str, loss: int, *, flag: bool = False, tick: int | None = None) -> IncidentReading:
        """Observe one consecutive fact. A missing or invalid observation is not a zero."""
        y = _bit(loss)
        risk = self._risk.update(address, y, flag=flag, tick=tick)
        history = self._history[address]
        ready = address in self._supported
        if ready and history.previous == 0:
            assert self._onset is not None
            history.onset = self._onset.update(address, y, tick=len(history.times) + 1)
            history.times.append(risk.tick)
        history.previous = y
        onset = history.onset
        second = onset.p_value if onset else 1.0
        # The null that is true may switch over time. Charge each component
        # half the budget even if the other has already provided evidence.
        p = min(1.0, 2 * max(risk.p_value, second))
        adjusted = min(1.0, len(self._history) * p)
        eligible = ready and onset is not None and risk.eligible
        alert = eligible and history.first_alert is None and adjusted <= self._alpha
        if alert:
            history.first_alert = risk.tick
        return IncidentReading(
            address,
            risk.tick,
            risk.flag,
            risk.last_flag,
            ready,
            eligible,
            risk.start,
            history.times[onset.start - 1] if onset else None,
            history.times[-1] if onset else None,
            onset.tick - onset.start + 1 if onset else 0,
            risk.p_value,
            second,
            p,
            adjusted,
            alert,
            history.first_alert,
        )
