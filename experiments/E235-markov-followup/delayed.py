"""E235. Grouped, positively summed tails with a rational boundary fallback."""

import sys
from fractions import Fraction
from functools import cache
from math import comb
from pathlib import Path
from time import perf_counter

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "E234-flag-ceiling"))
import engine as e

from tools.markov_followup import followup_rank

NIGHT = CODE / "docs/research/markov-selective/night"
H = (96, 192, 384)
INVERSE = (8000, 8000, 4000)  # multiply by k(k+1)
BAND = 1e-8
UNIT = 2.0**-64
RECORD = np.dtype([("row", "<u2"), ("source", "u1"), ("k", "<u2"), ("t", "<u2"), ("h", "<u2")])


def stop_check():
    e.check(not (NIGHT / "STOP").exists() and not (HERE / "STOP").exists(), "STOP requested")


@cache
def table():
    values = np.zeros((721, 721))
    for n in range(721):
        for k in range(n + 1):
            values[n, k] = float(comb(n, k)) * UNIT
    return values


@njit(inline="always")
def _ways(a, loops, runs):
    if runs == 0:
        return UNIT if loops == 0 else 0.0
    return a[loops + runs - 1, runs - 1]


@njit
def _tail(a, out, h, first, last, flag, end, n01, n11):
    """Reuse out. For these lengths every nonzero partial sum remains normal."""
    diff = flag - end
    n10 = n01 + first - last + diff
    n00 = 719 + h - n01 - n11 - n10
    out[:] = 0.0
    for up in range(max(0, -diff), min(n01, n10 - diff, (h - diff) // 2) + 1):
        down = up + diff
        loops = h - up - down
        r0, r1 = n10 - down + 1 - first, n01 - up + first
        f0, f1 = down + 1 - flag, up + flag
        for ones in range(max(0, loops - n00), min(loops, n11) + 1):
            zeros = loops - ones
            mass = _ways(a, zeros, f0) * _ways(a, ones, f1)
            mass *= _ways(a, n00 - zeros, r0) * _ways(a, n11 - ones, r1)
            out[up + ones] += mass
    for s in range(h - 1, -1, -1):
        out[s] += out[s + 1]


@njit
def _queries(paths, offsets, ticks, h):
    # All rows for one h. 11 bits per transition count and four endpoint bits.
    keys = np.empty(len(ticks), np.uint32)
    pos = np.empty(len(ticks), np.int32)
    scores = np.empty(len(ticks), np.uint16)
    ordinal = np.empty(len(ticks), np.uint16)
    prefix = np.zeros((721, 2), np.int32)
    count = 0
    for i in range(len(paths)):
        x = paths[i]
        u, v = 0, 0
        for j in range(1, 720):
            if x[j]:
                if x[j - 1]:
                    v += 1
                else:
                    u += 1
        for j in range(1, 721):
            prefix[j, 0] = prefix[j - 1, 0]
            prefix[j, 1] = prefix[j - 1, 1]
            if x[719 + j]:
                prefix[j, x[718 + j]] += 1
        for z in range(i * 5, i * 5 + 5):
            lo = int(offsets[z])
            for p in range(lo, int(offsets[z + 1])):
                t = int(ticks[p])
                if t + h > 720:
                    break
                up = prefix[t + h, 0] - prefix[t, 0]
                ones = prefix[t + h, 1] - prefix[t, 1]
                endpoints = 8 * x[0] + 4 * x[719] + 2 * x[719 + t] + x[719 + t + h]
                keys[count] = (endpoints << 22) | ((u + up) << 11) | (v + ones)
                scores[count] = up + ones
                ordinal[count] = p - lo + 1
                pos[count] = p
                count += 1
    return keys[:count], pos[:count], scores[:count], ordinal[:count]


@njit
def _evaluate(keys, pos, scores, ordinal, order, a, h, inverse, bit, passed, probes, near):
    out = np.empty(h + 1)
    groups = 0
    last_key = -1
    for idx in order:
        key = np.int64(keys[idx])
        if key != last_key:
            first, last = key >> 25, (key >> 24) & 1
            flag, end = (key >> 23) & 1, (key >> 22) & 1
            _tail(a, out, h, first, last, flag, end, (key >> 11) & 2047, key & 2047)
            last_key = key
            groups += 1
        total, upper = out[0], out[scores[idx]]
        if not (0 < upper <= total < np.inf):
            raise ValueError("invalid conditional mass")
        p, k = pos[idx], np.int64(ordinal[idx])
        if p < len(probes):
            probes[p] = upper / total
        test = upper * (inverse * k * (k + 1))
        if abs(test - total) <= BAND * total:
            near[p] = True
        elif test < total:
            passed[p] |= bit
    return groups


def exact_one(x, t, h):
    return followup_rank(x[:720], x[719 + t], x[720 + t : 720 + t + h]).p


def fallback(paths, offsets, ticks, h, inverse, bit, passed, near):
    for p in np.flatnonzero(near):
        z = int(np.searchsorted(offsets, p, side="right")) - 1
        k = int(p) - int(offsets[z]) + 1
        if exact_one(paths[z // 5], int(ticks[p]), h) <= Fraction(1, inverse * k * (k + 1)):
            passed[p] |= bit


def decisions(paths, offsets, ticks, audit_rows):
    """One bit per successful comparison, including looks after first release."""
    passed = np.zeros(len(ticks), np.uint8)
    probes = np.full((3, int(offsets[5 * audit_rows])), np.nan)
    stats = []
    for j, (h, inverse) in enumerate(zip(H, INVERSE, strict=True)):
        stop_check()
        args = _queries(paths, offsets, ticks, h)
        order = np.argsort(args[0], kind="stable")
        near = np.zeros(len(ticks), np.bool_)
        groups = _evaluate(*args, order, table(), h, inverse, 1 << j, passed, probes[j], near)
        fallback(paths, offsets, ticks, h, inverse, 1 << j, passed, near)
        stats.append({"h": h, "closed": len(order), "groups": groups, "exact_fallback": int(near.sum())})
        del args, order, near
    return passed, probes, stats


def releases(offsets, ticks, passed):
    """Records sorted by path, policy, decision time and then original flag number."""
    p = np.flatnonzero(passed)
    z = np.searchsorted(offsets, p, side="right") - 1
    events = np.empty(len(p), RECORD)
    events["row"], events["source"] = z // 5, z % 5
    events["k"] = p - offsets[z] + 1
    events["t"] = ticks[p]
    events["h"] = np.array([0, 96, 192, 96, 384, 96, 192, 96], np.uint16)[passed[p]]
    when = events["t"] + events["h"]
    e.check(np.all(when <= 720), "late release")
    order = np.lexsort((events["k"], when, z))
    n = len(offsets) - 1
    totals = np.bincount(z, minlength=n).astype(np.uint16)
    first = np.full(n, 721, np.uint16)
    np.minimum.at(first, z, when)
    first[first > 720] = 0
    return events[order], totals.reshape(-1, 5), first.reshape(-1, 5)


def audit(paths, data, probes, rows):
    """Independent scalar traversal, without the accelerated key or its quota factors."""
    off, ticks = data["offsets"], data["tick"]
    matches, unavailable, worst = 0, 0, 0.0
    expected = []
    for i in range(rows):
        stop_check()
        x = tuple(map(int, paths[i]))
        for d in range(5):
            lo, hi = map(int, off[5 * i + d : 5 * i + d + 2])
            issued = []
            for k, p in enumerate(range(lo, hi), 1):
                t = int(ticks[p])
                mask = 0
                for j, (h, share) in enumerate(
                    zip((96, 192, 384), (Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)), strict=True)
                ):
                    if t + h > 720:
                        e.check(np.isnan(probes[j, p]), "missing fact must not be scored")
                        unavailable += 1
                        continue
                    control = x[720:]
                    rank = followup_rank(x[:720], control[t - 1], control[t : t + h]).p
                    error = float(abs(Fraction.from_float(float(probes[j, p])) - rank) / rank)
                    worst = max(worst, error)
                    e.check(error < BAND, f"relative error path {i}, detector {d}, t {t}, h {h}")
                    matches += 1
                    if rank <= share / (2000 * k * (k + 1)):
                        if not mask:
                            issued.append((i, d, k, t, h))
                        mask |= 1 << j
                e.check(data["passed"][p] == mask, f"decision path {i}, detector {d}, k {k}")
            issued.sort(key=lambda r: (r[3] + r[4], r[2]))
            expected.extend(issued)
            e.check(data["total"][i, d] == len(issued), "release counts")
            first = sum(issued[0][-2:]) if issued else 0
            e.check(data["first"][i, d] == first, "first release")
    events = data["releases"]
    e.check(events[events["row"] < rows].tolist() == expected, "release record mismatch")
    return {
        "rows": rows,
        "comparisons": matches,
        "unavailable": unavailable,
        "max_relative_error": worst,
        "releases": len(expected),
    }


def scalar_generation(x, seed, law):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law])))
    for path in x:
        e.check(path[0] == (rng.integers(200) < 30), "initial draw")
        for j in range(1, len(path)):
            cut = (15, 140) if law == 1 else (36, 156) if law == 2 and j - 719 >= 145 else (12, 132)
            e.check(path[j] == (rng.integers(200) < cut[path[j - 1]]), f"edge {j}")


def compute(seed, law, n):
    stop_check()
    start = perf_counter()
    x, stream = e.generate(seed, law, n)
    offsets, ticks = e.histories(x)
    generated = perf_counter()
    rows = 2 if n == 2 else 1
    passed, probes, stats = decisions(x, offsets, ticks, rows)
    events, total, first = releases(offsets, ticks, passed)
    values = {
        "bits": np.packbits(x, axis=1),
        "offsets": offsets,
        "tick": ticks,
        "passed": passed,
        "releases": events,
        "total": total,
        "first": first,
    }
    end = perf_counter()
    e.check_reference(x, offsets, ticks, min(8, n))
    if n == 2:
        scalar_generation(x, seed, law)
    check = audit(x, values, probes, rows)
    info = {
        "seed": seed,
        "law": e.LAWS[law],
        "n": n,
        "stream_sha256": stream,
        "flags": len(ticks),
        "looks": stats,
        "releases": len(events),
        "reference_rows": min(8, n),
        "audit": check,
    }
    times = {"generation_flags": generated - start, "grouped": end - generated, "audit": perf_counter() - end}
    return values, info, times
