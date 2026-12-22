"""Recurrent paired monitoring with recovery based on agreement and loss."""

import math
from collections import deque
from dataclasses import replace
from numbers import Real

from fleetcal.live import _make
from fleetcal.recurrent import RecurrentMonitor


def _bounded(name, value):
    if not isinstance(value, Real) or isinstance(value, bool) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be a number in [0, 1]")
    return float(value)


class AgreementMonitor(RecurrentMonitor):
    """Recover when forecast spread and candidate loss both meet their limits."""

    def __init__(self, addresses, *, agreement_limit, loss_limit, **settings):
        self.agreement_limit = _bounded("agreement_limit", agreement_limit)
        self.loss_limit = _bounded("loss_limit", loss_limit)
        if settings.get("references") is not None:
            raise ValueError("agreement recovery requires paired losses")
        super().__init__(addresses, **settings)
        self._windows = {address: deque(maxlen=self.recovery) for address in addresses}

    def update(self, address, loss, control_loss=None, *, tick, flag=False, spread):
        spread = _bounded("spread", spread)
        if not isinstance(address, str) or address not in self._states:
            raise ValueError("unknown address")
        state = self._states[address]
        blocked = state.blocked
        if blocked:
            prior_tail = state.recovery[1:]
            detectors = state.detectors
        result = super().update(address, loss, control_loss, tick=tick, flag=flag)
        if not blocked:
            return result
        window = self._windows[address]
        window.append((spread, float(loss)))
        recovered = (
            len(window) == self.recovery
            and math.fsum(distance for distance, _ in window) <= self.agreement_limit * self.recovery
            and math.fsum(candidate for _, candidate in window) <= self.loss_limit * self.recovery
        )
        if recovered:
            window.clear()
            if not result.recovered:
                state.blocked = False
                state.recovery.clear()
                state.detectors = {name: _make(name) for name in detectors}
                return replace(result, status="recovered", recovered=True)
        elif result.recovered:
            state.blocked = True
            state.detectors = detectors
            if self.recovery > 1:
                state.recovery[:] = [*prior_tail, float(loss) - float(control_loss)]
            return replace(result, status="recovering", recovered=False)
        return result
