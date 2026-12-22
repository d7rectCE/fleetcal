"""E154. Repeat complete period decisions. Uniform counts by exact conditional spacings."""

import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import betainc, betaln, ndtr
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks
import panel_metrics as pm

from fleetcal.period import conditional_rank_bounds

FLEET = HERE.parents[1] / "fleetcal" / "period.py"
E151 = HERE.parent / "E151-h100-fixed-bank" / "results" / "summary.json"
RULES = ("ordinary", "wilks", "bates")
CUTS = {}


def limits(k, b):
    m = pm.SIZES[k]
    q = 0.05 / k
    delta = 0.05 / (2 * k * (24 if b else 1))
    w = int(binom.ppf(delta, m, q))
    while binom.cdf(w, m, q) <= delta:
        w += 1
    assert binom.cdf(w - 1, m, q) <= delta < binom.cdf(w, m, q)
    return [int(q * (m + 1)), w, sum(v <= q for v in conditional_rank_bounds(m, delta))]


def dynamic_bank(u, m, rng):
    # Reuse m iid uniforms. Counts below sorted cuts are conditionally binomial.
    # No test uses the clamped region for release. Empty positions are coded separately.
    n, t, k = u.shape
    x = np.ascontiguousarray(u.transpose(0, 2, 1)).reshape(n * k, t)
    ix = np.argsort(x, axis=1)
    row = np.arange(n * k)
    last = np.zeros(n * k)
    remaining = np.full(n * k, m, np.int64)
    result = np.empty(x.shape, np.uint16)
    for j in range(t):
        pos = ix[:, j]
        end = x[row, pos]
        remaining -= rng.binomial(remaining, (end - last) / (1.0 - last))
        result[row, pos] = 1 + m - remaining
        last = end
    return np.ascontiguousarray(result.reshape(n, k, t).transpose(0, 2, 1))


def inputs(k, d, mix, c, i, n, smoke=False):
    def rng(role):
        return np.random.default_rng([20261212154, k, d, mix, c, i, role] + ([99] if smoke else []))

    zgen = rng(0)
    phi, rho = pm.DEPS[d]
    origin = zgen.integers(0, k, n, dtype=np.int32)
    z = zgen.standard_normal((n, pm.T, k)) * np.sqrt(1.0 - rho)
    z += zgen.standard_normal((n, pm.T, 1)) * np.sqrt(rho)
    if phi:
        for j in range(1, pm.T):
            z[:, j] *= np.sqrt(1.0 - phi * phi)
            z[:, j] += phi * z[:, j - 1]
    if mix:
        for start in (0, 12):
            target = (np.arange(k) - origin[:, None] - start // 12 * (k // 10)) % k < k // 10
            assert np.all(target.sum(axis=1) == k // 10)
            z[:, start : start + 12, :] += 3.0 * target[:, None, :]
    u = ndtr(-z)
    empty = u > 0.2
    u[empty] = 0.2
    m = pm.SIZES[k]
    a = dynamic_bank(u, m, rng(1))
    b = (1 + rng(2).binomial(m, u)).astype(np.uint16)
    return origin, empty, a, b


def stats(ranks, origin, k, mix):
    n = len(ranks[0])
    out = []
    for b, x in enumerate(ranks):
        decisions = (x[:, None, :].reshape(n, 1, -1) <= np.array(CUTS[k, b], np.uint16)[None, :, None]) & (
            x[:, None, :].reshape(n, 1, -1) > 0
        )
        out.append(pm.sums(pm.observed(decisions, origin, mix, k)))
    return np.stack(out)


def generate(k, d, mix, c, i, n=pm.BATCH, small=False):
    origin, empty, a, b = inputs(k, d, mix, c, i, n, small)
    for x in [a, b]:
        x[empty | (x > (pm.SIZES[k] + 1) // 20)] = 0
    ranks = np.stack([a, b])
    return {"ranks": ranks, "origin": origin, "stats": stats(ranks, origin, k, mix)}


def exact(k, bank, rank, j):
    # R=min(0.2,Beta(rank,m-rank+1)). New banks independently redrawn.
    if not rank:
        return 0.0
    m = pm.SIZES[k]
    v = m - rank + 1
    z = 1 if bank else j
    avoid = (
        np.exp(betaln(rank, v + z) - betaln(rank, v)) * betainc(rank, v + z, 0.2)
        + (1.0 - betainc(rank, v, 0.2)) * 0.8**z
    )
    return float(-np.expm1(k * (j if bank else 1) * np.log(avoid)))


def smoke():
    for k in pm.SIZES:
        for b in (0, 1):
            CUTS[k, b] = limits(k, b)
    assert CUTS == {(10, 0): [20, 9, 6], (10, 1): [20, 6, 2], (100, 0): [22, 8, 4], (100, 1): [22, 5, 0]}
    assert np.isclose(exact(10, 1, 20, 24), 1 - (1 - 0.005) ** 240, atol=1e-8)
    assert exact(100, 0, 22, 24) < exact(100, 1, 22, 24)
    test = np.broadcast_to(np.array([0.15, 0.06, 0.02, 0.15])[None, :, None], (20000, 4, 1))
    rec = dynamic_bank(test, 20, np.random.default_rng(5353))[:, :, 0]
    assert np.array_equal(rec[:, 0], rec[:, 3])
    direct = 1 + (np.random.default_rng(5335).random((20000, 1, 20)) < test).sum(2)
    np.testing.assert_allclose(rec.mean(0), direct.mean(0), atol=0.08)
    np.testing.assert_allclose(np.cov(rec.T), np.cov(direct.T), atol=0.1)
    for k, d, mix in [(10, 0, 0), (100, 1, 1), (100, 3, 0), (10, 2, 1)]:
        results = generate(k, d, mix, 0, 0, 11, True)
        assert np.array_equal(results["ranks"], generate(k, d, mix, 0, 0, 11, True)["ranks"])
        origin = results["origin"]
        for b, raw in enumerate(results["ranks"]):
            for r, cut in enumerate(CUTS[k, b]):
                positive = (raw > 0) & (raw <= cut)
                truth = (
                    np.arange(k)[None, None, :] - origin[:, None, None] - np.arange(24)[None, :, None] // 12 * (k // 10)
                ) % k < (k // 10 if mix else 0)
                row = results["stats"][b, r, -1]
                assert row[0] == (positive & ~truth).sum() and row[2] == (positive & truth).sum()
                assert row[6] == (positive & ~truth).any(axis=1).sum()


def summarize(fetch):
    out = pm.aggregate(fetch, RULES, lambda k, b, r: CUTS[k, b][RULES.index(r)] == 0)
    out["limits"] = {f"{k}-{pm.BANKS[b]}": v for (k, b), v in CUTS.items()}
    for k in pm.SIZES:
        for b, bank in enumerate(pm.BANKS):
            for r, rank in zip(RULES, CUTS[k, b], strict=True):
                for j in pm.ENDS:
                    y = out["cells"][f"{k}-0-0-{bank}"][r][str(j)]
                    y["exact"] = exact(k, b, rank, j)
    observed = blocks.read(E151)["cells"]
    out["projection"] = {
        key: {r: {str(j): float(-math.expm1(math.log1p(-v[r]["any"]) * j)) for j in pm.ENDS} for r in RULES}
        for key, v in observed.items()
    }
    return out


if __name__ == "__main__":
    blocks.run(HERE, smoke, pm.tasks(), generate, summarize, (pm.TOOL, FLEET, E151), workers=10, group=40)
