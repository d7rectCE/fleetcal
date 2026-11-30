"""Score an existing detector's flags against complete normal reference periods."""

from bisect import bisect_left
from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite
from operator import index
from typing import Literal

from fleetcal.period import empirical_tail

CandidateBasis = Literal["empirical", "exchangeable_periods", "fitted_model"]


@dataclass(frozen=True)
class CandidateResult:
    """Both tails refer to this flag's own score, including after an earlier alert."""

    ordinal: int
    score: float | None
    candidate_tail: float | None
    period_tail: float | None
    matching_periods: int
    reference_periods: int
    basis: CandidateBasis
    status: Literal["scored", "no_matching_flags", "missing_score"]

    @property
    def candidate_pvalue(self) -> float | None:
        """Conditional on this ordinal existing and having a score under the null."""
        return self.candidate_tail if self.basis == "exchangeable_periods" else None

    @property
    def period_pvalue(self) -> float | None:
        """Thresholding all flags with this rank controls the first alert in the period."""
        return self.period_tail if self.basis == "exchangeable_periods" else None


@dataclass(frozen=True)
class ReferenceSupport:
    reference_periods: int
    periods_with_scores: int
    matching_periods: int
    scored_flags: int
    score_ceiling: float | None
    flags_at_ceiling: int | None
    periods_at_ceiling: int | None
    period_floor: float
    candidate_floor: float
    period_reachable: bool
    candidate_reachable: bool


@dataclass(frozen=True, init=False)
class CandidateCalibration:
    """A frozen calibration for one detector, score, horizon and observation policy.

    Pass one iterable per comparable reference period. An empty iterable is an
    observed period without flags. None marks a flag with unavailable evidence
    and preserves its ordinal. Exclude unobserved periods according to the
    declared observation policy. Use exchangeable_periods only if complete
    paths, including the initial state and missingness, are exchangeable under
    the null. Conditional ranks do not themselves protect repeated releases.
    """

    reference_periods: int
    basis: CandidateBasis
    _maxima: tuple[float, ...]
    _by_ordinal: tuple[tuple[float, ...], ...]

    def __init__(self, periods: Iterable[Iterable[float | None]], *, basis: CandidateBasis = "empirical"):
        if basis not in ("empirical", "exchangeable_periods", "fitted_model"):
            raise ValueError("unknown calibration basis")
        maxima = []
        by_ordinal: list[list[float]] = []
        count = 0
        for period in periods:
            count += 1
            maximum = None
            for position, score in enumerate(period):
                if score is None:
                    continue
                value = float(score)
                if not isfinite(value):
                    raise ValueError("use None for missing scores")
                while len(by_ordinal) <= position:
                    by_ordinal.append([])
                by_ordinal[position].append(value)
                maximum = value if maximum is None else max(value, maximum)
            if maximum is not None:
                maxima.append(maximum)
        if not count:
            raise ValueError("at least one observed reference period is required")
        object.__setattr__(self, "basis", basis)
        object.__setattr__(self, "reference_periods", count)
        object.__setattr__(self, "_maxima", tuple(sorted(maxima)))
        object.__setattr__(self, "_by_ordinal", tuple(tuple(sorted(group)) for group in by_ordinal))

    def score_candidate(self, ordinal: int, score: float | None) -> CandidateResult:
        """Use the one-based ordinal among all native flags in this period."""
        ordinal = index(ordinal)
        if ordinal < 1:
            raise ValueError("ordinal must be positive")
        group = self._by_ordinal[ordinal - 1] if ordinal <= len(self._by_ordinal) else ()
        if score is None:
            return CandidateResult(
                ordinal, None, None, None, len(group), self.reference_periods, self.basis, "missing_score"
            )
        value = float(score)
        if not isfinite(value):
            raise ValueError("use None for missing scores")
        exceedances = len(self._maxima) - bisect_left(self._maxima, value)
        return CandidateResult(
            ordinal,
            value,
            empirical_tail(group, value),
            (1 + exceedances) / (1 + self.reference_periods),
            len(group),
            self.reference_periods,
            self.basis,
            "scored" if group else "no_matching_flags",
        )

    def support(self, level: float, *, ordinal: int = 1, score_ceiling: float | None = None) -> ReferenceSupport:
        """Rank resolution for a requested level. Without a ceiling the floor is grid-only."""
        ordinal = index(ordinal)
        if not 0 < level < 1 or ordinal < 1:
            raise ValueError("level must be between 0 and 1 and ordinal must be positive")
        group = self._by_ordinal[ordinal - 1] if ordinal <= len(self._by_ordinal) else ()
        scored = sum(map(len, self._by_ordinal))
        cap_flags = cap_days = None
        ordinal_ties = 0
        if score_ceiling is not None:
            if not isfinite(score_ceiling) or (self._maxima and self._maxima[-1] > score_ceiling):
                raise ValueError("ceiling must be finite and bound every reference score")
            cap_days = len(self._maxima) - bisect_left(self._maxima, score_ceiling)
            cap_flags = sum(len(values) - bisect_left(values, score_ceiling) for values in self._by_ordinal)
            ordinal_ties = len(group) - bisect_left(group, score_ceiling)
        period_floor = (1 + (cap_days or 0)) / (1 + self.reference_periods)
        candidate_floor = (1 + ordinal_ties) / (1 + len(group))
        return ReferenceSupport(
            self.reference_periods,
            len(self._maxima),
            len(group),
            scored,
            score_ceiling,
            cap_flags,
            cap_days,
            period_floor,
            candidate_floor,
            period_floor <= level,
            candidate_floor <= level,
        )

    def start_period(self) -> "CandidateMonitor":
        """Start a new counting period. This does not reset the external detector."""
        return CandidateMonitor(self)


class CandidateMonitor:
    """Advance only on native flags. Every flag is evaluated at its own timestamp."""

    def __init__(self, calibration: CandidateCalibration):
        self.calibration = calibration
        self._ordinal = 0

    def on_flag(self, score: float | None) -> CandidateResult:
        result = self.calibration.score_candidate(self._ordinal + 1, score)
        self._ordinal += 1
        return result
