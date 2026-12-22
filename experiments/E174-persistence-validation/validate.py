"""Paired E169 histories and the winner-age condition of E173."""

import math
import sys
from pathlib import Path

import numba as nb
import numpy as np
from river import drift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE.parent / "E169-repeat-supfdr"), str(HERE.parent / "E173-persistent-interval")]

import checks
import engine as e
from persistent import PersistentStepUp

SEEDS = (174014, 174915)
LENGTHS = (1, 128)
BLOCK = 50
FIELDS = (
    *e.FIELDS,
    "old192",
    "old576",
    "fresh192",
    "fresh576",
    "third_old192",
    "third_old576",
    "third_fresh192",
    "third_fresh576",
    "third_raw64",
    "third_wait192",
    "third_wait576",
)


@nb.njit
def persistent(bits, flags):
    """Keep the original address winner irrespective of its eligibility to join the batch."""
    n, k = bits.shape
    log_value = np.full(k, -np.inf)
    starts = np.zeros(k, np.int32)
    epochs = np.ones(k, np.int32)
    numbers = np.zeros(k, np.int32)
    ranked = np.empty(k)
    addresses = np.empty(k, np.int32)
    # First admission requires one flag followed by 128 new observations.
    records = np.empty((k * (1 + n // 129), 3), np.int32)
    issued = 0
    for i in range(n):
        t = i + 1
        m = 0
        for a in range(k):
            if not starts[a]:
                continue
            log_value[a] += e.LOG_Y if bits[i, a] else e.LOG_N
            if t - starts[a] < 128 or log_value[a] < 2.99:
                continue
            z = math.exp(min(log_value[a], math.log(1e100)))
            if z * e.ALPHA < 1:
                continue
            value = z / (epochs[a] * (epochs[a] + 1.0))
            j = m
            while j and ranked[j - 1] < value:
                ranked[j] = ranked[j - 1]
                addresses[j] = addresses[j - 1]
                j -= 1
            ranked[j], addresses[j] = value, a
            m += 1
        while m and ranked[m - 1] * (issued + m) * e.ALPHA < k:
            m -= 1
        for j in range(m):
            a = addresses[j]
            records[issued, 0], records[issued, 1], records[issued, 2] = t, a, starts[a]
            issued += 1
            numbers[a] = -1
            starts[a] = 0
            log_value[a] = -np.inf
            epochs[a] += 1
        for a in range(k):
            if numbers[a] < 0:
                numbers[a] = 0
            elif flags[i, a]:
                numbers[a] += 1
                new = e.BASE - math.log(numbers[a] * (numbers[a] + 1.0))
                if new > log_value[a]:
                    log_value[a], starts[a] = new, t
    return records[:issued]


@nb.njit
def summarize_path(events, mu, flags, changed, baseline):
    k = flags.shape[1]
    stats = np.zeros(len(FIELDS))
    stats[: len(e.FIELDS)] = e.metrics(events, mu, changed, k, baseline)
    lag = np.zeros((3, changed), np.int32)
    fresh = np.zeros_like(lag)
    for t, a, s in events:
        ep = (t - 1) // e.CYCLE
        before = ep * e.CYCLE + e.START
        d = t - before
        if a >= changed or not 1 <= d <= e.LENGTH or mu[t, a] - mu[s, a] <= 30:
            continue
        if not lag[ep, a]:
            lag[ep, a] = d
            if s <= before:
                stats[32] += d <= 192
                stats[33] += d <= 576
                stats[36] += ep == 2 and d <= 192
                stats[37] += ep == 2 and d <= 576
        if not fresh[ep, a] and s > before:
            fresh[ep, a] = d
            stats[34] += d <= 192
            stats[35] += d <= 576
            stats[38] += ep == 2 and d <= 192
            stats[39] += ep == 2 and d <= 576
    begin = 2 * e.CYCLE + e.START
    for a in range(changed):
        stats[40] += flags[begin : begin + 64, a].any()
        d = lag[2, a] or e.LENGTH
        stats[41] += min(d, 192)
        stats[42] += min(d, 576)
    return stats


@nb.njit(parallel=True)
def many(noise, case):
    out = np.empty((len(noise), 2, len(FIELDS)))
    k = noise.shape[2] - 2
    for i in nb.prange(len(noise)):
        bits, mu, changed = e.draw(noise[i], case)
        flags, baseline = e.detect(bits, changed)
        normal = e.decisions(bits, k, flags, 1, False)
        mature = persistent(bits, flags)
        out[i, 0] = summarize_path(normal, mu, flags, changed, baseline)
        out[i, 1] = summarize_path(mature, mu, flags, changed, baseline)
    return out


def direct(bits, flags, length):
    monitor = PersistentStepUp(bits.shape[1], min_length=length)
    events = []
    for y, f in zip(bits.tolist(), flags.tolist(), strict=True):
        batch = monitor.update(y, f)
        events.extend((batch.time, r.address, r.flag_time) for r in batch.rows if r.alert)
    assert monitor.time == len(bits) and monitor.cumulative_alerts == len(events)
    return np.asarray(events, dtype=np.int32).reshape(-1, 3)


def check(seed, k, case):
    u = e.noise(seed, k, case, 0, 1)
    bits, mu, changed = e.draw(u[0], case)
    flags, baseline = e.detect(bits, changed)
    for a in range(k):
        ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        native = np.empty(e.T, np.uint8)
        for i, bit in enumerate(bits[:, a]):
            ph.update(int(bit))
            native[i] = ph.drift_detected
        np.testing.assert_array_equal(native, flags[:, a])
    ref = many(u, case)[0]
    for j, length in enumerate(LENGTHS):
        control = direct(bits, flags, length)
        fast = persistent(bits, flags) if j else e.decisions(bits, k, flags, 1, False)
        np.testing.assert_array_equal(control, fast[np.lexsort((fast[:, 1], fast[:, 0]))])
        assert np.all(control[:, 0] - control[:, 2] >= length)
        np.testing.assert_array_equal(ref[j], summarize_path(control, mu, flags, changed, baseline))
    return ref


def smoke():
    checks.smoke()
    for count in (0, 1, 2):
        bits = np.zeros((384, 2), np.uint8)
        bits[:, :count] = 1
        flags = np.zeros_like(bits)
        flags[::32, :] = 1
        expected = direct(bits, flags, 128)
        np.testing.assert_array_equal(persistent(bits, flags), expected)
        assert len(expected) == 2 * count and (not count or expected[0, 0] == 129)
    for i in range(4):
        check(SEEDS[0], 5, i)
    print("Three accelerated boundary cases, River and four paired panels passed.", flush=True)
