"""E237 II. Two simultaneous envelopes for a single local first action."""

import hashlib
import time
from decimal import Decimal as D
from decimal import localcontext
from fractions import Fraction as F

import numpy as np
from numba import njit
from plan_level import check, stop

A = (47, 3, 17, 33)
Q = (41, 9, 11, 39)
LAWS = ("A", "B", "R3")
NULL = ((50, A), (40, (37, 3, 12, 28)), (50, (46, 4, 15, 35)))
COSTS = (0, 5, 10, 20, 30, 40, 60, 80, 100, 120, 160, 200, 250, 300, 400, 600)
RATIOS = np.array([[float(F(50 * v, den * a)) for v, a in zip(r, A, strict=True)] for den, r in NULL])
CHANGE = np.array([float(F(v, a)) for v, a in zip(Q, A, strict=True)])
COST_ARRAY = np.array(COSTS, dtype=np.float64)
MARGIN = 1e-8


@njit
def draw(u, onsets):
    x = np.empty(u.shape, np.uint8)
    for i in range(len(x)):
        x[i, 0] = u[i, 0] < 60
        for j in range(1, 1440):
            if j < 719 + onsets[i]:
                cut = 264 if x[i, j - 1] else 24
            else:
                cut = 312 if x[i, j - 1] else 72
            x[i, j] = u[i, j] < cut
    return x


def generate(seed, n):
    u = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 3, 0])))
    dates = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 3, 1])))
    s = dates.integers(1, 530, n, dtype=np.int64)
    h = hashlib.sha256()
    x = np.empty((n, 1440), np.uint8)
    for j in range(0, n, 1000):
        stop()
        values = u.integers(0, 400, (min(n - j, 1000), 1440), dtype=np.int64)
        h.update(values.astype("<i8", copy=False))
        x[j : j + 1000] = draw(values, s[j : j + 1000])
    return x, s, h.hexdigest(), hashlib.sha256(s.astype("<i8", copy=False)).hexdigest()


def scalar_draws(seed, x, s):
    u = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 3, 0])))
    dates = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 3, 1])))
    for path, start in zip(x, s, strict=True):
        check(dates.integers(1, 530) == start, "independent onset")
        check((u.integers(400) < 60) == path[0], "initial draw")
        for j, bit in enumerate(path[1:], 1):
            matrix = A if j - 719 < start else Q
            p = matrix[2 * int(path[j - 1]) + 1]
            check(bit == (u.integers(400) < 8 * p), f"generator edge {j}")


@njit
def maxima(x, onsets, m, w, change, ratios, costs, audit_rows):
    """Use only positive sums. The realized start restricts the second maximum only."""
    h = x.shape[1] - m
    choices = h - w + 1
    nlaw = len(ratios)
    out = np.zeros((len(x), nlaw, len(costs), 2), np.float64)
    detail = np.empty((audit_rows, h, nlaw + 2), np.float64)
    inv = np.empty(choices)
    left = np.empty(choices)
    right = np.empty(choices)
    running = np.empty(nlaw)
    best = np.empty(nlaw)
    for row in range(len(x)):
        path = x[row]
        # Date j+1 contributes L_t / L_j for all t>=j+1.
        # Build forward/backward positive sums in blocks of w dates.
        r = 1.0
        for j in range(choices):
            inv[j] = 1.0 / r
            left[j] = inv[j] if j % w == 0 else left[j - 1] + inv[j]
            r *= change[2 * path[m + j - 1] + path[m + j]]
        for j in range(choices - 1, -1, -1):
            right[j] = inv[j] if j == choices - 1 or (j + 1) % w == 0 else inv[j] + right[j + 1]
        running[:] = 1.0
        best[:] = np.inf
        for j in range(1, m):
            edge = 2 * path[j - 1] + path[j]
            for z in range(nlaw):
                running[z] *= ratios[z, edge]
        r = 1.0
        past = 0.0
        for t in range(1, h + 1):
            edge = 2 * path[m + t - 2] + path[m + t - 1]
            r *= change[edge]
            if t <= choices:
                past += inv[t - 1]
            lo = max(0, t - w)
            hi = min(choices, t) - 1
            if lo // w != hi // w:
                active = right[lo] + left[hi]
            elif lo % w == 0:
                active = left[hi]
            else:
                # One block with its left edge clipped: its right edge is final.
                active = right[lo]
            b = r * active
            a = r * past + max(0, choices - t)
            fraction = min(1.0, b / a)
            if row < audit_rows:
                detail[row, t - 1, 0] = a / choices
                detail[row, t - 1, 1] = b / choices
            for z in range(nlaw):
                running[z] *= ratios[z, edge]
                price = choices * running[z] / b
                if row < audit_rows:
                    detail[row, t - 1, z + 2] = running[z]
                if onsets[row] <= t < onsets[row] + w:
                    best[z] = min(best[z], price)
                for k in range(len(costs)):
                    value = 1.0 - costs[k] * price
                    if value <= 0.0:
                        break
                    out[row, z, k, 0] = max(out[row, z, k, 0], fraction * value)
        for z in range(nlaw):
            if not (0.0 < best[z] < np.inf):
                raise ArithmeticError("empty date window")
            for k in range(len(costs)):
                out[row, z, k, 1] = max(0.0, 1.0 - costs[k] * best[z])
    return out, detail


def precise(path, start):
    """Direct high-precision update of all 529 separate likelihoods at every tick."""
    with localcontext() as ctx:
        ctx.prec = 70
        qr = [D(x) / D(a) for x, a in zip(Q, A, strict=True)]
        rr = [[D(50 * v) / D(den * a) for v, a in zip(r, A, strict=True)] for den, r in NULL]
        null = [D(1)] * 3
        by_date = [D(1)] * 529
        z1 = [[D(0)] * len(COSTS) for _ in LAWS]
        z2 = [[D(0)] * len(COSTS) for _ in LAWS]
        rows = []
        for j in range(1, len(path)):
            edge = 2 * int(path[j - 1]) + int(path[j])
            for z in range(3):
                null[z] *= rr[z][edge]
            if j < 720:
                continue
            t = j - 719
            for s in range(min(t, 529)):
                by_date[s] *= qr[edge]
            a = sum(by_date) / 529
            b = sum(by_date[max(0, t - 192) : min(529, t)]) / 529
            rows.append([float(item) for item in (a, b, *null)])
            for z, reference in enumerate(null):
                for k, c in enumerate(COSTS):
                    value = b - c * reference
                    z1[z][k] = max(z1[z][k], value / a)
                    if start <= t <= start + 191:
                        z2[z][k] = max(z2[z][k], value / b)
        return np.stack((z1, z2), axis=-1).astype(float), np.array(rows)


def compute(seed, n):
    x, s, h, dates = generate(seed, n)
    rows = 2 if n == 2 else 1
    scalar_draws(seed, x[:rows], s[:rows])
    stop()
    start = time.perf_counter()
    z, detail = maxima(x, s, 720, 192, CHANGE, RATIOS, COST_ARRAY, rows)
    fast = time.perf_counter() - start
    check(np.all((0 <= z) & (z <= 1)) and np.all(z[:, :, 0, 1] == 1.0), "range or zero cost")
    check(np.all(z[:, :, 1:, :] <= z[:, :, :-1, :]), "nonmonotone costs")
    check(np.all(z[:, :, 0, 0] == z[:, 0:1, 0, 0]), "cost zero depends on null")
    audit = []
    for i in range(rows):
        stop()
        target, ref = precise(x[i], int(s[i]))
        rel = abs(detail[i] / ref - 1)
        err = float(np.max(abs(z[i] - target)))
        check(np.max(rel) < 1e-10 and err < 1e-10, "direct date mixture")
        selected = sorted({1, 192, 193, 529, 530, 720, int(s[i]), int(s[i]) + 191})
        audit.append(
            {
                "s": int(s[i]),
                "ticks": len(ref),
                "max_relative_mass_error": float(rel.max()),
                "max_absolute_Z_error": err,
                "selected_errors": {str(t): float(rel[t - 1].max()) for t in selected},
            }
        )
    data = {"bits": np.packbits(x, axis=1), "onset": s.astype(np.uint16), "z": z}
    info = {"seed": seed, "n": n, "draw_sha256": h, "onset_draw_sha256": dates, "checks": audit}
    return data, info, fast
