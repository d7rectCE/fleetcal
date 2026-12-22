"""River alarms, detector replay and immediate fleet-wide decisions on a finite plan.

See docs/live.md. One update for every binary outcome, including quiet ticks.
The default evidence is for loss increase, not for flag rarity. A separate
bank of complete null paths can also calibrate the flags themselves.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

import numpy as np
from river import drift

from fleetcal.incidents import _bit
from fleetcal.online import _down, _probability, _up
from fleetcal.risk import RiskMonitor, _count, _stakes, _unit

DETECTOR_NAMES = ("adwin", "ddm", "ph")


def _make(name: str):
    if name == "ph":
        return drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    if name == "ddm":
        return drift.binary.DDM()
    return drift.ADWIN()


def _harmonic_upper(n: int) -> Fraction:
    """Upper bound by upward rounding each summand, with a bounded large-n fallback."""
    # Address plans are normally small. Bound the remainder by dyadic blocks
    # rather than allocating storage proportional to a user-supplied duration.
    cutoff = min(65536, n)
    scale = 1 << 60
    total = sum((scale + j - 1) // j for j in range(1, cutoff + 1))
    blocks = (n - 1).bit_length() - (cutoff - 1).bit_length()
    return Fraction(total, scale) + blocks


def _boundary_rank(reference, window, horizon, stride, delta):
    """Re-evaluate a close binary decision without logarithms or floating-point sums."""
    m, n = len(reference), len(window)
    ref_count, ones = sum(reference), sum(window)
    left, right = _stakes(m, horizon)
    delta = Fraction(delta)
    total = Fraction()
    for a in map(Fraction, left):
        for b in map(Fraction, right):
            x = (n / a - m * (1 / b + delta)) / (m + n)
            x = min(1 - delta, max(Fraction(), x))
            total += ((1 - a) ** ref_count * (1 + b) ** ones) / ((1 - a * x) ** m * (1 + b * (x + delta)) ** n)
    starts = 1 + (horizon - 1) // stride
    return min(Fraction(1), starts * len(left) * len(right) / total)


def _vector(values, name: str) -> tuple[int, ...]:
    if (
        not isinstance(values, (Sequence, np.ndarray))
        or isinstance(values, (str, bytes))
        or np.ndim(values) != 1
        or not len(values)
    ):
        raise ValueError(f"{name} must be a nonempty binary vector")
    if np.ma.isMaskedArray(values) and np.ma.getmaskarray(values).any():
        raise ValueError(f"{name} contains missing observations")
    return tuple(_bit(v) for v in values)


@dataclass(frozen=True, slots=True)
class LiveReading:
    address: str
    period: int
    tick: int
    loss: int
    flags: tuple[str, ...]
    last_flag: int | None
    start: int
    reference_mean: float
    window_mean: float
    p_value: float
    fleet_p_value: float
    level: float
    eligible: bool
    alert: bool
    first_alert: int | None
    decision: str
    risk_p_value: float
    native_tails: dict[str, float]
    native_p_values: dict[str, float]
    score: float | None


class LiveFleet:
    """One finite family of model-period hypotheses with intra-period decisions.

    Freeze the policy before the reference. Each observation is consumed by all
    configured River detectors. One common loss test pays for all looks by
    model, regardless of which detector fired. Optional replay uses detector-
    specific path maxima, and a within-model correction for multiple detectors.
    Each new period starts only when every address has completed the last one.
    """

    def __init__(
        self,
        references: Mapping[str, Sequence[int]],
        *,
        detectors: Sequence[str] = DETECTOR_NAMES,
        periods: int = 1,
        horizon: int = 720,
        stride: int = 24,
        followup: int = 0,
        delta: float = 0.0,
        fleet_budget: float = 0.05,
        fdr: float = 0.05,
        mode: Literal["flags", "standalone"] = "flags",
        decision: Literal["risk", "native"] = "risk",
        calibration_periods: Mapping[str, Sequence[Sequence[int]]] | None = None,
        bank_basis: Literal["empirical", "exchangeable_periods"] = "empirical",
    ):
        if (
            not isinstance(references, Mapping)
            or not references
            or any(not isinstance(a, str) or not a.strip() for a in references)
        ):
            raise ValueError("references must map distinct nonempty addresses to observations")
        self._references = {a: _vector(x, "reference") for a, x in references.items()}
        if len({len(v) for v in self._references.values()}) != 1:
            raise ValueError("all references need the same length")
        if (
            not isinstance(detectors, Sequence)
            or isinstance(detectors, (bytes, str))
            or not detectors
            or any(not isinstance(d, str) or d not in DETECTOR_NAMES for d in detectors)
            or len(set(detectors)) != len(detectors)
        ):
            raise ValueError("detectors must be unique names from adwin, ddm, ph")
        self._names = tuple(detectors)
        self._addresses = tuple(self._references)
        self._k = len(self._addresses)
        self._periods = _count("periods", periods)
        self._horizon = _count("horizon", horizon)
        self._stride = _count("stride", stride)
        self._followup = _count("followup", followup, 0)
        self._delta = _unit("delta", delta)
        if self._delta >= 1 or mode not in ("flags", "standalone") or (mode == "standalone" and self._followup):
            raise ValueError("delta must be below 1 and followup requires flags mode")
        self._mode = mode
        self._decision = decision
        if decision not in ("risk", "native") or bank_basis not in ("empirical", "exchangeable_periods"):
            raise ValueError("unknown decision or bank_basis")
        if bank_basis == "exchangeable_periods" and calibration_periods is None:
            raise ValueError("exchangeable_periods requires a calibration bank")
        if decision == "native" and (
            mode != "flags" or self._followup or self._delta or bank_basis != "exchangeable_periods"
        ):
            raise ValueError("native decisions require exchangeable_periods, flags, delta=0, followup=0")
        budget = _probability(fleet_budget, "fleet_budget", positive=True)
        target = _probability(fdr, "fdr", positive=True)
        if budget >= 1 or target >= 1:
            raise ValueError("fleet_budget and fdr must be below 1")
        self._cap = budget / self._k
        j = 1 + self._k * (self._periods - 1)
        # Preserve attainable exact rank ties on ordinary discrete grids.
        harmonic = (
            sum(Fraction(1, i) for i in range(1, j + 1)) if decision == "native" and j <= 4096 else _harmonic_upper(j)
        )
        self._step = target / (self._k * self._periods * harmonic)
        if min(self._step, self._cap) < sys.float_info.min:
            raise ValueError("the plan needs a representable normal local probability")
        self._formal = bank_basis == "exchangeable_periods"
        self._banks = {}
        if calibration_periods is not None:
            from fleetcal.native import NativeBank

            if not isinstance(calibration_periods, Mapping) or set(calibration_periods) != set(self._addresses):
                raise ValueError("calibration_periods must cover the entire fleet")
            if decision == "native":
                needed = math.ceil(len(self._names) / min(self._step, self._cap)) - 1
                if all(
                    (isinstance(paths, Sequence) or (isinstance(paths, np.ndarray) and paths.ndim > 0))
                    and len(paths) < needed
                    for paths in calibration_periods.values()
                ):
                    raise ValueError(
                        f"unreachable native level: at least {needed} reference periods needed on one address"
                    )
            for address, paths in calibration_periods.items():
                if (
                    not isinstance(paths, (Sequence, np.ndarray))
                    or isinstance(paths, (str, bytes))
                    or (isinstance(paths, np.ndarray) and paths.ndim == 0)
                    or len(paths) == 0
                ):
                    raise ValueError("supply complete calibration periods")
                frozen = tuple(_vector(path, "calibration path") for path in paths)
                if any(len(path) != self._horizon for path in frozen):
                    raise ValueError("calibration horizon mismatch")
                self._banks[address] = {d: NativeBank.fit(frozen, d) for d in self._names}
        self._alerts = 0
        self._period = 0
        self._open_period()

    @property
    def addresses(self) -> tuple[str, ...]:
        return self._addresses

    @property
    def complete(self) -> bool:
        return self._period == self._periods and not self._remaining

    @property
    def cumulative_alerts(self) -> int:
        return self._alerts

    @property
    def level(self) -> float:
        return self._level

    @property
    def native_floor(self) -> dict[str, float]:
        """Best possible union-adjusted per-address rank, ignoring ties."""
        return {
            name: min(1.0, _up(Fraction(len(self._names), next(iter(banks.values())).size + 1)))
            for name, banks in self._banks.items()
        }

    def _open_period(self):
        self._period += 1
        self._exact_level = min(self._cap, self._step * (1 + self._alerts))
        self._level = _down(self._exact_level)
        if self._decision == "native":
            # Compare the exact rank even at a grid boundary such as 1/20.
            self._level = _up(self._exact_level)
        self._remaining = self._k * self._horizon
        self._detectors = {a: {d: _make(d) for d in self._names} for a in self._addresses}
        self._history = {a: [] for a in self._addresses}
        self._first = {}
        self._risk = RiskMonitor(
            self._references,
            horizon=self._horizon,
            stride=self._stride,
            followup=self._followup,
            delta=self._delta,
            mode=self._mode,
            alpha=0.05,
        )

    def update(self, address: str, loss: int, *, period: int, tick: int) -> LiveReading:
        """Validate identity, order and the full observation before advancing any detector."""
        if self.complete:
            raise ValueError("plan exhausted, no automatic renewal")
        if not isinstance(address, str) or address not in self._references:
            raise ValueError("unknown address")
        period = _count("period", period)
        tick = _count("tick", tick)
        loss = _bit(loss)
        expected = len(self._history[address]) + 1
        if period != self._period or tick != expected or tick > self._horizon:
            raise ValueError(f"expected period {self._period}, tick {expected} for {address!r} within the horizon")
        history = self._history[address]
        history.append(loss)
        flags = []
        for name, obj in self._detectors[address].items():
            obj.update(loss)
            if obj.drift_detected:
                flags.append(name)
        # Vanishing terms in the log-sum-exp mixture are expected on long
        # windows. A caller's NumPy policy must not interrupt a half-used tick.
        with np.errstate(under="ignore"):
            risk = self._risk.update(address, loss, tick=tick, flag=bool(flags))
        tails = {}
        score = None
        if self._banks and flags:
            from fleetcal.native import flag_score

            score = float(flag_score(history))
            if not math.isfinite(score):
                raise ArithmeticError("nonfinite native score")
            tails = {d: self._banks[address][d].tail(score) for d in flags}
        ps = tails.copy() if self._formal else {}
        p = risk.p_value
        passed = p <= self._level
        fleet_p = risk.fleet_p_value
        if self._decision == "risk" and p < 1 and math.isclose(p, self._level, rel_tol=1e-9):
            rank = _boundary_rank(
                self._references[address], history[risk.start - 1 :], self._horizon, self._stride, self._delta
            )
            # Compare at the advertised (downward rounded) risk cutoff.
            p = _up(rank)
            passed = rank <= self._level
            fleet_p = _up(min(Fraction(1), rank * self._k))
        if self._decision == "native":
            rank = Fraction(1)
            if flags:
                rank = min(self._banks[address][d].tail_fraction(score) for d in flags)
                rank = min(Fraction(1), rank * len(self._names))
            p = _up(rank)
            fleet_p = _up(min(Fraction(1), rank * self._k))
            passed = rank <= self._exact_level
        eligible = risk.eligible
        alert = eligible and address not in self._first and passed
        if alert:
            self._alerts += 1
            self._first[address] = tick
        reading = LiveReading(
            address,
            period,
            tick,
            loss,
            tuple(flags),
            risk.last_flag,
            risk.start,
            risk.reference_mean,
            risk.window_mean,
            p,
            fleet_p,
            self._level,
            eligible,
            alert,
            self._first.get(address),
            self._decision,
            p if self._decision == "risk" else risk.p_value,
            tails,
            ps,
            score,
        )
        self._remaining -= 1
        if not self._remaining and self._period < self._periods:
            self._open_period()
        return reading
