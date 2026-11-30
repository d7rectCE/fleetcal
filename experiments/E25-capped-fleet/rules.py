"""Shared experimental baselines and vectorized fixed-threshold replay."""

import numpy as np

from fleetcal import CappedFleetCalibration
from fleetcal.period import _rank_at_level, strict_threshold

BUDGET = 0.05
METHODS = ("bonferroni", "uncapped_max", "one_early", "one_close", "two_crc", "two_max")


def thresholds(reference):
    members = reference.shape[1]
    with_one = CappedFleetCalibration(reference, max_alerts=1, budget=BUDGET).threshold
    with_two = CappedFleetCalibration(reference, max_alerts=2, budget=BUDGET).threshold
    max_bank = tuple(sorted(reference.max(axis=1)))
    bonferroni = np.array([strict_threshold(sorted(member), BUDGET / members) for member in reference.T])
    return bonferroni, with_one, with_one, with_one, with_two, strict_threshold(max_bank, BUDGET / 2)


def emissions(paths, cutoff, method):
    horizon, members = paths.shape
    crosses = paths > cutoff
    first = np.where(crosses.any(axis=0), crosses.argmax(axis=0) + 1, 0)
    chosen = np.flatnonzero(first)
    if method in ("bonferroni", "uncapped_max") or not chosen.size:
        return first
    result = np.zeros(members, dtype=int)
    if method == "one_close":
        result[int(paths.max(axis=0).argmax())] = horizon
        return result
    scores = paths[first[chosen] - 1, chosen]
    cap = 1 if method == "one_early" else 2
    selected = chosen[np.lexsort((chosen, -scores, first[chosen]))[:cap]]
    result[selected] = first[selected]
    return result


def leave_one_out(reference, level, cap):
    """Vector of capped count thresholds, one for each excluded row."""
    roles, members = reference.shape
    rank = _rank_at_level(level, roles) - cap + 1
    if rank <= 0:
        return np.full(roles, np.inf)
    top = np.partition(reference, members - cap, axis=1)[:, -cap:].ravel()
    owners = np.repeat(np.arange(roles), cap)
    leading = np.argsort(top)[-(rank + cap) :][::-1]
    valid = owners[leading] != np.arange(roles)[:, None]
    enough = valid.cumsum(axis=1) >= rank
    return top[leading[enough.argmax(axis=1)]]
