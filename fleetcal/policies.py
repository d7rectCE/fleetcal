"""Two separate repeat-decision policies validated in E172 and E173.

The historic experiment implementations are frozen for reproducibility.
These classes expose the same policies without importing experiment files.
Both use the exact spending, epoch and joint-decision primitives of stepup.
"""

from collections import deque
from collections.abc import Sequence
from dataclasses import replace
from numbers import Integral

from fleetcal.confirmation import ConfirmationBatch, FleetConfirmation, _advance, _Epoch, _stepup, _unit, _vector


class PersistentStepUp(FleetConfirmation):
    """E173. Require enough observations after the current winning flag.

    The current p is still shown during the wait. An early crossing is never
    carried forward. The minimum applies to the interval, not to the age of a
    change. Keep the entire batch and never reset the ledger at report dates.
    The fixed alternative 0.25 and default minimum 128 target sustained changes.
    """

    def __init__(self, k: int, *, min_length: int = 128, alpha: float = 0.05):
        if isinstance(min_length, bool) or not isinstance(min_length, Integral) or min_length < 1:
            raise ValueError("min_length must be a positive integer")
        super().__init__(k, mode="stepup", alpha=alpha, alternatives=(0.25,))
        self._min_length = int(min_length)

    @property
    def min_length(self) -> int:
        return self._min_length

    def update(self, losses: Sequence[float], flags: Sequence[bool | int]) -> ConfirmationBatch:
        """Rank eligible addresses while retaining the original multiplicity."""
        losses, flags = _vector(losses, "losses"), _vector(flags, "flags")
        if len(losses) != len(self._states) or len(flags) != len(self._states):
            raise ValueError("provide exactly k losses and k flags")
        t = self.time + 1
        rows, ranking, future = [], [], []
        for i, state in enumerate(self._states):
            loss = _unit(losses[i], "loss", binary_ok=True)
            flag = _unit(flags[i], "flag", binary_ok=True)
            if flag not in (0, 1):
                raise ValueError("flags must be binary")
            row, next_state = _advance(t, i, state, loss, flag, self._bets)
            rows.append(row)
            future.append(next_state)
            eligible = not row.flag_time or t - row.flag_time >= self.min_length
            ranking.append(row if eligible else replace(row, score=0.0, p=1.0))
        accepted = _stepup(ranking, self._alpha, self._issued)
        for i in accepted:
            rows[i] = replace(rows[i], alert=True)
            future[i] = _Epoch(rows[i].epoch + 1)
        batch = ConfirmationBatch(t, tuple(rows), None, False, self._issued + len(accepted))
        self._states, self._time, self._issued = tuple(future), t, batch.cumulative_alerts
        return batch


class RecoveryGate(FleetConfirmation):
    """E172. Hold new flags after an alert until <=19 errors in 128 new bits.

    Keep updating the raw detector every tick. The gate can stay closed
    indefinitely. This policy does not impose E173's minimum interval length.
    """

    def __init__(self, k: int):
        super().__init__(k, mode="stepup", alpha=0.05, alternatives=(0.25,))
        self._queues: list[deque[int] | None] = [None] * int(k)
        self._suppressed = 0

    @property
    def suppressed(self) -> int:
        return self._suppressed

    @property
    def closed(self) -> tuple[bool, ...]:
        return tuple(queue is not None for queue in self._queues)

    def update(self, losses: Sequence[bool | int], flags: Sequence[bool | int]) -> ConfirmationBatch:
        """A qualifying bit can reopen an address for a flag at this tick."""
        values, raw = _vector(losses, "losses"), _vector(flags, "flags")
        if len(values) != len(self._queues) or len(raw) != len(self._queues):
            raise ValueError("provide exactly k losses and k flags")
        # Validate all slots before changing even one recovery window.
        bits = [_unit(v, "loss", binary_ok=True) for v in values]
        passed = [_unit(v, "flag", binary_ok=True) for v in raw]
        if any(v not in (0, 1) for v in bits + passed):
            raise ValueError("the recovery policy requires binary losses and flags")
        for i, q in enumerate(self._queues):
            if q is None:
                continue
            q.append(int(bits[i]))
            if len(q) == 128 and sum(q) <= 19:
                self._queues[i] = None
            else:
                self._suppressed += int(passed[i])
                passed[i] = 0
        batch = super().update(bits, passed)
        for row in batch.rows:
            if row.alert:
                self._queues[row.address] = deque(maxlen=128)
        return batch
