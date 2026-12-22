"""Independent tiny banks, full unfiltered decisions and streaming API."""

import itertools
import math

import numpy as np
from stress import IDS, TH, exclusions, full

from fleetcal.deadline import DeadlineMonitor  # isort: skip


def tiny():
    cases = []
    for n, length, m0, m1 in ((2, 3, 1, 1), (3, 3, 1, 2), (4, 2, 2, 1)):
        sizes = np.array([m0, m1])
        ids = np.arange(n)
        for word in itertools.product((0, 1), repeat=length * n):
            paths = np.array(word, np.uint8).reshape(n, length)
            actual = exclusions(paths, ids, sizes, length)
            for j in range(n):
                for bit, m in enumerate(sizes):
                    outcomes = [
                        y for k, seq in enumerate(paths) if k != j for x, y in itertools.pairwise(seq) if x == bit
                    ]
                    assert actual[j, bit] == (sum(outcomes[:m]) if len(outcomes) >= m else -1)
        cases.append(2 ** (length * n))
    return cases


def compare(draws, paths, date, bins, times):
    for j in range(len(paths)):
        a, b = 60, 660
        if 100 <= j < 200:
            a, b = (55, 638) if j % 2 else (65, 680)
        row = draws[j % 100]
        prev = int(row[0] < 150)
        assert prev == paths[j, 0]
        for pos in range(1, 1440):
            if j in (200, 201) or (j >= 202 and pos - 719 >= date):
                a, b = 180, 780
            prev = int(row[pos] < (a, b)[prev])
            assert prev == paths[j, pos]
    ticks, _ = full(paths, check=True)
    for mode in range(len(IDS)):
        rows = paths[IDS[mode]]
        histories = {f"x{i}": bytes(x[:720]) for i, x in enumerate(rows)}
        monitor = DeadlineMonitor(histories, design="shared")
        for i, (name, threshold) in enumerate(monitor.thresholds.items()):
            k = bins[mode, i]
            assert (k < 0) == (threshold is None)
            assert k < 0 or math.isclose(TH[k], threshold, rel_tol=1e-14)
            expected = 0 if k < 0 else ticks[k, IDS[mode, i]]
            assert expected == times[mode, i]
            if mode in (0, 1) or i in (0, 2, 20, 99):
                actual = [t for t, bit in enumerate(rows[i, 720:], 1) if monitor.update(name, t, int(bit)).alert]
                assert actual == ([expected] if expected else [])
