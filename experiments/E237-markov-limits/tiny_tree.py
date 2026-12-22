"""Independent finite-word and optimal-stopping audits for E237."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from math import prod

import numpy as np
from local_ceiling import CHANGE, COSTS, NULL, RATIOS, A, Q, maxima
from plan_level import check, enumerate_levels


def words(n):
    return product((0, 1), repeat=n)


def path_mass(x, matrix, den):
    return F((3 if x[0] else 17) * prod(matrix[2 * i + j] for i, j in pairwise(x)), 20 * den ** (len(x) - 1))


def rank_audit(max_n=7):
    cases = paths = classes = equalities = nontrivial_ties = 0
    for n in range(1, max_n + 1):
        for d in range(1, n + 1):
            groups = defaultdict(list)
            for x in words(n + 1):
                suffix = x[-1 - d :]
                ratio = path_mass(suffix, Q, 50) / path_mass(suffix, A, 50)
                groups[x[0], tuple(sorted(Counter(pairwise(x)).items()))].append((ratio, x))
            for inverse in (2, 3, 2000):
                result, info = enumerate_levels(n - d, d, inverse, n, n, full_check=True)
                check(info["classes"] == len(groups), "class inventory")
                cases += 1
                paths += 2 ** (n + 1)
                classes += len(groups)
                total = [F(0), F(0)]
                for items in groups.values():
                    scores = Counter(r for r, x in items)
                    for r, x in items:
                        count = sum(k for key, k in scores.items() if key >= r)
                        if count * inverse == len(items):
                            equalities += 1
                        if scores[r] > 1 and len(scores) > 1:
                            nontrivial_ties += 1
                        if count * inverse <= len(items):
                            for j, (den, row) in enumerate(NULL[:2]):
                                total[j] += path_mass(x, row, den)
                for j, name in enumerate(("A", "B")):
                    lo, hi, omit = result[name]
                    check(omit == 0 and lo <= total[j] <= hi, "direct inclusive count")
    return {
        "cases": cases,
        "word_evaluations": paths,
        "classes": classes,
        "equality_words": equalities,
        "nonconstant_tied_words": nontrivial_ties,
    }


def prefix_values(prefix, m, choices, w, change):
    """No prefix/suffix-sum algorithm: directly multiply each law's path probability."""
    t = len(prefix) - m
    null = [path_mass(prefix, row, den) for den, row in NULL]
    dated = []
    for s in range(1, choices + 1):
        values = [(change if j >= m + s - 1 else A)[2 * a + b] for j, (a, b) in enumerate(pairwise(prefix), 1)]
        dated.append(F((3 if prefix[0] else 17) * prod(values), 20 * 50 ** (len(prefix) - 1)))
    a = sum(dated) / choices
    b = sum(v for s, v in enumerate(dated, 1) if s <= t < s + w) / choices
    return a, b, null, dated


def best_value(nodes, m, h, r, c):
    """Max over all deterministic first actions. At H, continuation means no action."""
    future = {}
    for t in range(h, 0, -1):
        current = {}
        for prefix, (a, b, null, _) in nodes[t].items():
            wait = sum(future.get(prefix + (bit,), 0) for bit in (0, 1))
            current[prefix] = max(b - c * null[r], wait)
        future = current
    return sum(future.values())


def stopping_audit(m=2, h=4, w=2, unchanged=False):
    choices = h - w + 1
    change = A if unchanged else Q
    nodes = {t: {x: prefix_values(x, m, choices, w, change) for x in words(m + t)} for t in range(1, h + 1)}
    for t, values in nodes.items():
        total = sum(v[0] for v in values.values())
        expectation = sum(v[0] * (v[1] / v[0]) for v in values.values())
        active = sum(s <= t < s + w for s in range(1, choices + 1))
        check(total == 1 and expectation == F(active, choices), "posterior identity")
    costs = (F(0), F(1, 4), F(1, 2), F(1), *map(F, COSTS[1:]))
    probs = [[[F(0), F(0)] for _ in costs] for _ in NULL]
    pairs = list(product(nodes[h], range(1, choices + 1)))
    x = np.array([p for p, s in pairs], np.uint8)
    dates = np.array([s for p, s in pairs], np.int64)
    values, detail = maxima(x, dates, m, w, np.ones(4) if unchanged else CHANGE, RATIOS, np.array(costs, float), len(x))
    max_error = 0.0
    for i, (path, s) in enumerate(pairs):
        mass = nodes[h][path][3][s - 1] / choices
        if not mass:
            continue
        direct = [nodes[t][path[: m + t]] for t in range(1, h + 1)]
        for t, (a, b, null, _) in enumerate(direct):
            ratios = [float(k / null[0]) for k in (a, b, *null)]
            max_error = max(max_error, float(np.max(abs(detail[i, t] - ratios))))
        for j in range(len(NULL)):
            for k, c in enumerate(costs):
                one = max(max(0, (b - c * r[j]) / a) for a, b, r, _ in direct)
                two = max(max(0, 1 - c * r[j] / b) for a, b, r, _ in direct[s - 1 : s + w - 1])
                check(0 <= one <= 1 and 0 <= two <= 1 and (c or two == 1), "reward bounds")
                for col, reward in enumerate((one, two)):
                    probs[j][k][col] += mass * reward
                    max_error = max(max_error, abs(float(reward) - values[i, j, k, col]))
    check(max_error < 1e-11, "small kernel")
    for j in range(len(NULL)):
        for k, c in enumerate(costs):
            best = best_value(nodes, m, h, j, c)
            check(0 <= best <= min(probs[j][k]), "stopping envelope")
    policies = 2
    for _ in range(h - 1):
        policies = 1 + policies**2
    return {
        "reference": m,
        "H": h,
        "window": w,
        "unchanged": unchanged,
        "path_dates": len(pairs),
        "deterministic_rules": str(policies ** (2 ** (m + 1))),
        "max_error": float(max_error),
        "null_cost_pairs": len(NULL) * len(costs),
    }


def audit():
    return {
        "plan": rank_audit(),
        "local": [stopping_audit(), stopping_audit(1, 3, 1), stopping_audit(1, 3, 3), stopping_audit(1, 3, 2, True)],
    }
