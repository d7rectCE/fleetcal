"""Recurrent paired monitoring with an additional recovery condition."""

import math
from collections import deque
from dataclasses import replace
from numbers import Real

from fleetcal.recurrent import RecurrentMonitor


class GuardedMonitor(RecurrentMonitor):
    """Require the post-alert guard mean to stay within the configured band."""

    def __init__(self, addresses, *, guard_limit, rule="fixed80", first_mass=0.0, **settings):
        if not isinstance(guard_limit, Real) or isinstance(guard_limit, bool) or not 0 <= guard_limit <= 1:
            raise ValueError("guard_limit must be a number in [0, 1]")
        if settings.get("references") is not None:
            raise ValueError("guarded recovery requires paired losses")
        super().__init__(addresses, rule=rule, first_mass=first_mass, **settings)
        self.guard_limit = float(guard_limit)
        self._guards = {address: deque(maxlen=self.recovery) for address in addresses}

    def update(self, address, loss, control_loss=None, *, tick, flag=False, guard):
        if not isinstance(guard, Real) or isinstance(guard, bool) or not -1 <= guard <= 1:
            raise ValueError("guard must be a number in [-1, 1]")
        if not isinstance(address, str) or address not in self._states:
            raise ValueError("unknown address")
        guard = float(guard)
        state = self._states[address]
        blocked = state.blocked
        if blocked:
            prior_tail = state.recovery[1:]
            detectors = state.detectors
        result = super().update(address, loss, control_loss, tick=tick, flag=flag)
        if not blocked:
            return result
        window = self._guards[address]
        window.append(guard)
        if not result.recovered:
            return result
        if abs(math.fsum(window)) <= self.guard_limit * self.recovery:
            window.clear()
            return result
        state.blocked = True
        state.detectors = detectors
        if self.recovery > 1:
            state.recovery[:] = [*prior_tail, float(loss) - float(control_loss)]
        return replace(result, status="recovering", recovered=False)
