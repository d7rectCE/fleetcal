"""Native ranks and capped proposals on complete, aligned reference periods.

The score scale, event eligibility, horizon and initial detector states have
to be frozen outside this module. None denotes a fully observed tick without
an eligible score. Never replace a missing log by an empty period.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from math import inf, isfinite
from numbers import Integral, Real
from typing import Literal

import numpy as np

from fleetcal.fleet import CappedFleetCalibration, CappedFleetMonitor

PanelBasis = Literal["empirical", "exchangeable_panels", "dominating_panels", "iid_dominating_panels"]
_DOMINATING = ("dominating_panels", "iid_dominating_panels")
# First m for which (1 - 0.05)**m <= 0.05. One fixed panel threshold only.
_WILKS_MIN = 59


def _positive(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return int(value)


def _score(value: float | None) -> float:
    if value is None:
        return -inf
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError("use finite real scores or None")
    try:
        score = float(value)
    except OverflowError as error:
        raise ValueError("score out of range") from error
    if not isfinite(score) or (isinstance(value, Integral) and int(score) != int(value)):
        raise ValueError("invalid or imprecise score")
    return score


def _row(values: Sequence[float | None], size: int) -> tuple[float, ...]:
    if isinstance(values, (str, bytes, bytearray)) or not isinstance(values, (Sequence, np.ndarray)):
        raise TypeError("scores must be an ordered sequence or a vector")
    if isinstance(values, memoryview) and values.format.lstrip("@=<>!") in ("b", "B", "c"):
        raise TypeError("decode byte buffers into numeric scores before calibration or monitoring")
    if isinstance(values, (np.ndarray, memoryview)) and values.ndim != 1:
        raise ValueError("a one-dimensional score vector is required")
    row = tuple(_score(value) for value in values)
    if len(row) != size:
        raise ValueError("one score or None is required per address, in the registered order")
    return row


def _rank(ordered: tuple[float, ...], value: float, reviewed: bool) -> dict:
    denominator = len(ordered) + 1
    rank = denominator - bisect_left(ordered, value)
    tail = rank / denominator
    return {"rank": rank, "denominator": denominator, "tail": tail, "p_value": tail if reviewed else None}


@dataclass(frozen=True, init=False)
class PanelCalibration:
    """One bank for the global null, individual ranks and E25 proposals.

    exchangeable_panels covers only the all-null question. dominating_panels
    also requires the entire vector of healthy maxima in a mixed period to be
    dominated by the corresponding components of an exchangeable null panel,
    under one coupling with the same bank. iid_dominating_panels additionally
    assumes independent identically distributed null panels after training.
    These are assertions by the caller, never inferred from observed scores.
    """

    addresses: tuple[str, ...]
    horizon: int
    basis: PanelBasis
    fixed_maximum: bool
    rule: CappedFleetCalibration
    _fleet: tuple[float, ...] = field(repr=False)
    _local: tuple[tuple[float, ...], ...] = field(repr=False)
    _finite_support: int = field(repr=False)

    def __init__(
        self,
        addresses: Sequence[str],
        reference_maxima: Iterable[Sequence[float | None]],
        *,
        horizon: int,
        max_alerts: int = 1,
        basis: PanelBasis = "empirical",
        fixed_maximum: bool = False,
    ):
        if isinstance(addresses, (str, bytes)) or not isinstance(addresses, Sequence):
            raise TypeError("an ordered sequence of addresses is required")
        names = tuple(addresses)
        if not names or any(not isinstance(s, str) or not s.strip() for s in names) or len(set(names)) != len(names):
            raise ValueError("addresses must be unique nonempty strings")
        horizon = _positive(horizon, "horizon")
        cap = _positive(max_alerts, "max_alerts")
        if cap > len(names):
            raise ValueError("max_alerts exceeds the number of addresses")
        if type(basis) is not str or basis not in ("empirical", "exchangeable_panels", *_DOMINATING):
            raise ValueError("unknown panel basis")
        if type(fixed_maximum) is not bool or (fixed_maximum and cap != 1):
            raise ValueError("fixed_maximum must be boolean and requires max_alerts=1 when enabled")
        if isinstance(reference_maxima, Mapping):
            raise TypeError("pass reference rows explicitly, not mapping keys")
        rows = [_row(row, len(names)) for row in reference_maxima]
        if not rows:
            raise ValueError("at least one complete reference panel is required")
        # E25 at rank one implements the strict maximum. Below 59, disable
        # this fixed-bank option altogether (rank zero) instead of falling back.
        budget = 1 / max(len(rows) + 1, _WILKS_MIN + 1) if fixed_maximum else 0.05
        rule = CappedFleetCalibration(
            rows,
            max_alerts=cap,
            budget=budget,
            null_basis="exchangeable_dominating_panels" if basis in _DOMINATING else "empirical",
        )
        object.__setattr__(self, "addresses", names)
        object.__setattr__(self, "horizon", horizon)
        object.__setattr__(self, "basis", basis)
        object.__setattr__(self, "fixed_maximum", fixed_maximum)
        object.__setattr__(self, "rule", rule)
        object.__setattr__(self, "_fleet", tuple(sorted(map(max, rows))))
        object.__setattr__(self, "_local", tuple(tuple(sorted(col)) for col in zip(*rows, strict=True)))
        # E25 retains at most cap finite entries from each complete panel.
        support = sum(min(cap, len(row) - row.count(-inf)) for row in rows)
        object.__setattr__(self, "_finite_support", support)

    def diagnostics(self) -> dict:
        """Resolution is necessary, never sufficient for useful power."""
        m, k, cap = self.rule.reference_periods, len(self.addresses), self.rule.max_alerts
        need = _WILKS_MIN if self.fixed_maximum else 20 * cap - 1
        order = 1 if self.fixed_maximum else (m + 1) // 20 - cap + 1
        status = "ready" if self.rule.ready else "insufficient_history" if m < need else "no_finite_threshold"
        scope = "empirical"
        if self.fixed_maximum and self.basis == "iid_dominating_panels":
            scope = "fixed_level_95"
        elif self.basis in _DOMINATING:
            scope = "marginal"
        return {
            "members": k,
            "reference_periods": m,
            "rank_floor": 1 / (m + 1),
            "fleet_budget": 0.05,
            "local_minimum_periods": 20 * k - 1,
            "fleet_minimum_periods": 19,
            "minimum_periods": need,
            "missing_periods": max(0, need - m),
            "threshold_order": order if m >= need else None,
            "finite_support": self._finite_support,
            "max_alerts": cap,
            "rule": "fixed_maximum" if self.fixed_maximum else "capped",
            "threshold": self.rule.threshold if self.rule.ready else None,
            "ready": self.rule.ready,
            "status": status,
            "proposal_scope": scope,
            "p_value_scope": "empirical" if self.basis == "empirical" else "marginal",
            "local_p_values": self.basis in _DOMINATING,
        }

    def monitor(self) -> PanelMonitor:
        return PanelMonitor(self)


class PanelMonitor:
    """Consume one period, emitting proposals immediately, never retrospectively."""

    def __init__(self, calibration: PanelCalibration):
        self._bank = calibration
        self._gate = CappedFleetMonitor(calibration.rule, horizon=calibration.horizon)
        self._maxima = [-inf] * len(calibration.addresses)
        self._proposals: list[dict] = []

    def observe(self, scores: Sequence[float | None]) -> tuple[str, ...]:
        """One ordered tick. Returned addresses are subject to proposal_scope."""
        c = self._bank
        row = _row(scores, len(c.addresses))
        chosen = self._gate.observe(row)
        self._maxima = list(map(max, row, self._maxima))
        if chosen:
            tail = _rank(c._fleet, max(self._maxima), False)["tail"]
            for i in chosen:
                self._proposals.append(
                    {"tick": self._gate.elapsed, "address": c.addresses[i], "score": row[i], "fleet_tail_at_tick": tail}
                )
        return tuple(c.addresses[i] for i in chosen)

    def closed_ranks(self, mode: Literal["fleet", "local"]) -> dict[str, Fraction]:
        """Exact p-values for a separate, prespecified DualBudgetMonitor plan."""
        if type(mode) is not str or mode not in ("fleet", "local"):
            raise ValueError("choose fleet or local")
        if self._bank.fixed_maximum:
            raise ValueError("fixed-maximum proposals are a separate policy")
        result = self.result()
        if not result["closed"]:
            raise ValueError("online decisions require a closed period")
        records = {"fleet": result["fleet"]} if mode == "fleet" else result["local"]
        if any(record["p_value"] is None for record in records.values()):
            raise ValueError("a justified p-value is required for every scheduled test")
        return {name: Fraction(item["rank"], item["denominator"]) for name, item in records.items()}

    def result(self) -> dict:
        """Snapshot of running ranks. Only a closed period can enter online control."""
        c = self._bank
        return {
            "elapsed": self._gate.elapsed,
            "closed": self._gate.elapsed == c.horizon,
            "fleet": _rank(c._fleet, max(self._maxima), c.basis != "empirical"),
            "local": {
                name: _rank(c._local[i], self._maxima[i], c.basis in _DOMINATING) for i, name in enumerate(c.addresses)
            },
            "proposals": [item.copy() for item in self._proposals],
        }
