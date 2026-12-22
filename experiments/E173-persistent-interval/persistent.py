"""E173. Exclude short winning intervals before the simultaneous step-up decision."""

from collections.abc import Sequence
from dataclasses import replace
from numbers import Integral

from fleetcal.confirmation import ConfirmationBatch, _advance, _alpha, _bets, _Epoch, _stepup, _unit, _vector


class PersistentStepUp:
    """One synchronous continuing fleet, E166 losses in [0,1] and E173 r=0.25.

    At tick t only the current winner on each address can enter step-up.
    Its interval (flag_time, t] must contain at least min_length observations.
    Scores and p in the returned rows remain the *unfiltered* current values.
    Only alert is a decision. A short winner neither locks in a crossing nor
    promotes a different, older candidate. The original fleet size stays fixed.

    Each accepted claim resets that address's candidates for the next epoch.
    Flags on the acceptance tick are ignored on accepted addresses only.
    All flags and losses must be causal. Do not restart the ledger on each
    calendar block or erase a claim after it has contributed to the batch.
    """

    def __init__(self, k: int, *, min_length: int = 128, alpha: float = 0.05):
        for name, value in (("k", k), ("min_length", min_length)):
            if isinstance(value, bool) or not isinstance(value, Integral) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        self._min_length = int(min_length)
        self._alpha = _alpha(alpha)
        self._states = (_Epoch(),) * int(k)
        self._bets = _bets((0.25,), None)
        self._time = self._issued = 0

    @property
    def time(self) -> int:
        return self._time

    @property
    def cumulative_alerts(self) -> int:
        return self._issued

    @property
    def min_length(self) -> int:
        return self._min_length

    def update(self, losses: Sequence[float], flags: Sequence[bool | int]) -> ConfirmationBatch:
        """Validate both vectors before committing one atomic batch."""
        losses, flags = _vector(losses, "losses"), _vector(flags, "flags")
        if len(losses) != len(self._states) or len(flags) != len(self._states):
            raise ValueError("provide exactly k losses and k flags")
        t = self._time + 1
        rows, ranked, future = [], [], []
        for i, state in enumerate(self._states):
            y = _unit(losses[i], "loss", binary_ok=True)
            flag = _unit(flags[i], "flag", binary_ok=True)
            if flag not in (0, 1):
                raise ValueError("flags must be binary")
            row, new_state = _advance(t, i, state, y, flag, self._bets)
            rows.append(row)
            future.append(new_state)
            # Zero only the ranking copy. The unfiltered row still describes
            # the winner, and the next tick uses the original branch state.
            if row.flag_time and t - row.flag_time < self._min_length:
                ranked.append(replace(row, score=0.0, p=1.0))
            else:
                ranked.append(row)
        accepted = _stepup(ranked, self._alpha, self._issued)
        for i in accepted:
            rows[i] = replace(rows[i], alert=True)
            future[i] = _Epoch(rows[i].epoch + 1)
        batch = ConfirmationBatch(t, tuple(rows), None, False, self._issued + len(accepted))
        self._states = tuple(future)
        self._time, self._issued = t, batch.cumulative_alerts
        return batch
