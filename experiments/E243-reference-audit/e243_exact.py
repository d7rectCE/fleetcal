"""Exact finite likelihoods and retrospective diagnostics for E243."""

import hashlib
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import groupby, pairwise, product
from math import comb, prod

from fleetcal.annotate_markov import _decimal_text
from tools.markov_robust_map import BinomialTransfer

H = F(1, 500)
FAMILY = 1465
LEVEL = F(1, 20 * FAMILY)
P = (F(3, 50), F(33, 50))
Q = (F(9, 50), F(39, 50))
BEFORE, AFTER = (47, 3, 17, 33), (41, 9, 11, 39)
NAMES = ("last2", "last3", "last5", "run8", "after360", "lag48")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def number(f):
    """Portable fingerprint of a reduced fraction, including the /1 for integers."""
    return {"upper": _decimal_text(f), "sha256": sha(f"{Decimal(f.numerator):f}/{Decimal(f.denominator):f}".encode())}


@lru_cache(maxsize=16384)
def kt(a, b):
    return F(comb(2 * a, a) * comb(2 * b, b), 4 ** (a + b) * comb(a + b, a))


def mle(a, b):
    return F(a**a * b**b, (a + b) ** (a + b))


@cache
def transfer(m):
    return BinomialTransfer(m, H)


@cache
def _lower_masses(m):
    # Direct formula for both laws, accumulating from k=0, opposite to the package.
    fair, weighted, multiplier = [0], [0], []
    for k in range(m + 1):
        share = comb(m, k)
        ratio = 501**k * 499 ** (m - k)
        fair.append(fair[-1] + share)
        weighted.append(weighted[-1] + share * ratio)
        multiplier.append(ratio)
    check(fair[-1] == 2**m and weighted[-1] == 1000**m, "binomial mass")
    return fair, weighted, multiplier


def direct_g(x, m):
    """1 minus the tilted mass of the lower 1-x fraction of the fair law."""
    fair, weighted, ratio = _lower_masses(m)
    d = x.denominator
    target = (d - x.numerator) * fair[-1]
    k = max(0, bisect_left(fair, (target + d - 1) // d) - 1)
    take = target - fair[k] * d
    return 1 - F(weighted[k] * d + take * ratio[k], weighted[-1] * d)


def likelihoods(bits, alternative=False, split=864):
    """All indices in the context labels are one based. The first bit is given."""
    n = len(bits)
    check(n >= 2 and all(b in (0, 1) for b in bits), "invalid binary path")
    counts = [0] * 4
    tables = [defaultdict(lambda: [0, 0]) for _ in range(1 if alternative else 6)]
    history = "????" + str(bits[0])
    run = 1
    for j in range(1, n):
        prev, bit = bits[j - 1], bits[j]
        counts[2 * prev + bit] += 1
        if alternative:
            tables[0][f"{prev}:{int(j >= split)}"][bit] += 1
        else:
            lag = bits[j - 48] if j >= 48 else "?"
            keys = (history[-2:], history[-3:], history, f"{prev}:{run}", f"{prev}:{int(j >= 360)}", f"{prev}:{lag}")
            for table, key in zip(tables, keys, strict=True):
                table[key][bit] += 1
            run = min(8, run + 1) if bit == prev else 1
            history = history[1:] + str(bit)
    if alternative:
        value = 1
        for key, (a, b) in tables[0].items():
            prev, regime = map(int, key.split(":"))
            q = (BEFORE, AFTER)[regime][2 * prev + 1]
            value *= (50 - q) ** a * q**b
        denom = F(value, 50 ** (n - 1))
    else:
        denom = mle(*counts[:2]) * mle(*counts[2:])
    weights = [prod(kt(*ab) for ab in tab.values()) for tab in tables]
    check(all(sum(sum(ab) for ab in tab.values()) == n - 1 for tab in tables), "lost transition")
    return counts, tables, weights, denom


def evaluate(bits, alternative=False, split=864):
    counts, tables, weights, denom = likelihoods(bits, alternative, split)
    mixture = sum(weights, F()) / len(weights)
    raw = min(F(1), denom / mixture)
    m = len(bits) - 1
    corrected = transfer(m).forward(raw)
    check(corrected == direct_g(raw, m), "transfer arithmetic")
    check((raw <= raw_cut(m)) == (corrected <= LEVEL), "inverse cutoff")
    return counts, tables, weights, denom, mixture, raw, corrected


@cache
def raw_cut(m):
    return transfer(m).inverse(LEVEL)


def diagnostic(bits, alternative=False):
    check(len(bits) == (1056 if alternative else 720), "wrong geometry")
    counts, tables, _, denom, mixture, raw, corrected = evaluate(bits, alternative)
    names = ("after864",) if alternative else NAMES
    summary = {
        "n": len(bits),
        "first": bits[0],
        "last": bits[-1],
        "ones": sum(bits),
        "bits_sha256": sha(bytes(bits)),
        "transitions_00_01_10_11": counts,
        "contexts": dict(zip(names, tables, strict=True)),
        "D": number(denom),
        "W": number(mixture),
        "p0": number(raw),
        "p": number(corrected),
        "reject": corrected <= LEVEL,
    }
    return summary, corrected


def sequential(bits, alternative=False, split=864):
    """Independent step-by-step predictive products. Each context gets its own fresh counts."""
    tables = [defaultdict(lambda: [0, 0]) for _ in range(1 if alternative else 6)]
    weights = [F(1)] * len(tables)
    for i in range(2, len(bits) + 1):
        past = bits[: i - 1]
        x = bits[i - 1]
        if alternative:
            keys = [(past[-1], i > split)]
        else:
            keys = [tuple(past[-k:]) for k in (2, 3, 5)]
            run = next((k for k, y in enumerate(reversed(past)) if y != past[-1]), len(past))
            keys.extend(((past[-1], min(8, run)), (past[-1], i > 360), (past[-1], bits[i - 49] if i > 48 else None)))
        for k, key in enumerate(keys):
            row = tables[k][key]
            weights[k] *= F(2 * row[x] + 1, 2 * (sum(row) + 1))
            row[x] += 1
    return weights


def central(bits, rows, other=None, split=864, perturb=False):
    mass = F(1)
    parity = 0
    for index, (prev, b) in enumerate(pairwise(bits), 1):
        q = (other if other and index >= split else rows)[prev]
        parity ^= prev
        if perturb:
            q += (-1 if parity else 1) * H * min(q, 1 - q)
        mass *= q if b else 1 - q
    return mass


def _level(pairs):
    running = F()
    for p, items in groupby(sorted(pairs), key=lambda x: x[0]):
        running += sum(x[1] for x in items)
        check(running <= p, "anti-conservative rank")
    check(running == 1, "conditional mass")


def exhaustive():
    """Normalization and every attainable level, conditional on each starting bit."""
    laws = [P, (F(1, 2), F(1, 2)), (F(0), F(1)), (F(3, 4), F(1, 8))]
    words = checks = components = 0
    for n in range(2, 9):
        split = n // 2
        for initial in (0, 1):
            paths = [(initial, *tail) for tail in product((0, 1), repeat=n - 1)]
            words += len(paths)
            for alt in (False, True):
                results = [evaluate(x, alt, split) for x in paths]
                for x, r in zip(paths, results, strict=True):
                    check(r[2] == sequential(x, alt, split), "sequential predictor")
                for weights in zip(*(r[2] for r in results), strict=True):
                    check(sum(weights) == 1, "predictive normalization")
                    components += 1
                for rows in [P] if alt else laws:
                    raw, corrected = [], []
                    for x, r in zip(paths, results, strict=True):
                        args = x, rows, Q if alt else None, split
                        nominal = central(*args)
                        check(nominal <= r[3] and (not alt or nominal == r[3]), "likelihood envelope")
                        raw.append((r[-2], nominal))
                        corrected.append((r[-1], central(*args, perturb=True)))
                    _level(raw)
                    _level(corrected)
                    checks += 2
    return {
        "lengths": [2, 8],
        "starting_bits": [0, 1],
        "words": words,
        "component_normalizations": components,
        "all_ranks_cdf_checks": checks,
        "null_centers": len(laws),
        "alternative_split": "floor(n/2)",
    }
