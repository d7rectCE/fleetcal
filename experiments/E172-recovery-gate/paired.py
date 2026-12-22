"""Paired stepup experiments reusing the frozen E169 generator and scoring functions."""

import math
import sys
from pathlib import Path

import numba as nb
import numpy as np
from river import drift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE.parent / "E169-repeat-supfdr")]

import engine as e
from gate import MAX_ONES, WINDOW, RecoveryGate

from fleetcal.confirmation import FleetConfirmation

SEEDS = (172014, 172915)
BLOCK = 50
FIELDS = (
    *e.FIELDS,
    "fresh_first",
    "fresh_any",
    "fresh_first_native",
    "late_fresh_first",
    "late_fresh_any",
    "suppressed",
)
MODES = ("stepup", "gated")


@nb.njit
def gated(bits, flags):
    """Same stepup as E169. No event labels or true probabilities enter this function."""
    n, k = bits.shape
    log_scores = np.full(k, -np.inf)
    starts = np.zeros(k, np.int32)
    epoch = np.ones(k, np.int32)
    number = np.zeros(k, np.int32)
    closed_at = np.zeros(k, np.int32)
    recent = np.zeros(k, np.int32)
    scores = np.empty(k)
    order = np.empty(k, np.int32)
    # Between two issued claims there must be at least WINDOW+1 new observations.
    events = np.empty((k * (1 + n // (WINDOW + 1)), 3), np.int32)
    issued = suppressed = 0
    for i in range(n):
        size = 0
        t = i + 1
        for a in range(k):
            if not starts[a]:
                continue
            log_scores[a] += e.LOG_Y if bits[i, a] else e.LOG_N
            if log_scores[a] < 2.99:
                continue
            z = math.exp(min(log_scores[a], math.log(1e100)))
            if z * e.ALPHA < 1:
                continue
            scaled = z / (epoch[a] * (epoch[a] + 1.0))
            j = size
            while j and scores[j - 1] < scaled:
                scores[j] = scores[j - 1]
                order[j] = order[j - 1]
                j -= 1
            scores[j], order[j] = scaled, a
            size += 1
        while size and scores[size - 1] * (issued + size) * e.ALPHA < k:
            size -= 1
        for j in range(size):
            a = order[j]
            events[issued, 0], events[issued, 1], events[issued, 2] = t, a, starts[a]
            issued += 1
            epoch[a] += 1
            number[a] = starts[a] = recent[a] = 0
            log_scores[a] = -np.inf
            closed_at[a] = t
        for a in range(k):
            if closed_at[a] == t:
                # The current flag is already discarded by the monitor's acceptance rule.
                continue
            if closed_at[a]:
                age = t - closed_at[a]
                recent[a] += int(bits[i, a])
                if age > WINDOW:
                    recent[a] -= int(bits[i - WINDOW, a])
                if age < WINDOW or recent[a] > MAX_ONES:
                    suppressed += int(flags[i, a])
                    continue
                closed_at[a] = 0
            if flags[i, a]:
                number[a] += 1
                initial = e.BASE - math.log(number[a] * (number[a] + 1.0))
                if initial > log_scores[a]:
                    log_scores[a] = initial
                    starts[a] = t
    return events[:issued], suppressed


@nb.njit
def score(events, mu, changed, flags, baseline, deadline, suppressed):
    k = flags.shape[1]
    stats = np.zeros(len(FIELDS))
    stats[: len(e.FIELDS)] = e.metrics(events, mu, changed, k, baseline)
    first = np.zeros((3, k), np.uint8)
    fresh = np.zeros((3, k), np.uint8)
    for t, a, s in events:
        ep = (t - 1) // e.CYCLE
        before = ep * e.CYCLE + e.START
        if a >= changed or not 1 <= t - before <= deadline or mu[t, a] - mu[s, a] <= 30:
            continue
        if s > before:
            if not first[ep, a]:
                stats[32] += 1
                stats[35] += ep == 2
                if not flags[before : s - 1, a].any():
                    stats[34] += 1
            if not fresh[ep, a]:
                fresh[ep, a] = 1
                stats[33] += 1
                stats[36] += ep == 2
        first[ep, a] = 1
    stats[37] = suppressed
    return stats


@nb.njit(parallel=True)
def many(noise, case):
    k = noise.shape[2] - 2
    result = np.empty((len(noise), 2, len(FIELDS)))
    deadline = 192 if case == 2 else 576
    for i in nb.prange(len(noise)):
        bits, mu, changed = e.draw(noise[i], case)
        flags, baseline = e.detect(bits, changed)
        ordinary = e.decisions(bits, k, flags, 1, False)
        filtered, suppressed = gated(bits, flags)
        result[i, 0] = score(ordinary, mu, changed, flags, baseline, deadline, 0)
        result[i, 1] = score(filtered, mu, changed, flags, baseline, deadline, suppressed)
    return result


def direct(bits, flags, filtered):
    k = bits.shape[1]
    monitor = RecoveryGate(k) if filtered else FleetConfirmation(k, mode="stepup", alternatives=(0.25,))
    events = []
    for y, f in zip(bits.tolist(), flags.tolist(), strict=True):
        batch = monitor.update(y, f)
        events.extend((batch.time, row.address, row.flag_time) for row in batch.rows if row.alert)
    return np.asarray(events, dtype=np.int32).reshape(-1, 3), getattr(monitor, "suppressed", 0)


def canonical(events):
    return events[np.lexsort((events[:, 1], events[:, 0]))]


def check(seed, k, case):
    noise = e.noise(seed, k, case, 0, 1)
    bits, mu, changed = e.draw(noise[0], case)
    flags, baseline = e.detect(bits, changed)
    for a in range(k):
        ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        native = np.empty(len(bits), np.uint8)
        for t, y in enumerate(bits[:, a]):
            ph.update(int(y))
            native[t] = ph.drift_detected
        np.testing.assert_array_equal(native, flags[:, a])
    ref = many(noise, case)[0]
    for idx in (0, 1):
        events, suppressed = direct(bits, flags, idx)
        fast, count = gated(bits, flags) if idx else (e.decisions(bits, k, flags, 1, False), 0)
        np.testing.assert_array_equal(canonical(fast), events)
        assert count == suppressed
        measure = score(events, mu, changed, flags, baseline, 192 if case == 2 else 576, count)
        np.testing.assert_array_equal(ref[idx], measure)
    return ref


def smoke():
    # Force one accepted claim, then check exact admission boundaries without peeking at future losses.
    for loss_count in (0, 19, 20, 128):
        monitor = RecoveryGate(1)
        bits, flags = [], []

        def push(y, f, bits=bits, flags=flags, monitor=monitor):
            bits.append([y])
            flags.append([f])
            return monitor.update([y], [f]).rows[0]

        push(1, 1)
        for _ in range(64):
            if push(1, 0).alert:
                break
        assert monitor.closed == (True,)
        for j in range(128):
            push(int(j < loss_count), 1)
            assert monitor.closed[0] == (j < 127 or loss_count > 19)
        if loss_count == 20:
            push(0, 1)
            assert not monitor.closed[0]
        if loss_count <= 20:
            assert push(1, 0).flag_number == 1
        yy, ff = np.array(bits, np.uint8), np.array(flags, np.uint8)
        online, suppressed = direct(yy, ff, True)
        fast, count = gated(yy, ff)
        assert count == suppressed
        np.testing.assert_array_equal(online, fast)
    for case in range(4):
        check(SEEDS[0], 5, case)
    print("Boundary tests, River and four paired panels passed.", flush=True)
