"""E239. Preregistered technical checks on synthetic paths only."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from math import comb, isqrt
from time import perf_counter

import numpy as np
from adaptive_replay import RULES, H, T, check, cli_check, continuous, cut_result, mask, retrospective
from field_checks import direct_flags, patterns


def mass(x):
    p = F(1)
    n = Counter()
    for i, j in pairwise(x):
        p *= F(2 * n[i, j] + 1, 2 * (n[i, 0] + n[i, 1] + 1))
        n[i, j] += 1
    return p


def small():
    checked = ties = fee = 0
    for m, h, center in ((1, 4, 2), (2, 5, 3), (3, 5, 3)):
        for c in (center - 1, center, center + 1):
            n = m + c - 2
            classes = defaultdict(list)
            for x in product((0, 1), repeat=m + h):
                classes[x[0], tuple(sorted(Counter(pairwise(x)).items()))].append((x, mass(x[: n + 1]) * mass(x[n:])))
            for group in classes.values():
                for x, value in group:
                    direct = F(sum(p >= value for _, p in group), len(group))
                    ties += sum(p == value for _, p in group) > 1 and direct < 1
                    result = cut_result(x, m, c, [[] for _ in range(h)])
                    inside = sum(i == x[0] and j != i for i, j in pairwise(x)) <= 3
                    pure = x == (x[0],) * (n + 1) + (1 - x[0],) * (h - c + 1)
                    fixed = direct
                    if inside and n >= 2:
                        g = F(1, n + 2 * isqrt(comb(n, 2)))
                        fixed = g if pure else g + (1 - g) * direct
                    fee += fixed > direct
                    check(
                        (F(result["r"]), F(result["p_fixed"]), result["B"], result["D_star"])
                        == (direct, fixed, inside, pure),
                        "independent small shifts",
                    )
                    checked += 1
    check(ties and fee, "missing ties or corrections")
    return {"ranks": checked, "ties": ties, "positive_fee": fee}


def pilot():
    proof = small()
    tests = []
    costs = []
    paths = [
        *patterns(),
        *((np.full(H, x, np.uint8), np.r_[np.full(144, x, np.uint8), np.full(576, 1 - x, np.uint8)]) for x in (0, 1)),
    ]
    for j, (ref, ctl) in enumerate(paths):
        begin = perf_counter()
        block = continuous(ref, ctl, H)
        middle = perf_counter()
        planned = retrospective(ref, ctl[:T], H)
        costs.append([middle - begin, perf_counter() - middle])
        check(block == continuous(ref, ctl, H, audit=RULES), "continuous pilot")
        check(planned == retrospective(ref, ctl[:T], H, audit=RULES), "planned pilot")
        for arm, bits in ((block, ctl), (planned, ctl[:T])):
            for detector, ticks in direct_flags(bits).items():
                check([t for t, _, names, _ in arm["flags"] if detector in names] == ticks, "pilot flags")
        if j == 0:
            check(not block["flags"] and block["alerts"]["or"] is None, "empty flags")
        if j >= 3:
            check([p["p_fixed"] for p in planned["cuts"].values()] == ["1", "1/2081", "1"], "direction or date")
            check([p["D_star"] for p in planned["cuts"].values()] == [False, True, False], "pure step")
        tests.append(
            {
                "case": j,
                "exact_now_sha256": block["exact_now_sha256"],
                "alerts": block["alerts"],
                "crossings": len(block["crossings"]),
                "flag_ticks": len(block["flags"]),
                "cuts": planned["cuts"],
                "cli": cli_check(ref, ctl, block, stdin=True) if j == 2 else [],
            }
        )
    check(mask([1, 2, 3], [["ph"], ["ph", "zmax"], ["zmax"]])["or"] == 1, "first slot spent")
    return {"small": proof, "paths": tests}, costs
