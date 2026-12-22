"""E238 technical pilot, before reading any field records."""

import math
from fractions import Fraction as F
from itertools import product
from time import perf_counter

import numpy as np
from field_monitor import DETECTORS, RULES, H, T, check, compact, evaluate
from losses import decomposition, direct, table
from river import drift

from tools.markov_charts import Chart
from tools.markov_terminal import terminal_rank


def direct_flags(control):
    rows = {n: [] for n in DETECTORS}
    det = (drift.ADWIN(), drift.binary.DDM(), drift.PageHinkley(mode="up", threshold=8, delta=0.01))
    for t, b in enumerate(control, 1):
        for name, obj in zip(DETECTORS[:3], det, strict=True):
            obj.update(int(b))
            if obj.drift_detected:
                rows[name].append(t)
    for n in DETECTORS[3:]:
        rows[n] = list(Chart(n, F(3, 20), F(5)).flags(tuple(map(int, control))))
    return rows


def tiny():
    checked = 0
    worst = 0.0
    for ref, h in ((1, 4), (2, 3), (3, 3), (3, 1)):
        for path in product((0, 1), repeat=ref + h):
            tab = table(np.array(path))
            for t in range(1, h + 1):
                expected = direct(path[:ref], path[ref : ref + t], h)
                logs, _ = decomposition(tab, ref, h, t)
                worst = max(worst, max(abs(math.log(v) - x) for v, x in zip(expected, logs, strict=True)))
                checked += 1
    check(worst < 1e-11, "small likelihood audit")
    return {"prefixes": checked, "max_error": worst}


def patterns():
    z = np.zeros(H, np.uint8)
    alt = np.tile(np.array([0, 1], np.uint8), 360)
    return ((z, z), (z, 1 - z), (alt, np.r_[alt[:144], np.ones(192, np.uint8), z[:384]]))


def pilot():
    proof = tiny()
    rows = []
    seconds = []
    for ref, query in patterns():
        begin = perf_counter()
        block = evaluate(ref, query, H)
        seconds.append(perf_counter() - begin)
        for planned, ctl in ((False, query), (True, query[:T])):
            r = evaluate(ref, ctl, H, planned=planned, audit_rules=RULES)
            if not planned:
                check(r == block, "pilot repeat")
            flags = direct_flags(ctl)
            for n in DETECTORS:
                check([t for t, _, names, _ in r["flags"] if n in names] == flags[n], "direct River or Chart")
            if planned:
                rank = terminal_rank(np.r_[ref, ctl].tolist(), 192, (F(3, 50), F(33, 50)), (F(9, 50), F(39, 50)))
                check(F(r["p_fixed"]) == rank.p, "step 07 rank")
            for t in (1, 144, 145, len(ctl)):
                mix = direct(ref, ctl[:t], len(ctl))[-1]
                check(compact(min(F(1), 1 / mix)) == r["p_now"][t - 1], "direct mixture p")
            rows.append(
                {
                    "mode": "planned" if planned else "continuous",
                    "flags": flags,
                    "exact_now_sha256": r["exact_now_sha256"],
                    "alerts": r["alerts"],
                    "p_fixed": r["p_fixed"],
                }
            )
    return {"tiny": proof, "rows": rows}, seconds
