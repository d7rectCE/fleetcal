"""Conditional codes for archived error paths, in natural log units."""

import math
from itertools import combinations, product

import numpy as np
from scipy.special import betaln, logsumexp, xlogy

from fleetcal.native import _river_detector


def counts(y, ctx, n):
    return np.bincount(2 * ctx + y, minlength=2 * n).reshape(n, 2)


def tab(x):
    return counts(x[1:], x[:-1], 2)


def mle(t):
    m = t.sum(axis=1)
    return float(xlogy(t, t).sum() - xlogy(m, m).sum())


def kt(t):
    return float((betaln(t[:, 0] + 0.5, t[:, 1] + 0.5) - math.log(math.pi)).sum())


def mix(logs):
    return float(logsumexp(logs) - math.log(len(logs)))


def higher(x, k):
    if len(x) <= k:
        return -(len(x) - 1) * math.log(2)
    ctx = np.zeros(len(x) - k, dtype=np.int32)
    for lag in range(1, k + 1):
        ctx = ctx * 2 + x[k - lag : -lag]
    return kt(counts(x[k:], ctx, 2**k)) - (k - 1) * math.log(2)


def segmented(x, k):
    edges = x[:-1] * 2 + x[1:]
    return sum(kt(np.bincount(chunk, minlength=4).reshape(2, 2)) for chunk in np.array_split(edges, k))


def profile(x):
    t = tab(x)
    return {
        "n": len(x),
        "errors": int(x.sum()),
        "transitions": t.tolist(),
        "a": float(t[0, 1] / t[0].sum()) if t[0].sum() else None,
        "b": float(t[1, 1] / t[1].sum()) if t[1].sum() else None,
    }


def diagnostic(x):
    t = tab(x)
    base = mle(t)
    h = [higher(x, k) - base for k in (2, 3, 6)]
    split = [segmented(x, k) - base for k in (2, 4, 8)]
    return {
        **profile(x),
        "higher_log_e": h,
        "split_log_e": split,
        "log_e": {"memory": mix(h), "stability": mix(split), "iid": kt(t) - mle(t.sum(axis=0, keepdims=True))},
    }


def conditional(x, y, tx, ty):
    prev = np.searchsorted(ty, tx[1:], side="right") - 1
    other = np.where(prev >= 0, y[prev], 2)
    return kt(counts(x[1:], x[:-1] * 3 + other, 6))


def paired(x, y, tx, ty):
    a = conditional(x, y, tx, ty) + kt(tab(y))
    b = conditional(y, x, ty, tx) + kt(tab(x))
    return mix([a, b]) - mle(tab(x)) - mle(tab(y))


def joint(rows):
    out = []
    for role in ("reference", "test"):
        group = [r for r in rows if r.get("role") == role]
        assert len(group) == 5
        tables = [tab(r["bits"]) for r in group]
        out.append({"role": role, "kind": "common", "log_e": sum(map(kt, tables)) - mle(sum(tables))})
        for i, j in combinations(group, 2):
            x, y = i["bits"], j["bits"]
            tx, ty = i["time"], j["time"]
            e = paired(x, y, tx, ty)
            _, a, b = np.intersect1d(tx, ty, assume_unique=True, return_indices=True)
            out.append(
                {
                    "role": role,
                    "kind": "pair",
                    "addresses": [i["name"], j["name"]],
                    "log_e": e,
                    "common_times": len(a),
                    "aligned_counts": counts(x[a], y[b], 2).tolist(),
                }
            )
    return out


def flags(x):
    fired = np.zeros(len(x), bool)
    by = {}
    for name in ("adwin", "ddm", "ph"):
        detector = _river_detector(name)
        hits = []
        for i, bit in enumerate(x.tolist()):
            detector.update(bit)
            if detector.drift_detected:
                fired[i] = True
                hits.append(i)
        by[name] = hits
    by["or"] = np.flatnonzero(fired).tolist()
    return by


def compare(x, y, a, w):
    left, right = x[a - w : a], x[a : a + w]
    pre, post = y[a - w : a], y[a : a + w]
    mass = 0
    delta = 0.0
    for value in np.union1d(pre, post):
        l = left[pre == value]
        r = right[post == value]
        m = min(len(l), len(r))
        if m:
            delta += m * (r.mean() - l.mean())
            mass += m
    return {
        "w": w,
        "before": profile(left),
        "after": profile(right),
        "delta": (int(right.sum()) - int(left.sum())) / w,
        "overlap": mass / w,
        "within": float(delta / mass) if mass else None,
    }


def events(row, signals):
    x = row["bits"]
    marks = list(map(int, row["marks"]))
    assert marks == sorted(set(marks)) and all(0 < a < len(x) for a in marks)
    primary = set(row.get("primary", marks))
    out = []
    for p, a, b in zip([0, *marks], marks, [*marks[1:], len(x)]):
        group = row["source"] if a in primary else "gas_other"
        item = {"index": a, "group": group}
        for width in (48, 192):
            w = min(width, a - p, b - a)
            result = compare(x, row["y"], a, w)
            result["flags"] = {}
            for name, ids in signals.items():
                from bisect import bisect_left

                i = bisect_left(ids, a)
                result["flags"][name] = [
                    i > 0 and ids[i - 1] >= a - w,
                    ids[i] - a + 1 if i < len(ids) and ids[i] < a + w else None,
                ]
            item[str(width)] = result
        item["old_window"] = None
        if a >= 720 and len(x) - a >= 192:
            before, after = x[a - 720 : a], x[a : a + 192]
            item["old_window"] = {
                "clean": a - p >= 720 and b - a >= 192,
                "constant_class": bool(np.ptp(row["y"][a - 720 : a + 192]) == 0),
                "before": int(before.sum()),
                "after": int(after.sum()),
                "strong": bool(before.sum() <= 108 and after.sum() >= 87),
            }
        out.append(item)
    return out


def pilot():
    # Normalization of conditional alternatives, e-value expectation for two M1 laws.
    for n in (3, 6, 9):
        x = [np.array((0, *word), np.uint8) for word in product((0, 1), repeat=n - 1)]
        for k in (2, 3, 6):
            assert math.isclose(sum(math.exp(higher(w, k)) for w in x), 1.0)
        for k in (2, 4, 8):
            assert math.isclose(sum(math.exp(segmented(w, k)) for w in x), 1.0)
        codes = [diagnostic(w) for w in x]
        for a, b in ((0.1, 0.9), (0.6, 0.15)):
            for mode in ("memory", "stability"):
                total = 0.0
                for w, c in zip(x, codes, strict=True):
                    p = np.where(w[:-1], b, a)
                    total += np.prod(np.where(w[1:], p, 1 - p)) * math.exp(c["log_e"][mode])
                assert total <= 1 + 1e-12
    x = [np.array((1, *word), np.uint8) for word in product((0, 1), repeat=3)]
    tx = np.array([1, 3, 4, 7])
    ty = np.array([3, 4, 5, 8])
    assert math.isclose(sum(math.exp(paired(a, b, tx, ty) + mle(tab(a)) + mle(tab(b))) for a in x for b in x), 1.0)
    z = np.r_[np.zeros(720, np.uint8), np.ones(192, np.uint8)]
    assert tab(z).tolist() == [[719, 1], [0, 191]]
    for seq in (z, 1 - z, z * 0):
        hits = flags(seq)
        assert hits["or"] == sorted(set().union(*(hits[k] for k in ("ph", "adwin", "ddm"))))
    row = {"bits": z, "y": z, "marks": [720], "source": "test"}
    event = events(row, {"or": [719, 720]})[0]
    assert event["192"]["within"] is None and event["192"]["flags"]["or"] == [True, 1]
    assert event["old_window"]["strong"] and event["old_window"]["clean"]
    assert events({**row, "marks": [719, 720]}, {"or": []})[1]["192"]["w"] == 1
    return {"words": 292, "pairs": 64, "flag_paths": 3, "boundaries": "ok"}
