"""Synthetic hourly errors and daily score streams shared by the monitoring studies."""

from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve()
LAWS = ("AR-N", "AR-T", "GARCH")
NAMES = (
    "day",
    "close",
    "cumulative",
    "roll3",
    "roll7",
    "roll14",
    "cap7",
    "cusum",
    "capcusum",
    "ph",
    "white",
    "capmulti",
    "signed",
    "joint",
)
WIDTH = (1, 3, 7, 14)
P = len(NAMES)


@njit(nogil=True)
def evolve(z, shared, garch):
    for i in range(len(z)):
        for b in range(z.shape[1]):
            e = 0.0
            v = 1.0
            for j in range(z.shape[2]):
                w = np.sqrt(0.7) * z[i, b, j] + np.sqrt(0.3) * shared[i, j]
                if garch:
                    v = 0.05 + 0.10 * e * e + 0.85 * v
                    e = np.sqrt(v) * w
                else:
                    e = 0.7 * e + np.sqrt(0.51) * w
                z[i, b, j] = e
    return z[:, :, 512:]


def paths(rng, law, n, k=1, h=720):
    def draw(shape):
        if law == 1:
            a = rng.standard_t(3, size=shape)
            a /= np.sqrt(3.0)
            return a
        return rng.standard_normal(shape)

    return evolve(draw((n, k, h + 512)), draw((n, h + 512)), law == 2)


def features(x, ref):
    # x is a separate fitting sample, never a calibration or audit row.
    a = np.abs(x)
    w = np.minimum(1.5, a)
    s = np.clip(x, -1.5, 1.5)
    y = np.abs(ref)
    daily = np.r_[y[:2040].reshape(85, 24).mean(1), y[2040:].mean()]
    par = np.array(
        [
            daily.mean() + 3 * daily.std(),
            a.mean(),
            a.std(),
            w.mean(),
            w.std(),
            *[w[:, : d * 24].mean(1).std() for d in WIDTH],
            *[s[:, : d * 24].mean(1).std() for d in WIDTH],
        ]
    )
    assert np.isfinite(par).all() and (par > 0).all()
    return par


def setup(rng, law, n=8192):
    ref = paths(rng(0), law, 1, 1, 2048)[0, 0]
    state = rng(1)
    x = np.concatenate([paths(state, law, min(256, n - i))[:, 0] for i in range(0, n, 256)])
    return features(x, ref)


@njit(nogil=True)
def daily(x, law, par):
    n = len(x)
    days = x.shape[1] // 24
    ans = np.full((n, days, 14), -np.inf)
    # Daily cumulative sums, one initial zero for each channel.
    totals = np.zeros((days + 1, 4))
    for i in range(n):
        prev = 0.0
        v = 1.0
        running = 0.0
        page = 0.0
        bottom = np.inf
        cs = 0.0
        csc = 0.0
        for j in range(days):
            raw = 0.0
            cap = 0.0
            sign = 0.0
            white = 0.0
            mx = 0.0
            mxc = 0.0
            mxp = -np.inf
            for t in range(24 * j, 24 * j + 24):
                e = x[i, t]
                a = abs(e)
                w = min(1.5, a)
                raw += a
                cap += w
                sign += min(1.5, max(-1.5, e))
                if law == 2:
                    v = 0.05 + 0.10 * prev * prev + 0.85 * v
                    white += a / np.sqrt(v)
                else:
                    white += abs(e - 0.7 * prev) / np.sqrt(0.51)
                prev = e
                cs = max(0.0, cs + (a - par[1]) / par[2] - 0.25)
                csc = max(0.0, csc + (w - par[3]) / par[4] - 0.25)
                mx = max(cs, mx)
                mxc = max(csc, mxc)
                running += (a - running) / (t + 1)
                page = 0.9999 * page + (a - running) - 0.005
                bottom = min(bottom, page)
                if t >= 29:
                    mxp = max(mxp, page - bottom)
            end = j + 1
            totals[end, 0] = totals[j, 0] + raw
            totals[end, 1] = totals[j, 1] + cap
            totals[end, 2] = totals[j, 2] + sign
            totals[end, 3] = totals[j, 3] + white
            out = ans[i, j]
            if raw / 24 > par[0]:
                out[0] = raw / 24
            if end == days:
                out[1] = totals[end, 0] / (24 * end)
            out[2] = totals[end, 0] / (24 * end)
            if end >= 7:
                out[6] = (totals[end, 1] - totals[end - 7, 1]) / 168.0
                out[10] = (totals[end, 3] - totals[end - 7, 3]) / 168.0
            out[7] = mx
            out[8] = mxc
            out[9] = mxp
            for q in range(4):
                width = WIDTH[q]
                if end >= width:
                    count = 24 * width
                    if q > 0:
                        out[q + 2] = (totals[end, 0] - totals[end - width, 0]) / count
                    avg = (totals[end, 1] - totals[end - width, 1]) / count
                    signed = (totals[end, 2] - totals[end - width, 2]) / count
                    out[11] = max(out[11], (avg - par[3]) / par[5 + q])
                    out[12] = max(out[12], abs(signed) / par[9 + q])
            out[13] = max(out[11], out[12])
    return ans


@njit(nogil=True)
def peaks(x):
    out = np.full((len(x), x.shape[2]), -np.inf)
    for i in range(len(x)):
        for t in range(x.shape[1]):
            for j in range(x.shape[2]):
                out[i, j] = max(out[i, j], x[i, t, j])
    return out


@njit(nogil=True)
def firsts(x, cuts):
    n = len(x)
    out = np.zeros((n, len(cuts), x.shape[2]), np.int16)
    for i in range(n):
        for t in range(x.shape[1]):
            for r in range(len(cuts)):
                for j in range(x.shape[2]):
                    if out[i, r, j] == 0 and x[i, t, j] > cuts[r, j]:
                        out[i, r, j] = 24 * (t + 1)
    return out


def smoke(law, par, rng):
    from river.drift import PageHinkley

    e = paths(rng, law, 3, 2).reshape(6, 720)
    out = daily(e, law, par)
    peak = peaks(out)
    np.testing.assert_array_equal(peak, out.max(1))
    for i, x in enumerate(e):
        a = np.abs(x)
        day = a.reshape(30, 24).mean(1)
        np.testing.assert_allclose(out[i, :, 0], np.where(day > par[0], day, -np.inf), rtol=1e-12)
        np.testing.assert_allclose(out[i, :, 2], np.cumsum(day) / np.arange(1, 31), rtol=1e-12)
        for t in [1, 3, 6, 7, 13, 14, 30]:
            z = []
            w = []
            for q, d in enumerate(WIDTH):
                if t >= d:
                    sl = x[24 * (t - d) : 24 * t]
                    z.append(abs(np.clip(sl, -1.5, 1.5).mean()) / par[9 + q])
                    w.append((np.minimum(1.5, np.abs(sl)).mean() - par[3]) / par[5 + q])
                    if q:
                        np.testing.assert_allclose(out[i, t - 1, q + 2], np.mean(np.abs(sl)), rtol=1e-12)
            np.testing.assert_allclose(out[i, t - 1, 11:], [max(w), max(z), max(w + z)], atol=1e-10)
        ph = PageHinkley(mode="up", threshold=np.inf)
        sequence = []
        for t, x0 in enumerate(a):
            ph.update(x0)
            sequence.append(ph._sum_increase - ph._min_increase if t >= 29 else -np.inf)
        np.testing.assert_allclose(out[i, :, 9], np.array(sequence).reshape(30, 24).max(1), atol=1e-10)
        if law == 2:
            v = 1.0
            innovations = []
            for x0, x1 in zip(np.r_[0.0, x[:-1]], x, strict=True):
                v = 0.05 + 0.1 * x0 * x0 + 0.85 * v
                innovations.append(abs(x1) / np.sqrt(v))
        else:
            innovations = np.abs(x - 0.7 * np.r_[0.0, x[:-1]]) / np.sqrt(0.51)
        np.testing.assert_allclose(out[i, -1, 10], np.mean(innovations[-168:]), rtol=1e-12)
        for q, col in [(1, 7), (3, 8)]:
            y = a if q == 1 else np.minimum(a, 1.5)
            w = np.r_[0.0, np.cumsum((y - par[q]) / par[q + 1] - 0.25)]
            np.testing.assert_allclose(peak[i, col], (w - np.minimum.accumulate(w)).max(), atol=1e-10)
    cuts = np.stack([peak[0], np.full(P, 5.0)])
    times = firsts(out, cuts)
    for r, cut in enumerate(cuts):
        m = out > cut
        assert np.array_equal(times[:, r, :], np.where(m.any(1), (1 + m.argmax(1)) * 24, 0))
