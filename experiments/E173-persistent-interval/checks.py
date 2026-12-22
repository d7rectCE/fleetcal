"""Small boundary checks and a direct oracle independent of fleetcal's verification code."""

import math

import numpy as np
from persistent import PersistentStepUp

from fleetcal.confirmation import FleetConfirmation


def direct(bits, flags, length):
    """Enumerate all flags from their own start. Prefix sums count binary losses."""
    _n, k = bits.shape
    counts = np.vstack((np.zeros(k, dtype=np.int64), bits.cumsum(axis=0))).T.tolist()
    candidates = [[] for _ in range(k)]
    epochs = [1] * k
    log_one, log_zero = math.log(5 / 3), math.log(15 / 17)
    issued = 0
    for t, trigger in enumerate(flags.tolist(), start=1):
        winners, adjusted = [], []
        for i in range(k):
            best, start, j = -math.inf, 0, 0
            c = counts[i]
            for number, s in enumerate(candidates[i], 1):
                y = c[t] - c[s]
                value = y * log_one + (t - s - y) * log_zero - 4 / 17 - math.log(number * (number + 1))
                if value > best:
                    best, start, j = value, s, number
            z = min(1e100, math.exp(min(best, 240.0)))
            eligible = start > 0 and t - start >= length and z >= 20
            adjusted.append(z / (epochs[i] * (epochs[i] + 1)) if eligible else 0)
            winners.append((start, j, epochs[i], z))
        # Fixed-point characterization, without sorting or calling _stepup.
        accepted = set()
        for m in range(k, 0, -1):
            hits = {i for i in range(k) if adjusted[i] * (issued + m) >= 20 * k}
            if len(hits) >= m:
                assert len(hits) == m
                accepted = hits
                break
        for i in range(k):
            if i in accepted:
                epochs[i] += 1
                candidates[i].clear()
            elif trigger[i]:
                candidates[i].append(t)
        issued += len(accepted)
        yield winners, accepted, issued


def verify_row(batch, oracle):
    winners, accepted, issued = oracle
    if batch.cumulative_alerts != issued or accepted != {r.address for r in batch.rows if r.alert}:
        raise AssertionError(f"Different packet at {batch.time}")
    for r, (s, j, v, z) in zip(batch.rows, winners, strict=True):
        if (r.flag_time, r.flag_number, r.epoch) != (s, j, v):
            raise AssertionError(f"Different winner at {r.time}, address {r.address}")
        if not math.isclose(r.score, z, rel_tol=1e-8, abs_tol=1e-290):
            raise AssertionError(f"Different score at {r.time}, address {r.address}")


def smoke():
    for length in (1, 64, 128):
        monitor = PersistentStepUp(3, min_length=length)
        original = FleetConfirmation(3, mode="stepup", alternatives=(0.25,))
        bits = np.zeros((300, 3), dtype=np.uint8)
        bits[:, :2] = 1
        bits[1:14, 2] = 1
        flags = np.zeros_like(bits)
        flags[0] = 1
        flags[1::7, :2] = 1
        oracle = direct(bits, flags, length)
        for y, f, check in zip(bits, flags, oracle, strict=True):
            batch = monitor.update(y, f)
            verify_row(batch, check)
            if length == 1:
                assert batch == original.update(y, f)
            else:
                if batch.time == length:
                    assert batch.cumulative_alerts == 0
                if batch.time == length + 1:
                    assert [r.alert for r in batch.rows] == [True, True, False]
                assert not batch.rows[2].alert  # Early crossing expires.
        assert monitor.cumulative_alerts >= 4
    # The latest winner is too young, even though a losing older flag qualifies.
    monitor = PersistentStepUp(1, min_length=32)
    for t in range(1, 45):
        row = monitor.update([t > 23], [t in (1, 23)]).rows[0]
    assert math.exp(-4 / 17) * (15 / 17) ** 22 * (5 / 3) ** 21 / 2 > 40
    assert row.flag_number == 2 and row.flag_time == 23 and not row.alert
    # An immature second address cannot increase the batch size for the first.
    # Both scores are in (40,80), but only the first winner is old enough.
    monitor = PersistentStepUp(2, min_length=11)
    for t in range(1, 13):
        batch = monitor.update([t != 2, 1], [t == 1, t == 2])
    assert all(40 < r.score < 80 for r in batch.rows) and batch.cumulative_alerts == 0
    assert all(r.alert for r in monitor.update([1, 1], [1, 1]).rows)
    assert all(not r.flag_time for r in monitor.update([1, 1], [0, 0]).rows)
    control = PersistentStepUp(2)
    for bad in (([0.4, float("nan")], [0, 1]), ([0, 1], [0, 0.3]), ([1], [1, 1])):
        try:
            control.update(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid input accepted")
        assert control.time == 0
    assert control.update([0.3, 1], [1, 0]) == PersistentStepUp(2).update([0.3, 1], [1, 0])
    print("Three direct trajectories, boundaries, no fallback, packet and atomicity OK", flush=True)
