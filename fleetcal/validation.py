"""Chronological validation of a frozen candidate rule on a regular UTC day grid."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from operator import index
from typing import Literal

import numpy as np

from fleetcal.candidates import CandidateCalibration, ReferenceSupport

Slot = Literal["observed", "missing", "unsupported"]


@dataclass(frozen=True)
class ValidationDay:
    """Flags are keyed by slot. Episode windows are disjoint [start, end) slots within this UTC day."""

    day: date
    slots: Sequence[Slot]
    normal_proxy: bool
    flags: Mapping[int, float | None]
    baseline_flags: Sequence[int]
    episodes: Sequence[tuple[int, int]] = ()


@dataclass(frozen=True)
class DayEvaluation:
    day: date
    normal_proxy: bool
    missing: int
    unsupported: int
    candidates: int
    scored: int
    first_alert: int | None
    baseline_alert: int | None
    episodes: int
    native_opportunities: int
    native_first_hits: int
    retained_first_hits: int
    hits: int
    baseline_hits: int
    delays: tuple[int, ...]
    baseline_delays: tuple[int, ...]


@dataclass(frozen=True)
class TransferValidation:
    support: ReferenceSupport
    days: tuple[DayEvaluation, ...]
    normal_days: int
    normal_alert_days: int
    baseline_normal_alert_days: int
    normal_rate_interval: tuple[float, float] | None
    burden_difference_interval: tuple[float, float] | None
    detection_difference_interval: tuple[float, float] | None
    comparable_burden: bool
    supported_gain: bool


def _slots(values, width):
    positions = sorted(index(value) for value in values)
    if len(set(positions)) != len(positions) or any(s < 0 or s >= width for s in positions):
        raise ValueError("invalid or duplicate slot")
    return positions


def _evaluate(calibration, item, level, ceiling):
    width = len(item.slots)
    if not isinstance(item.normal_proxy, (bool, np.bool_)):
        raise TypeError("normal_proxy must be boolean")
    if any(s not in ("observed", "missing", "unsupported") for s in item.slots):
        raise ValueError("invalid slot status")
    flags = _slots(item.flags, width)
    baseline = _slots(item.baseline_flags, width)
    if any(item.slots[i] == "missing" for i in [*flags, *baseline]):
        raise ValueError("a missing detector input cannot produce a native flag")
    issued = None
    scored = 0
    monitor = calibration.start_period()
    for slot in flags:
        score = item.flags[slot]
        if score is not None and (item.slots[slot] != "observed" or (ceiling is not None and score > ceiling)):
            raise ValueError("score violates the declared support or ceiling")
        result = monitor.on_flag(score)
        if result.period_tail is not None:
            scored += 1
            if issued is None and result.period_tail <= level:
                issued = slot
    other = baseline[0] if baseline else None
    delays, baseline_delays = [], []
    opportunities = first_hits = retained = last_end = 0
    for start, end in item.episodes:
        start, end = index(start), index(end)
        if not last_end <= start < end <= width:
            raise ValueError("episode windows must be ordered, disjoint and inside the day")
        last_end = end
        opportunities += any(start <= s < end for s in flags)
        native_hit = bool(flags and start <= flags[0] < end)
        first_hits += native_hit
        if issued is not None and start <= issued < end:
            delays.append(issued - start)
            retained += native_hit
        if other is not None and start <= other < end:
            baseline_delays.append(other - start)
    return DayEvaluation(
        item.day,
        item.normal_proxy,
        item.slots.count("missing"),
        item.slots.count("unsupported"),
        len(flags),
        scored,
        issued,
        other,
        len(item.episodes),
        opportunities,
        first_hits,
        retained,
        len(delays),
        len(baseline_delays),
        tuple(delays),
        tuple(baseline_delays),
    )


def _ratio_interval(numer, denom, picks, coverage):
    """Skip undefined or degenerate bootstrap intervals; they do not establish equivalence."""
    if np.count_nonzero(denom) < 2:
        return None
    d = denom[picks].sum(axis=1)
    valid = d > 0
    if valid.sum() < 0.95 * len(picks):
        return None
    rates = numer[picks].sum(axis=1)[valid] / d[valid]
    if np.min(rates) == np.max(rates):
        return None
    lower = (1 - coverage) / 2
    return tuple(map(float, np.quantile(rates, [lower, 1 - lower])))


def validate_transfer(
    reference: Mapping[date, Sequence[float | None]],
    holdout: Sequence[ValidationDay],
    *,
    level: float = 0.05,
    score_ceiling: float | None = None,
    block_days: int = 14,
    resamples: int = 2000,
    seed: int = 0,
    burden_margin: float = 0.01,
) -> TransferValidation:
    """Compare a frozen rule and a development-tuned baseline on the same later days.

    Supply complete, consecutive UTC test dates (including wholly missing days),
    a constant slot width, and a separately chosen normal-day proxy. Include
    observed quiet reference days as []. Fit preprocessing and tune the baseline
    before the evaluation period. Intervals are descriptive paired calendar-block
    bootstraps. They do not certify exchangeability or a false-alarm bound.
    """
    block_days, resamples = index(block_days), index(resamples)
    if block_days < 1 or resamples < 2 or not 0 < burden_margin < 1:
        raise ValueError("invalid block size, resample count or equivalence margin")
    calibration = CandidateCalibration(reference.values())
    support = calibration.support(level, score_ceiling=score_ceiling)
    if not holdout or max(reference) >= holdout[0].day:
        raise ValueError("holdout must start strictly after all reference dates")
    width = len(holdout[0].slots)
    if not width:
        raise ValueError("at least one slot per day is required")
    rows = []
    for i, item in enumerate(holdout):
        if item.day != holdout[0].day + timedelta(days=i) or len(item.slots) != width:
            raise ValueError("holdout requires consecutive equal-width calendar days")
        if item.normal_proxy and all(s == "missing" for s in item.slots):
            raise ValueError("a wholly unobserved day cannot establish normal exposure")
        rows.append(_evaluate(calibration, item, level, score_ceiling))
    # Aggregate sufficient counts by calendar block before resampling; identical picks for both rules.
    counts = np.array(
        [
            (
                int(d.normal_proxy),
                int(d.normal_proxy and d.first_alert is not None),
                int(d.normal_proxy and d.baseline_alert is not None),
                d.episodes,
                d.hits - d.baseline_hits,
            )
            for d in rows
        ]
    )
    blocks = np.add.reduceat(counts, np.arange(0, len(rows), block_days), axis=0)
    proxy, alerts, baseline, events, gain = blocks.T
    rng = np.random.default_rng(seed)
    picks = rng.integers(len(blocks), size=(resamples, len(blocks)))
    rate_ci = _ratio_interval(alerts, proxy, picks, 0.95)
    diff_ci = _ratio_interval(alerts - baseline, proxy, picks, 0.90)
    gain_ci = _ratio_interval(gain, events, picks, 0.95)
    equivalent = diff_ci is not None and -burden_margin <= diff_ci[0] and diff_ci[1] <= burden_margin
    return TransferValidation(
        support,
        tuple(rows),
        int(proxy.sum()),
        int(alerts.sum()),
        int(baseline.sum()),
        rate_ci,
        diff_ci,
        gain_ci,
        equivalent,
        equivalent and gain_ci is not None and gain_ci[0] > 0,
    )
