"""Paired synthetic paths. Only causal bits and raw PH flags enter the three filters."""

import math
import sys
from pathlib import Path

import numba as nb
import numpy as np
from river import drift

from fleetcal.confirmation import FleetConfirmation, renewal_budget

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "E165-stream-pvalue"))
from stream import ph_flags

N = 5000
T = 3072
SEEDS = (169014, 169915)
CASES = ("flat", "modest", "strong", "common")
MODES = ("spending", "stepup", "renewal")
SIZES = (5, 100)
ALPHA = 0.05
G = renewal_budget(ALPHA)
START = 256
LENGTH = 640
CYCLE = 1024
BASE = -(0.25 - 0.15) / (0.15 * 0.85) * 0.30
LOG_Y = math.log(0.25 / 0.15)
LOG_N = math.log(0.75 / 0.85)
FIELDS = (
    "r",
    "v",
    "fdp",
    "peak",
    "outside",
    "unaffected",
    "duplicates",
    "max_batch",
    "bad_outside",
    "n_repeat_addresses",
    "target",
    "raw",
    "mean",
    "raw_inside",
    "mean_inside",
    "r1",
    "r2",
    "r3",
    "h24",
    "h192",
    "h576",
    "h640",
    "late192",
    "late576",
    "one576",
    "two576",
    "wait576",
    "wait192",
    "conditional_total",
    "from_old_flag",
    "raw576",
    "mean576",
)


@nb.njit
def draw(u, case):
    k = u.shape[1] - 2
    changed = 0 if case == 0 else k if case == 3 else k // 5
    bits = np.empty((T, k), np.uint8)
    mu = np.zeros((T + 1, k), np.int32)
    prob = np.zeros(k, np.int32)
    for i in range(T):
        active = START <= i % CYCLE < START + LENGTH
        shared = u[i, 0] < 0.5
        for a in range(k):
            if case == 0:
                p = 15
            elif a < changed and active:
                p = 45 if case == 2 else 25
            elif i % 2 == 0:
                p = 28 if i and bits[i - 1, a] else 2
            else:
                p = 30 - prob[a]
            prob[a] = p
            mu[i + 1, a] = mu[i, a] + p - 15
            bits[i, a] = (u[i, 1] if shared else u[i, a + 2]) < p * 0.01
    return bits, mu, changed


@nb.njit
def decisions(bits, k, flags, mode, keep):
    # Rows (one-based time, zero-based address, one-based flag time).
    # All m simultaneous rows are committed before any new flags open.
    records = np.empty((T * k if keep else 256 + k * 4, 3), np.int32)
    count = 0
    logs = np.full(k, -np.inf)
    when = np.zeros(k, np.int32)
    numbers = np.zeros(k, np.int32)
    epochs = np.ones(k, np.int32)
    scores = np.empty(k)
    loc = np.empty(k, np.int32)
    for i in range(T):
        eligible = 0
        for a in range(k):
            if when[a]:
                logs[a] += LOG_Y if bits[i, a] else LOG_N
                if logs[a] >= 2.99:
                    z = math.exp(min(logs[a], 230.0))
                    den = epochs[a] * (epochs[a] + 1.0)
                    if mode == 1:
                        if z * ALPHA >= 1:
                            m = eligible
                            while m > 0 and scores[m - 1] < z / den:
                                scores[m] = scores[m - 1]
                                loc[m] = loc[m - 1]
                                m -= 1
                            scores[m] = z / den
                            loc[m] = a
                            eligible += 1
                    elif (mode == 0 and z * ALPHA >= k * den) or (mode == 2 and z * G >= k):
                        loc[eligible] = a
                        eligible += 1
        if mode == 1:
            while eligible and scores[eligible - 1] * (count + eligible) * ALPHA < k:
                eligible -= 1
        if count + eligible > len(records):
            extended = np.empty((len(records) * 2, 3), np.int32)
            extended[:count] = records[:count]
            records = extended
        for j in range(eligible):
            a = loc[j]
            records[count, 0] = i + 1
            records[count, 1] = a
            records[count, 2] = when[a]
            count += 1
            epochs[a] += 1
            numbers[a] = -1
            logs[a] = -np.inf
            when[a] = 0
        for a in range(k):
            if numbers[a] < 0:
                numbers[a] = 0
            elif flags[i, a]:
                numbers[a] += 1
                branch = BASE - math.log(numbers[a] * (numbers[a] + 1))
                if branch > logs[a]:
                    logs[a] = branch
                    when[a] = i + 1
    return records[:count]


@nb.njit
def metrics(ev, mu, changed, k, baselines):
    stats = np.zeros(len(FIELDS))
    lag = np.zeros((3, k), np.int32)
    ncalls = np.zeros(k, np.int32)
    v = 0
    r = 0
    while r < len(ev):
        start = r
        while r < len(ev) and ev[r, 0] == ev[start, 0]:
            t, a, s = ev[r]
            assert 0 < s < t <= T
            ncalls[a] += 1
            episode = (t - 1) // CYCLE
            delay = t - episode * CYCLE - START
            inside = a < changed and 1 <= delay <= LENGTH
            false = mu[t, a] - mu[s, a] <= 30
            v += int(false)
            stats[4] += int(not inside)
            stats[5] += int(a >= changed)
            stats[8] += int(not inside and false)
            stats[15 + episode] += 1
            if inside and not false:
                if lag[episode, a] == 0:
                    lag[episode, a] = delay
                    stats[29] += int(s <= episode * CYCLE + START)
                else:
                    stats[6] += 1
            r += 1
        stats[7] = max(stats[7], r - start)
        stats[3] = max(stats[3], v / r)
    stats[0] = r
    stats[1] = v
    stats[2] = v / max(1, r)
    stats[9] = np.sum(ncalls > 1)
    stats[10] = 3 * changed
    stats[11:15] = baselines[:4]
    stats[30:32] = baselines[4:]
    for ep in range(3):
        for a in range(changed):
            d = lag[ep, a]
            stats[18] += int(0 < d <= 24)
            stats[19] += int(0 < d <= 192)
            stats[20] += int(0 < d <= 576)
            stats[21] += int(d > 0)
            if ep == 2:
                stats[22] += int(0 < d <= 192)
                stats[23] += int(0 < d <= 576)
            else:
                stats[24 + ep] += int(0 < d <= 576)
            stats[26] += min(d, 576) if d else 576
            stats[27] += min(d, 192) if d else 192
            stats[28] += d if 0 < d <= 576 else 0
    return stats


@nb.njit
def detect(bits, changed):
    k = bits.shape[1]
    flags = np.empty_like(bits)
    totals = np.zeros(6)
    for a in range(k):
        x = bits[:, a].copy()
        f = ph_flags(x)
        flags[:, a] = f
        recent = 0
        had_f = had_m = False
        for i in range(T):
            recent += int(x[i])
            if i >= 64:
                recent -= int(x[i - 64])
            mean = i >= 63 and recent >= 20
            totals[0] += f[i]
            totals[1] += int(mean)
            d = i % CYCLE - START
            if d == 0:
                had_f = had_m = False
            if a < changed and 0 <= d < LENGTH:
                totals[2] += f[i]
                totals[3] += int(mean)
                if d < 576:
                    if f[i] and not had_f:
                        had_f = True
                        totals[4] += 1
                    if mean and not had_m:
                        had_m = True
                        totals[5] += 1
    return flags, totals


@nb.njit(parallel=True)
def many(noise, case):
    k = noise.shape[2] - 2
    result = np.empty((len(noise), 3, len(FIELDS)))
    for i in nb.prange(len(noise)):
        y, mu, changed = draw(noise[i], case)
        flags, base = detect(y, changed)
        for j in range(3):
            ev = decisions(y, k, flags, j, False)
            result[i, j] = metrics(ev, mu, changed, k, base)
    return result


def noise(seed, k, case, block, n):
    return np.random.default_rng([seed, k, case, block]).random((n, T, k + 2))


def check(k, case, seed):
    # Use the first actual path of block 0 in each trial and cohort.
    u = noise(seed, k, case, 0, 1)
    y, mu, changed = draw(u[0], case)
    flags, base = detect(y, changed)
    direct = np.empty_like(y)
    for a in range(k):
        ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        for i in range(T):
            ph.update(int(y[i, a]))
            direct[i, a] = ph.drift_detected
    np.testing.assert_array_equal(flags, direct)
    stats = many(u, case)[0]
    matches = 0
    for j, mode in enumerate(MODES):
        monitor = FleetConfirmation(k, mode=mode, alternatives=(0.25,))
        slow = []
        for i in range(T):
            batch = monitor.update(y[i].tolist(), flags[i].tolist())
            slow.extend((i + 1, row.address, row.flag_time) for row in batch.rows if row.alert)
        fast = decisions(y, k, flags, j, True)
        assert sorted(fast.tolist()) == [list(x) for x in slow]
        np.testing.assert_array_equal(metrics(fast, mu, changed, k, base), stats[j])
        if case == 0:
            assert stats[j, 0] == stats[j, 1] and stats[j, 3] == int(stats[j, 0] > 0)
        matches += len(slow)
    return matches
