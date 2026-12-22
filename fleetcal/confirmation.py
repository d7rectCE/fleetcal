"""Causal confirmation of a detector flag on subsequent bounded losses.

The claim concerns the winning interval (flag_time, time]. Its conditional
mean loss, averaged over that interval, exceeds 0.15 + 0.30 / length. Each
conditional expectation uses the information available before that loss,
including the history of the whole fleet. See E166 for the martingale bound.
The detector and any refits must be causal. Do not select or drop observations
after seeing their values. A fresh instance starts a new statistical family.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from numbers import Integral, Real
from sys import float_info

from numpy import bool_, ndarray

_B = 0.15
_C = 0.30
_MODES = ("first", "global", "spending", "stepup", "renewal")
_LOG_CAP = math.log(1e100)


def _vector(values, name: str) -> tuple:
    if not isinstance(values, (Sequence, ndarray)) or isinstance(values, (str, bytes)):
        raise TypeError(f"{name} must be an ordered vector")
    if isinstance(values, ndarray) and values.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    return tuple(values)


def _unit(value, name: str, *, binary_ok: bool = False) -> float:
    if isinstance(value, (bool, bool_)) and binary_ok:
        return float(value)
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be real")
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be in [0, 1]")
    return float(value)


def _alpha(value) -> float:
    alpha = _unit(value, "alpha")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be strictly between zero and one")
    return alpha


def renewal_budget(alpha: float) -> float:
    """Conservative binary64 solution of g (1 - log g) = alpha in (0, 1)."""
    return _root(_alpha(alpha))


@lru_cache(maxsize=32)
def _root(alpha: float) -> float:
    # Bracket in high precision; float log rounds to zero near the flat endpoint.
    with localcontext() as ctx:
        ctx.prec = 60
        target = min(Decimal(str(alpha)), Decimal.from_float(alpha))
        low, high = Decimal(0), target
        for _ in range(96):
            mid = (low + high) / 2
            if mid * (1 - mid.ln()) <= target:
                low = mid
            else:
                high = mid
        result = float(low)
        return math.nextafter(result, 0.0) if Decimal.from_float(result) > low else result


@dataclass(frozen=True, slots=True)
class ConfirmationRow:
    """One current interval, with zero-based address and one-based times.

    flag_p pays for the chosen alternative. p also pays for choosing a flag
    in this epoch. Neither pays for selecting the address or epoch. Neither
    is the probability that a model is healthy. Missing or retired candidates
    have score 0, p 1 and zero flag indices.
    """

    time: int
    address: int
    epoch: int
    flag_time: int = 0
    flag_number: int = 0
    alternative: float | None = None
    flag_p: float | None = None
    score: float = 0.0
    p: float = 1.0
    alert: bool = False


@dataclass(frozen=True, slots=True)
class ConfirmationBatch:
    """One indivisible decision. A global alert makes no address-level claim."""

    time: int
    rows: tuple[ConfirmationRow, ...]
    global_p: float | None
    global_alert: bool
    cumulative_alerts: int


@dataclass(frozen=True, slots=True)
class _Bet:
    alternative: float
    intercept: float
    on_zero: float
    on_one: float


def _bets(alternatives, weights) -> tuple[_Bet, ...]:
    rates = tuple(_unit(r, "alternative") for r in _vector(alternatives, "alternatives"))
    if len(rates) not in (1, 2) or len(set(rates)) != len(rates) or not all(_B < r < 1 for r in rates):
        raise ValueError("specify one or two distinct alternatives strictly between 0.15 and 1")
    if weights is None:
        weights = (1.0 / len(rates),) * len(rates)
    weights = tuple(_unit(w, "weight") for w in _vector(weights, "weights"))
    if len(weights) != len(rates) or min(weights) <= 0 or sum(Fraction(str(w)) for w in weights) != 1:
        raise ValueError("provide one positive weight per alternative, summing to one")
    return tuple(
        _Bet(r, math.log(w) - _C * (r - _B) / (_B * (1 - _B)), (1 - r) / (1 - _B), r / _B)
        for r, w in zip(rates, weights)
    )


@dataclass(frozen=True, slots=True)
class _Branch:
    log_score: float
    start: int
    number: int
    alternative: float


@dataclass(frozen=True, slots=True)
class _Epoch:
    index: int = 1
    count: int = 0
    branches: tuple[_Branch, ...] = ()


def _advance(time, address, state, loss, flag, bets):
    """One maximum per alternative suffices since all its starts share a factor."""
    branches = []
    winner = None
    count = state.count + int(flag)
    for bet, old in zip(bets, state.branches or (None,) * len(bets)):
        current = None
        if old is not None:
            increment = math.log((1 - loss) * bet.on_zero + loss * bet.on_one)
            current = _Branch(old.log_score + increment, old.start, old.number, old.alternative)
            if winner is None or current.log_score > winner.log_score:
                winner = current
        # A flag at t can win from t+1 only. Ties keep the earlier branch.
        if flag:
            initial = bet.intercept - math.log(count * (count + 1))
            if current is None or initial > current.log_score:
                current = _Branch(initial, time, count, bet.alternative)
        if current is not None:
            branches.append(current)
    future = _Epoch(state.index, count, tuple(branches))
    if winner is None:
        return ConfirmationRow(time, address, state.index), future
    # Limit only the reported/decision score. Future updates retain the full log.
    score = 1e100 if winner.log_score >= _LOG_CAP else math.exp(winner.log_score)
    j = winner.number
    flag_log = winner.log_score + math.log(j * (j + 1))
    row = ConfirmationRow(
        time,
        address,
        state.index,
        winner.start,
        j,
        winner.alternative,
        max(float_info.min, math.exp(min(0.0, -flag_log))),
        score,
        1.0 / max(1.0, score),
    )
    return row, future


def _stepup(rows, alpha, issued):
    eligible = [(r.score / (r.epoch * (r.epoch + 1)), r.address) for r in rows if r.score * alpha >= 1]
    eligible.sort(key=lambda pair: -pair[0])
    # A smaller prefix may fail while a larger one passes.
    size = max(
        (m for m, (z, _) in enumerate(eligible, start=1) if z * (issued + m) * alpha >= len(rows)),
        default=0,
    )
    return {i for _, i in eligible[:size]}


class FleetConfirmation:
    """Confirm online flags across k fixed addresses, with one loss per tick.

    The default 'first' retires each address after its first accepted claim.
    'global' tests the fleet once by averaging current scores. It does not
    identify an address. 'spending' divides alpha over addresses and epochs.
    'stepup' uses the cumulative number of accepted claims including the
    entire current batch. 'renewal' spends renewal_budget(alpha)/k per epoch.
    The last two modes target expected supremum cumulative FDP. Only accepted
    local claims start new epochs. Never reset on a discarded flag or refit.

    Use one or two fixed alternatives r in (0.15, 1), with positive weights
    summing to one (default equal). Within an epoch the j-th flag gets weight
    1/(j*(j+1)). Score is the maximum weighted evidence, capped at 1e100.
    Current p-values refer to current intervals, not historical minima.
    """

    def __init__(
        self,
        k: int,
        *,
        mode: str = "first",
        alpha: float = 0.05,
        alternatives: Sequence[float] = (0.40,),
        weights: Sequence[float] | None = None,
    ):
        if isinstance(k, bool) or not isinstance(k, Integral) or k < 1:
            raise ValueError("k must be a positive integer")
        if not isinstance(mode, str) or mode not in _MODES:
            raise ValueError(f"mode must be one of {_MODES}")
        self._mode = mode
        self._alpha = _alpha(alpha)
        self._budget = renewal_budget(alpha) if mode == "renewal" else self._alpha
        self._bets = _bets(alternatives, weights)
        self._states = (_Epoch(),) * int(k)
        self._time = self._issued = 0
        self._stopped = False

    @property
    def time(self) -> int:
        return self._time

    @property
    def cumulative_alerts(self) -> int:
        return self._issued

    @property
    def stopped(self) -> bool:
        return self._stopped

    def update(self, losses: Sequence[float], flags: Sequence[bool | int]) -> ConfirmationBatch:
        """Validate one full, synchronous tick, then commit all decisions together.

        Include retired slots. Their observations are validated but ignored.
        The loss at the flag itself does not count towards its confirmation.
        A flag concurrent with acceptance on the same address is discarded.
        """
        if self._stopped:
            raise RuntimeError("the monitoring family is complete")
        k = len(self._states)
        losses, flags = _vector(losses, "losses"), _vector(flags, "flags")
        if len(losses) != k or len(flags) != k:
            raise ValueError("provide exactly k losses and k flags")
        rows, future = [], []
        for i, state in enumerate(self._states):
            loss = _unit(losses[i], "loss", binary_ok=True)
            flag = _unit(flags[i], "flag", binary_ok=True)
            if flag not in (0, 1):
                raise ValueError("flags must be binary")
            if state is None:
                row, next_state = ConfirmationRow(self._time + 1, i, 1), None
            else:
                row, next_state = _advance(self._time + 1, i, state, loss, flag, self._bets)
            rows.append(row)
            future.append(next_state)

        global_p, global_alert = None, False
        if self._mode == "global":
            global_p = 1.0 / max(1.0, math.fsum(r.score for r in rows) / k)
            global_alert = global_p <= self._alpha
            accepted = set()
        elif self._mode == "stepup":
            accepted = _stepup(rows, self._alpha, self._issued)
        else:
            accepted = {
                r.address
                for r in rows
                if r.score * self._budget >= k * (r.epoch * (r.epoch + 1) if self._mode == "spending" else 1)
            }
        for i in accepted:
            rows[i] = replace(rows[i], alert=True)
            future[i] = None if self._mode == "first" else _Epoch(rows[i].epoch + 1)
        issued = self._issued + len(accepted) + int(global_alert)
        batch = ConfirmationBatch(self._time + 1, tuple(rows), global_p, global_alert, issued)
        self._states = tuple(future)
        self._time, self._issued = batch.time, issued
        self._stopped = global_alert or (self._mode == "first" and issued == k)
        return batch
