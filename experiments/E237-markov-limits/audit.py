"""Independent numerical audit of the E237 results. Run from code without -O."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from numba import njit
from scipy.special import betainc

root = Path("experiments/E237-markov-limits")
if not __debug__:
    raise RuntimeError("The audit requires Python assertions")


def rd(f):
    return json.loads((root / f).read_text("utf8"))


m = rd("results/manifest.json")
summary = rd("report/summary.json")
checks = 0


def verify(path, h):
    global checks
    assert hashlib.sha256(path.read_bytes()).hexdigest() == h, path
    checks += 1


for d, di in ((root, rd("report/sha256.json")), (Path("."), m["inputs"]["sha256"])):
    for path, h in di.items():
        verify(d / path, h)
verify(root / "results/pilot.json", m["pilot_sha256"])
verify(root / "results/level.json", m["level_sha256"])
for cell in m["cells"]:
    verify(root / "results" / cell["file"], cell["sha256"])
print("hashes", checks)


# Unconditional Markov probabilities by forward recursion over #01, #11 and endpoint.
def markov(n, U, V, first, changed):
    a = np.zeros((2, U + 1, V + 1))
    a[first, 0, 0] = 1
    for step in range(n):
        r, s = (0.075, 0.7) if changed < 0 else (0.18, 0.78) if step >= n - changed else (0.06, 0.66)
        b = np.empty_like(a)
        b[0] = (1 - r) * a[0] + (1 - s) * a[1]
        b[1] = 0
        b[1, 1:, :] += r * a[0, :-1, :]
        b[1, :, 1:] += s * a[1, :, :-1]
        a = b
    return a


@njit
def compute(pref, inds, s0, s1, pooled, ks):
    power = np.zeros((pooled.shape[0], pooled.shape[1], len(ks), 2))
    gap = 1.0
    for u in range(len(pooled)):
        for ones in range(pooled.shape[1]):
            if pooled[u, ones] == 0:
                continue
            level = 0
            rem = 0.0
            alt = 0.0
            for i in range(len(inds)):
                b, c, d = inds[i]
                if u < c or ones < d:
                    continue
                left = pref[b, u - c, ones - d]
                if left == 0:
                    continue
                p = left * s0[i]
                w = left * s1[i]
                while level < len(ks):
                    bound = pooled[u, ones] / ks[level]
                    gap = min(gap, abs((rem + p) / bound - 1.0))
                    if rem + p <= bound:
                        break
                    power[u, ones, level, 0] = rem / pooled[u, ones]
                    power[u, ones, level, 1] = alt + (bound - rem) / p * w
                    level += 1
                if level == len(ks):
                    break
                rem += p
                alt += w
            assert level == len(ks)
    return power, gap


U, V = 140, 480
ks = np.array([2000])
S = [np.array([markov(192, 96, 192, b, c) for b in (0, 1)]) for c in (0, 192)]
result = np.zeros(2)
g = 1
hits = 0
for e in [0, 1]:
    a = S[0][:, e, :, :]
    b = S[1][:, e, :, :]
    sel = a > 0
    ab = b[sel]
    an = a[sel]
    # Scores computed only from forward probabilities, without the certificate's integer labels or order.
    order = np.argsort(ab / an)[::-1].copy()
    assert np.min(np.abs(np.diff(np.log((ab / an)[order])))) > 1.0e-12
    idx = np.ascontiguousarray(np.argwhere(sel)[order])
    assert len(idx) == 18529
    for i in [0, 1]:
        prior = (0.85, 0.15)[i]
        pre = markov(863, U, V, i, 0)
        full = markov(1055, U, V, i, 0)[e]
        other = markov(1055, U, V, i, -1)[e]
        hits += int(np.sum(full > 0))
        p, gap = compute(pre, idx, an[order], ab[order], full, ks)
        g = min(gap, g)
        for k, target in enumerate((full, other)):
            result[k] += 100 * prior * math.fsum((target * p[:, :, 0, 0]).ravel())
        print("done", e, i, flush=True)
print("classes", hits, "gap", g)
for law, est in zip("AB", result, strict=True):
    z = summary["plan"]["rows"][law]
    lo, hi = map(float, z["fleet"])
    print(law, est, lo, hi)
    assert lo <= est <= hi <= 0.05
    for cell in z["E236"]:
        x = cell["observed"]
        prob = betainc(x, 40001 - x, est / 100)
        print(cell["seed"], x, prob)
        assert cell["prob_at_least_descriptive"][0] <= prob <= cell["prob_at_least_descriptive"][1]


@njit
def verify_path(bits, dates, costs, logr, factors):
    # The segment tree keeps reciprocals of the likelihood ratios up to
    # each active start. Entries expire after 192 ticks without subtraction.
    vals = np.zeros((len(bits), 3, 16, 2))
    for row in range(len(bits)):
        tree = np.zeros(512)
        mixed = 0.0
        product = 1.0
        n = np.zeros(4, np.int64)
        deadline = dates[row] + 191
        for j in range(1, 1440):
            edge = 2 * bits[row, j - 1] + bits[row, j]
            n[edge] += 1
            if j < 720:
                continue
            t = j - 719
            k = 256 + (t - 1) % 192
            tree[k] = 1 / product if t <= 529 else 0
            while k > 1:
                k = k // 2
                tree[k] = tree[2 * k] + tree[2 * k + 1]
            product *= factors[edge]
            mixed = (mixed + int(t <= 529)) * factors[edge]
            A = mixed + max(0, 529 - t)
            B = product * tree[1]
            for r in range(3):
                c = 529 * math.exp(n[0] * logr[r, 0] + n[1] * logr[r, 1] + n[2] * logr[r, 2] + n[3] * logr[r, 3])
                for ci in range(len(costs)):
                    gain = B - costs[ci] * c
                    if gain <= 0:
                        break
                    vals[row, r, ci, 0] = max(vals[row, r, ci, 0], gain / A)
                    if dates[row] <= t <= deadline:
                        vals[row, r, ci, 1] = max(vals[row, r, ci, 1], gain / B)
    return vals


lr = np.log(
    np.array([[0.94, 0.06, 0.34, 0.66], [0.925, 0.075, 0.3, 0.7], [0.92, 0.08, 0.3, 0.7]])
    / np.array([0.94, 0.06, 0.34, 0.66])
)
f = np.array([41 / 47, 3.0, 11 / 17, 39 / 33])
costs = [0, 5, 10, 20, 30, 40, 60, 80, 100, 120, 160, 200, 250, 300, 400, 600]
names = ["A", "B", "R3"]
margin = math.sqrt(math.log(192 / 0.05) / 200000)
for cell, res in zip(m["cells"], summary["local"]["seeds"], strict=True):
    seed = cell["info"]["seed"]
    with np.load(root / "results" / cell["file"]) as p:
        xs = np.unpackbits(p["bits"], axis=1)
        onset = p["onset"].astype(np.int64)
        z = p["z"]
    assert np.array_equal(onset, np.random.default_rng([seed, 3, 1]).integers(1, 530, 100000))
    assert hashlib.sha256(onset.tobytes()).hexdigest() == cell["info"]["onset_draw_sha256"]
    rng = np.random.default_rng([seed, 3, 0])
    H = hashlib.sha256()
    for i in range(0, len(xs), 500):
        u = rng.integers(400, size=(500, 1440))
        H.update(u.tobytes())
        X = xs[i : i + 500].astype(int)
        assert np.array_equal(u[:, 0] < 60, X[:, 0])
        cuts = np.where(
            np.arange(1, 1440)[None, :] >= 719 + onset[i : i + 500, None],
            np.where(X[:, :-1], 312, 72),
            np.where(X[:, :-1], 264, 24),
        )
        assert np.array_equal(X[:, 1:], u[:, 1:] < cuts)
    assert H.hexdigest() == cell["info"]["draw_sha256"]
    a = verify_path(xs, onset, np.array(costs), lr, f)
    err = np.max(abs(a - z))
    assert err < 1.0e-10
    print(seed, err, flush=True)
    counts = a.mean(axis=0)
    limit = np.minimum(1.0, counts + np.array(costs)[None, :, None] / 2000 + margin + 1e-8)
    assert len(res["rows"]) == 96
    for item in res["rows"]:
        k = (names.index(item["R"]), costs.index(item["c"]), item["j"] - 1)
        assert abs(item["upper"] - limit[k]) < 1e-11
        assert abs(item["mean"] - counts[k]) < 1e-11
    print("best", np.unravel_index(limit.argmin(), limit.shape), limit.min(), res["best"]["upper"])
    assert abs(limit.min() - res["best"]["upper"]) < 1e-11 and limit.min() < 0.8
    print("all checks passed")
