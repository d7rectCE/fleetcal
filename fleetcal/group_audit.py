"""Group 100 binary error histories, then screen on later, disjoint ticks."""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import betaln, xlogy

K, SIZE = 100, 20
METHODS = ("id", "random26711", "random26712", "rates", "dependence", "joint")


def _features(x):
    valid = x >= 0
    pair = valid[:, :-1] & valid[:, 1:]
    code = np.where(pair, 2 * x[:, :-1] + x[:, 1:], -1)
    counts = np.stack([(code == i).sum(axis=1) for i in range(4)], axis=1).reshape(K, 2, 2)
    n = counts.sum(axis=2)
    rates = counts[:, :, 1] / np.maximum(1, n)
    v = np.arcsin(np.sqrt(rates))
    dist = ((v[:, None] - v[None, :]) ** 2).sum(axis=2)
    mean = np.maximum(0, x).sum(axis=1) / np.maximum(1, valid.sum(axis=1))
    z = np.where(valid, x - mean[:, None], 0.0)
    norms = np.linalg.norm(z, axis=1)
    z /= np.where(norms > 0, norms, 1)[:, None]
    gram = z @ z.T
    insufficient = (valid.mean(axis=1) < 0.90) | (n.min(axis=1) < 100) | (norms == 0)
    floor = max(0.0, (gram.sum() / (K // SIZE) - gram.trace()) / (K * (SIZE - 1)))
    return dist, abs(gram), float(floor), insufficient, code, counts


def _partition(cost):
    """Steepest improving equal-size swap, with deterministic tie order."""
    groups = np.arange(K) // SIZE
    for _ in range(500):
        sums = cost @ np.eye(K // SIZE)[groups]
        delta = sums[:, groups] - sums[np.arange(K), groups][:, None]
        delta = delta + delta.T - 2 * cost
        delta[groups[:, None] == groups[None, :]] = np.inf
        i, j = np.unravel_index(delta.argmin(), delta.shape)
        if delta[i, j] >= -1e-10:
            break
        groups[i], groups[j] = groups[j], groups[i]
    return np.stack([np.flatnonzero(groups == g) for g in range(K // SIZE)])


def _plans(dist, dep):
    def norm(a):
        a = a.copy()
        np.fill_diagonal(a, 0)
        return a / max(1e-15, a.sum() / (K * (K - 1)))

    d, r = norm(dist), norm(dep)
    return {
        "id": np.arange(K).reshape(-1, SIZE),
        **{f"random{s}": np.random.default_rng(s).permutation(K).reshape(-1, SIZE) for s in (26711, 26712)},
        "rates": _partition(d),
        "dependence": _partition(r),
        "joint": _partition(d + r),
    }


def _kt(c):
    return betaln(c[..., 0] + 0.5, c[..., 1] + 0.5) - math.log(math.pi)


def _mle(c):
    n = c.sum(axis=-1)
    return xlogy(c, c).sum(axis=-1) - xlogy(n, n)


def _extra(c):
    # (..., context bit, previous bit, next bit).
    return _kt(c).sum(axis=(-1, -2)) - _mle(c.sum(axis=-3)).sum(axis=-1)


def _evidence(x, code):
    transitions = np.stack([code == i for i in range(4)], axis=1).astype(float)
    # Condition on the entire independent peer tape, including its missingness.
    peers = np.stack([x[:, 1:] == i for i in (0, 1)], axis=1).astype(float)
    pairs = np.einsum("ijt,klt->iklj", transitions, peers, optimize=True).round()
    lag = np.stack([x[:, :-6] == i for i in (0, 1)], axis=1)
    past = np.einsum("ijt,ilt->ilj", transitions[:, :, 5:], lag)
    return _extra(pairs.reshape(K, K, 2, 2, 2)), _extra(past.reshape(K, 2, 2, 2))


def _average(a, groups):
    return float(np.mean([a[np.ix_(g, g)][np.triu_indices(SIZE, 1)].mean() for g in groups]))


def _screen(g, counts, peer, lag, names):
    c = counts[g]
    separate = float(_kt(c).sum() - _mle(c.sum(axis=0)).sum())
    sub = peer[np.ix_(g, g)]
    np.fill_diagonal(sub, -np.inf)
    i, j = np.unravel_index(sub.argmax(), sub.shape)
    k = int(g[lag[g].argmax()])
    tests = {}
    for key, value, multiplicity, witness in (
        ("heterogeneity", separate, 1, []),
        ("lag6", lag[k], SIZE, [names[k]]),
        ("synchronous", sub[i, j], SIZE * (SIZE - 1), [names[g[i]], names[g[j]]]),
    ):
        cutoff = math.log(len(METHODS) * (K // SIZE) * 3 * multiplicity / 0.05)
        tests[key] = {
            "log_e": float(value),
            "cutoff": cutoff,
            "reject": bool(value > cutoff + 1e-8),
            "witness": witness,
        }
    return tests


def _conflicts(peer, names):
    cutoff = math.log(len(METHODS) * K * 3 * (SIZE - 1) / 0.05)
    graph = np.maximum(peer, peer.T) > cutoff + 1e-8
    np.fill_diagonal(graph, False)
    masks = [sum(1 << int(j) for j in np.flatnonzero(row)) for row in graph]

    def search(vertices, need):
        if not need:
            return []
        while vertices.bit_count() >= need:
            first = vertices & -vertices
            vertices ^= first
            i = first.bit_length() - 1
            rest = search(vertices & masks[i], need - 1)
            if rest is not None:
                return [i, *rest]
        return None

    clique = search((1 << K) - 1, K // SIZE + 1) or []
    return {
        "edges": int(graph.sum() // 2),
        "cutoff": cutoff,
        "clique": [names[i] for i in clique],
        "witnesses": [
            [names[i], names[j], float(peer[i, j])]
            for i in clique
            for j in clique
            if i != j and peer[i, j] > cutoff + 1e-8
        ],
    }


def assess(series, split):
    """Input maps each of 100 addresses to aligned ticks 0/1/-1 (missing)."""
    if not isinstance(series, dict) or len(series) != K or any(type(k) is not str or not k.strip() for k in series):
        raise ValueError("expected 100 distinct named addresses")
    names = list(series)
    for row in series.values():
        if np.ma.isMaskedArray(row) or np.asarray(row).dtype.kind not in "iu":
            raise ValueError("use integers 0/1/-1")
    x = np.asarray(list(series.values()))
    if x.ndim != 2 or x.dtype.kind not in "iu" or not np.isin(x, [-1, 0, 1]).all():
        raise ValueError("expected aligned integer rows with 0/1/-1")
    if type(split) is not int or min(split, x.shape[1] - split) < 7:
        raise ValueError("need two disjoint segments of at least seven ticks")
    x = x.astype(np.int8)
    d, r, _, train_bad, _, _ = _features(x[:, :split])
    plans = _plans(d, r)
    audit = x[:, split:]
    ad, ar, floor, audit_bad, code, counts = _features(audit)
    peer, lag = _evidence(audit, code)
    bad = [names[i] for i in np.flatnonzero(train_bad | audit_bad)]
    output = {}
    for key, groups in plans.items():
        tests = [_screen(g, counts, peer, lag, names) for g in groups]
        rejected = [i for i, t in enumerate(tests) if any(v["reject"] for v in t.values())]
        output[key] = {
            "screen": "insufficient" if bad else "reject" if rejected else "no_violation_detected",
            "groups": [[names[i] for i in g] for g in groups],
            "train": [_average(d, groups), _average(r, groups)],
            "audit": [_average(ad, groups), _average(ar, groups)],
            "tests": tests,
            "rejected_groups": rejected,
        }
    improved = all(a < b for a, b in zip(output["joint"]["audit"], output["id"]["audit"], strict=True))
    status = (
        "insufficient" if bad else "reject" if output["joint"]["rejected_groups"] or not improved else "shadow_only"
    )
    return {
        "status": status,
        "conflicts": _conflicts(peer, names),
        "automatic_release": False,
        "insufficient": bad,
        "train_ticks": split,
        "audit_ticks": audit.shape[1],
        "dependence_floor": floor,
        "both_improved": improved,
        "plans": output,
    }


def _unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("duplicate key")
    return dict(items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        p = json.loads(args.input.read_bytes(), object_pairs_hook=_unique)
        if not isinstance(p, dict) or set(p) != {"series", "split"}:
            raise ValueError("expected series and split")
        print(json.dumps(assess(p["series"], p["split"]), allow_nan=False))
    except (ValueError, TypeError, OSError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
