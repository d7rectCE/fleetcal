"""Agreement recovery with an early return after marked forecast divergence."""

import math
from collections import deque
from dataclasses import replace

from fleetcal.agreement import AgreementMonitor, _bounded
from fleetcal.live import _make
from fleetcal.risk import _count

OPENING_WINDOW = 8


class TransitionMonitor(AgreementMonitor):
    """Allow a shorter recovery window after a high-spread post-alert opening."""

    def __init__(self, addresses, *, fast_window, high_spread, fast_spread, fast_loss, **settings):
        self.fast_window = _count("fast_window", fast_window)
        self.high_spread = _bounded("high_spread", high_spread)
        self.fast_spread = _bounded("fast_spread", fast_spread)
        self.fast_loss = _bounded("fast_loss", fast_loss)
        super().__init__(addresses, **settings)
        self._opening = {address: [] for address in addresses}
        self._fast = {address: deque(maxlen=self.fast_window) for address in addresses}

    def update(self, address, loss, control_loss=None, *, tick, flag=False, spread):
        if not isinstance(address, str) or address not in self._states:
            raise ValueError("unknown address")
        state = self._states[address]
        blocked = state.blocked
        result = super().update(address, loss, control_loss, tick=tick, flag=flag, spread=spread)
        if not blocked:
            return result
        opening = self._opening[address]
        fast = self._fast[address]
        if result.recovered:
            opening.clear()
            fast.clear()
            return result
        if len(opening) < OPENING_WINDOW:
            opening.append(float(spread))
            return result
        if math.fsum(opening) < self.high_spread * OPENING_WINDOW:
            return result
        fast.append((float(spread), float(loss)))
        if (
            len(fast) == self.fast_window
            and math.fsum(distance for distance, _ in fast) <= self.fast_spread * self.fast_window
            and math.fsum(candidate for _, candidate in fast) <= self.fast_loss * self.fast_window
        ):
            state.blocked = False
            state.recovery.clear()
            state.detectors = {name: _make(name) for name in state.detectors}
            self._windows[address].clear()
            opening.clear()
            fast.clear()
            return replace(result, status="recovered", recovered=True)
        return result
