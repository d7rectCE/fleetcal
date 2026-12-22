"""E290: full paths, no rolling refit. Units: multiples of known address SD."""

import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from numba import njit

KS = (10, 100)
PHI = (0.3, 0.7)
NAMES = (
    "native",
    "open",
    "daymax",
    "matched",
    "free",
    "mean",
    "cusum",
    "white",
    "raw_cusum",
    "single",
    "bet",
    "restart",
)
CASES = ("base", "shift", "weak", "ramp", "repeat", "scale", "early")
MU = math.sqrt(2 / math.pi)
SD = math.sqrt(1 - 2 / math.pi)
CLIP = (MU * (1 - math.exp(-4.5)) + 3 * math.erfc(3 / math.sqrt(2))) / 3


@njit(nogil=True)
def scan(z, g, k, off, root_rho, root_id, stress, upper, levels, bank, cases):
    n = len(z)
    maxima = np.empty((n, 4))
    out = np.zeros((n, len(cases), 2, 12), dtype=np.int16)
    for i in range(n):
        kind = (i + off) % 2
        phi = 0.3 if kind == 0 else 0.7
        ar = 0.95 if stress else phi
        noise = math.sqrt(1 - ar * ar)
        white_sd = math.sqrt(1 - phi * phi)
        for r in range(len(cases)):
            case = cases[r]
            x = prev = 0.0
            cus = wh = cm = wm = tot = day = 0.0
            flagmax = -np.inf
            capital = 1.0
            rest = 0.0
            for t in range(720):
                innov = root_rho * g[i // k, t] + root_id * z[i, t]
                x = innov if t == 0 else ar * x + noise * innov
                y = x
                if case == 6 and t >= 144:
                    y += 1.0
                if t >= 360:
                    if case == 1:
                        y += 1.0
                    if case == 2:
                        y += 0.5
                    if case == 3:
                        y += 1.5 * (t - 359) / 360
                    if case == 4 and (t - 360) % 96 < 48:
                        y += 1.5
                    if case == 5:
                        y *= 1.5
                loss = abs(y)
                eps = (y - phi * prev) / white_sd if t else y
                prev = y
                day += loss
                tot += loss
                cus = max(0.0, cus + (loss - MU) / SD - 0.25)
                wh = max(0.0, wh + (abs(eps) - MU) / SD - 0.25)
                cm = max(cm, cus)
                wm = max(wm, wh)
                if not bank:
                    factor = 1 + min(loss, 3.0) / 3 - CLIP
                    capital *= factor
                    if t % 24 == 0:
                        rest += 1
                    rest *= factor
                    for b in range(2):
                        p = levels[kind, b]
                        row = out[i, r, b]
                        if not row[6] and cus > p[4]:
                            row[6] = t + 1
                        if not row[7] and wh > p[5]:
                            row[7] = t + 1
                        if not row[8] and cus > 5:
                            row[8] = t + 1
                        target = 200 if b == 0 else 2000
                        if not row[10] and capital >= target:
                            row[10] = t + 1
                        if not row[11] and (rest + 29 - t // 24) >= 30 * target:
                            row[11] = t + 1
                if t % 24 == 23:
                    score = day / 24
                    day = 0.0
                    if score > upper[kind]:
                        flagmax = max(score, flagmax)
                    if not bank:
                        for b in range(2):
                            p = levels[kind, b]
                            row = out[i, r, b]
                            lower = tot / 720
                            if flagmax > -np.inf:
                                if not row[0]:
                                    row[0] = t + 1
                                if not row[1] and lower > p[0]:
                                    row[1] = t + 1
                                if not row[2] and flagmax > p[1]:
                                    row[2] = t + 1
                                if not row[3] and lower > p[2]:
                                    row[3] = t + 1
                            if not row[4] and lower > p[3]:
                                row[4] = t + 1
                            if t == 719:
                                if lower > p[3]:
                                    row[5] = 720
                                if lower > p[6]:
                                    row[9] = 720
            maxima[i, 0] = tot / 720
            maxima[i, 1] = flagmax
            maxima[i, 2] = cm
            maxima[i, 3] = wm
    return maxima, out


def rng(*key):
    return np.random.default_rng(np.random.SeedSequence(key))


def simulate(key, num, rho, stress, upper, levels, bank=False, alt=False):
    # Fixed substreams per batch, independent of thread scheduling.
    cases = np.arange(7 if alt else 1, dtype=np.int64)
    k = 2 if bank else 100
    batch = 2000 // k if not alt else 5

    def block(start):
        count = min(batch, num - start)
        gen = rng(*key, start)
        g = gen.standard_normal((count, 720)) if rho else np.zeros((count, 720))
        z = gen.standard_normal((k * count, 720))
        a, b = scan(z, g, k, 0, math.sqrt(rho), math.sqrt(1 - rho), stress, upper, levels, bank, cases)
        return a.reshape(count, k, 4) if bank else b.reshape(count, k, len(cases), 2, len(NAMES))

    with ThreadPoolExecutor(max_workers=3) as pool:
        starts = iter(range(0, num, batch))
        while True:
            tasks = [pool.submit(block, i) for i in (next(starts, None) for _ in range(6)) if i is not None]
            if not tasks:
                break
            for task in tasks:
                yield task.result()


def ar_path(z, phi):
    x = z.copy()
    for t in range(1, len(x)):
        x[t] = phi * x[t - 1] + math.sqrt(1 - phi**2) * z[t]
    return x


def fit(seed):
    limits = []
    for i, phi in enumerate(PHI):
        x = np.abs(ar_path(rng(seed, 0, i).standard_normal(2048), phi))
        chunks = np.r_[x[:2040].reshape(-1, 24).mean(1), x[2040:].mean()]
        limits.append(chunks.mean() + 3 * chunks.std())
    return np.array(limits)


def calibrate(seed, b):
    upper = fit(seed)
    levels = np.zeros((2, 2, 7))
    bank = np.concatenate(list(simulate((seed, 1), b, 0.0, False, upper, levels, bank=True)))
    for i in range(2):
        a, f, c, w = bank[:, i].T

        def cut(x, j):
            return np.partition(x, -j)[-j]

        for j, k in enumerate(KS):
            m = (b + 1) * 35 // (1000 * k)
            if m == 0:
                raise ValueError("rank not reachable")
            levels[i, j] = [
                cut(a, (b + 1) // (20 * k)),
                cut(f, m),
                cut(np.where(np.isfinite(f), a, -np.inf), m),
                cut(a, m),
                cut(c, m),
                cut(w, m),
                cut(a, (b + 1) // 20),
            ]
    if not np.isfinite(levels).all():
        raise ValueError("empty flag threshold")
    return upper, levels


def check():
    # Scalar/vector cross-check, including prefix invariance, terminal and gated events.
    upper = fit(29000)
    levels = np.broadcast_to(np.array([0.81, 1.15, 0.84, 0.83, 9.0, 11.0, 0.79]), (2, 2, 7)).copy()
    for i, (rho, stress) in enumerate([(0.0, False), (0.5, False), (0.5, True)]):
        z = rng(29000, 2, i).standard_normal((100, 720))
        g = rng(29000, 3, i).standard_normal((1, 720))
        args = (z, g, 100, 0, math.sqrt(rho), math.sqrt(1 - rho), stress, upper, levels)
        a, b = scan(*args, False, np.arange(7))
        np.testing.assert_array_equal(a, scan(*args, True, np.array([6]))[0])
        for j in range(8):
            typ = j % 2
            phi = PHI[typ]
            x = ar_path(math.sqrt(rho) * g[0] + math.sqrt(1 - rho) * z[j], 0.95 if stress else phi)
            for v in range(7):
                y = x.copy()
                if v == 1:
                    y[360:] += 1
                if v == 2:
                    y[360:] += 0.5
                if v == 3:
                    y[360:] += np.linspace(1 / 240, 1.5, 360)
                if v == 4:
                    y[360:] += 1.5 * ((np.arange(360) % 96) < 48)
                if v == 5:
                    y[360:] *= 1.5
                if v == 6:
                    y[144:] += 1
                loss = np.abs(y)
                ma = loss.reshape(30, 24).mean(1)
                flags = ma > upper[typ]
                lo = ma.cumsum() / 30

                def first(mask, step=1):
                    return int(np.argmax(mask) + 1) * step if mask.any() else 0

                def chart(values):
                    sm = np.r_[0.0, np.cumsum((np.abs(values) - MU) / SD - 0.25)]
                    return (sm - np.minimum.accumulate(sm))[1:]

                cu = chart(y)
                wh = chart(np.r_[y[0], (y[1:] - phi * y[:-1]) / math.sqrt(1 - phi**2)])
                fac = 1 + np.minimum(loss, 3.0) / 3 - CLIP
                restart = np.zeros(720)
                for t in range(0, 720, 24):
                    restart[:t] += 1
                    restart[t:] += fac[t:].cumprod()
                for s, k in enumerate(KS):
                    row = [
                        first(flags, 24),
                        first(flags.cumsum() * (lo > 0.81) > 0, 24),
                        first(flags & (ma > 1.15), 24),
                        first((flags.cumsum() > 0) & (lo > 0.84), 24),
                        first(lo > 0.83, 24),
                        720 * int(lo[-1] > 0.83),
                        first(cu > 9.0),
                        first(wh > 11.0),
                        first(cu > 5.0),
                        720 * int(lo[-1] > 0.79),
                        first(fac.cumprod() >= 20 * k),
                        first(restart >= 600 * k),
                    ]
                    np.testing.assert_array_equal(row, b[j, v, s])
        aa = np.where((b[:, 0] > 0) & (b[:, 0] <= 360), b[:, 0], 0)
        for v in range(1, 6):
            np.testing.assert_array_equal(aa, np.where(b[:, v] <= 360, b[:, v], 0))
    print("pilot: 3 modes, scalar first times and prefix checks passed", flush=True)
