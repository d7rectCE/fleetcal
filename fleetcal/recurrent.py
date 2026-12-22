"""Rolling recovery and predictable stake selection for the episode API."""

import math

import numpy as np

from fleetcal.episodes import EpisodeMonitor

RULES = ("fixed80", "fixed90", "agreement", "frequency")


def choose_stake(rule, past, mismatches, negative):
    """Choose only at a global start, before seeing its first outcome."""
    if rule == "agreement":
        return 0.99 if not mismatches else 0.80
    if rule == "frequency":
        return max(0.35, min(0.90, 0.10 / (0.10 + 2 * negative / past))) if mismatches else 0.85
    return 0.80 if rule == "fixed80" else 0.90


class RecurrentMonitor(EpisodeMonitor):
    """Repeated monitoring with a rolling, fully post-decision recovery window.

    A stake is predictable and then constant for its entire suffix. This
    preserves the AM-GM argument in EpisodeMonitor. The first-start bonus
    is paid at tick one only. Later alarms discard all active windows.
    No clock, money or reference is refreshed by recovery.

    The paired p-value tests whether *all* currently contributing suffixes
    ending now have average conditional excess at most delta. first_start
    and last_start specify their grid, not a localized change interval.
    An alert and a recovery are distinct events. During recovery p=1 is
    an abstention. External flags are accepted at every tick.
    """

    def __init__(self, addresses, *, rule="fixed80", first_mass=0.0, **settings):
        if rule not in RULES or first_mass not in (0.0, 0.25, 0.50) or isinstance(first_mass, bool):
            raise ValueError("use a registered stake and first-start mass")
        if "profile" in settings or (settings.get("references") is not None and (rule != "fixed80" or first_mass)):
            raise ValueError("stake selection applies only to paired data")
        super().__init__(addresses, **settings)
        self._rule = rule
        self._initial = first_mass
        self._previous = {a: [0, 0] for a in addresses}

    def _paired(self, state, gap, flag, active):
        t = state.tick
        if (t - 1) % self.stride == 0:
            previous = state.mismatch_counts
            stake = choose_stake(self._rule, t - 1, *previous) / (1 + self.delta)
            mass = (1 - self._initial) / self._n + (self._initial if t == 1 else 0)
            if state.log_total is None:
                state.log_total = np.array([math.log(mass)])
                state.window_rates = np.array([stake])
            else:
                state.log_total = np.append(state.log_total, math.log(mass))
                state.window_rates = np.append(state.window_rates, stake)
        with np.errstate(under="ignore"):
            state.log_total += np.log1p(state.window_rates * (gap - self.delta))
            last = state.last_flag if active else t
            end = 1 + (last - state.first) // self.stride
            log_e = float(np.logaddexp.reduce(state.log_total[:end]))
        floor = math.nextafter(0.0, 1.0)
        p = max(floor, math.exp(-max(0.0, log_e)))
        adj = max(floor, math.exp(-max(0.0, log_e - self._log_k)))
        return p, adj, state.first, state.first + (end - 1) * self.stride

    def update(self, address, loss, control_loss=None, *, tick, flag=False):
        if not isinstance(address, str) or address not in self._states:
            raise ValueError("unknown address")
        s = self._states[address]
        # Base class validates inputs, handles all detector state and clears
        # a failed full block. Keep its tail to try the next overlapping block.
        prior = s.recovery[1:] if s.blocked and len(s.recovery) == self.recovery - 1 and self.recovery > 1 else None
        s.mismatch_counts = self._previous[address]
        result = super().update(address, loss, control_loss, tick=tick, flag=flag)
        if self._refs is None:
            gap = float(loss) - float(control_loss)
            s.mismatch_counts[0] += int(gap != 0)
            s.mismatch_counts[1] += int(gap < 0)
        elif prior is not None:
            ref = self._refs[address]
            gap = float(loss) - sum(ref) / len(ref)
        if prior is not None and not result.recovered:
            s.recovery[:] = [*prior, gap]
        return result
