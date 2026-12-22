"""Калибровка пути детектора бутстрепом опорного отрезка.

Бутстреп воспроизводит всю процедуру: из опоры строится бутстреп-опора длины n (по ней заново
оцениваются среднее и стандартное отклонение) и бутстреп-период длины H. Отклонения периода
стандартизуются по бутстреп-оценкам и сдвигаются на допуск tol (в единицах sd), то есть путь
строится на границе нулевой гипотезы. Для каждого пути хранится только максимум скора, поэтому
память не зависит от числа повторов B.
"""

import math

import numba as nb
import numpy as np

from fleetcal.detectors import DETECTORS, _path_max_row, spec_arrays
from fleetcal.period import _rank_at_level

SCHEMES = ("iid", "mbb", "sb", "sieve", "sieve_t", "smbb")


@nb.njit(cache=True)
def _boot_mbb(r, ell, h, b_count, tol, kinds, params, seed, out):
    np.random.seed(seed)
    n = r.shape[0]
    c1 = np.zeros(n + ell + 1)
    c2 = np.zeros(n + ell + 1)
    for i in range(n + ell):
        v = r[i % n]
        c1[i + 1] = c1[i] + v
        c2[i + 1] = c2[i] + v * v
    nbr = (n + ell - 1) // ell
    neff = nbr * ell
    z = np.empty(h)
    tmp = np.empty(kinds.shape[0])
    for b in range(b_count):
        s1 = 0.0
        s2 = 0.0
        for _ in range(nbr):
            s = np.random.randint(0, n)
            s1 += c1[s + ell] - c1[s]
            s2 += c2[s + ell] - c2[s]
        mu = s1 / neff
        sd = math.sqrt(max(s2 / neff - mu * mu, 1e-12))
        t = 0
        while t < h:
            s = np.random.randint(0, n)
            for i in range(ell):
                if t >= h:
                    break
                z[t] = (r[(s + i) % n] - mu) / sd + tol
                t += 1
        _path_max_row(z, kinds, params, tmp)
        out[b, :] = tmp


@nb.njit(cache=True)
def _boot_sb(r, ell, h, b_count, tol, kinds, params, seed, out):
    np.random.seed(seed)
    n = r.shape[0]
    q = 1.0 / ell
    c1 = np.zeros(2 * n + 1)
    c2 = np.zeros(2 * n + 1)
    for i in range(2 * n):
        v = r[i % n]
        c1[i + 1] = c1[i] + v
        c2[i + 1] = c2[i] + v * v
    z = np.empty(h)
    tmp = np.empty(kinds.shape[0])
    for b in range(b_count):
        s1 = 0.0
        s2 = 0.0
        total = 0
        while total < n:
            s = np.random.randint(0, n)
            length = min(np.random.geometric(q), n - total)
            s1 += c1[s + length] - c1[s]
            s2 += c2[s + length] - c2[s]
            total += length
        mu = s1 / n
        sd = math.sqrt(max(s2 / n - mu * mu, 1e-12))
        idx = np.random.randint(0, n)
        for t in range(h):
            if t > 0:
                if np.random.random() < q:
                    idx = np.random.randint(0, n)
                else:
                    idx = (idx + 1) % n
            z[t] = (r[idx] - mu) / sd + tol
        _path_max_row(z, kinds, params, tmp)
        out[b, :] = tmp


@nb.njit(cache=True)
def _boot_sieve(coefs, resid, n, h, b_count, tol, burn, kinds, params, seed, out):
    np.random.seed(seed)
    p = coefs.shape[0]
    m = resid.shape[0]
    hist = np.zeros(max(p, 1))
    z = np.empty(h)
    tmp = np.empty(kinds.shape[0])
    for b in range(b_count):
        for i in range(hist.shape[0]):
            hist[i] = 0.0
        s1 = 0.0
        s2 = 0.0
        for t in range(burn + n + h):
            v = resid[np.random.randint(0, m)]
            for i in range(p):
                v += coefs[i] * hist[i]
            for i in range(p - 1, 0, -1):
                hist[i] = hist[i - 1]
            if p > 0:
                hist[0] = v
            if t >= burn + n:
                z[t - burn - n] = v
            elif t >= burn:
                s1 += v
                s2 += v * v
        mu = s1 / n
        sd = math.sqrt(max(s2 / n - mu * mu, 1e-12))
        for t in range(h):
            z[t] = (z[t] - mu) / sd + tol
        _path_max_row(z, kinds, params, tmp)
        out[b, :] = tmp


@nb.njit(cache=True)
def _boot_sieve_t(coefs, df, scale, n, h, b_count, tol, burn, kinds, params, seed, out):
    """AR-sieve с параметрическими t-инновациями: может порождать всплески сильнее наблюдённых в опоре."""
    np.random.seed(seed)
    p = coefs.shape[0]
    hist = np.zeros(max(p, 1))
    z = np.empty(h)
    tmp = np.empty(kinds.shape[0])
    for b in range(b_count):
        for i in range(hist.shape[0]):
            hist[i] = 0.0
        s1 = 0.0
        s2 = 0.0
        for t in range(burn + n + h):
            v = scale * np.random.standard_t(df)
            for i in range(p):
                v += coefs[i] * hist[i]
            for i in range(p - 1, 0, -1):
                hist[i] = hist[i - 1]
            if p > 0:
                hist[0] = v
            if t >= burn + n:
                z[t - burn - n] = v
            elif t >= burn:
                s1 += v
                s2 += v * v
        mu = s1 / n
        sd = math.sqrt(max(s2 / n - mu * mu, 1e-12))
        for t in range(h):
            z[t] = (z[t] - mu) / sd + tol
        _path_max_row(z, kinds, params, tmp)
        out[b, :] = tmp


@nb.njit(cache=True)
def _boot_smbb(r, ell, period, h, b_count, tol, kinds, params, seed, out):
    """Сезонный блочный бутстреп: блоки длины, кратной периоду, начинаются в той же фазе."""
    np.random.seed(seed)
    n = r.shape[0]
    c1 = np.zeros(n + 1)
    c2 = np.zeros(n + 1)
    for i in range(n):
        c1[i + 1] = c1[i] + r[i]
        c2[i + 1] = c2[i] + r[i] * r[i]
    nbr = (n + ell - 1) // ell
    neff = nbr * ell
    ph0 = n % period
    jmax_ref = (n - ell) // period
    jmax_mon = (n - ell - ph0) // period
    z = np.empty(h)
    tmp = np.empty(kinds.shape[0])
    for b in range(b_count):
        s1 = 0.0
        s2 = 0.0
        for _ in range(nbr):
            s = period * np.random.randint(0, jmax_ref + 1)
            s1 += c1[s + ell] - c1[s]
            s2 += c2[s + ell] - c2[s]
        mu = s1 / neff
        sd = math.sqrt(max(s2 / neff - mu * mu, 1e-12))
        t = 0
        while t < h:
            s = ph0 + period * np.random.randint(0, jmax_mon + 1)
            for i in range(ell):
                if t >= h:
                    break
                z[t] = (r[s + i] - mu) / sd + tol
                t += 1
        _path_max_row(z, kinds, params, tmp)
        out[b, :] = tmp


def block_lengths(r: np.ndarray) -> tuple[int, int]:
    """Длины блоков Политиса–Уайта (с поправкой Паттона и др.): (стационарный, круговой)."""
    from arch.bootstrap import optimal_block_length

    olb = optimal_block_length(np.asarray(r, np.float64))
    cap = max(1, len(r) // 4)
    sb = int(min(max(round(float(olb["stationary"].iloc[0])), 1), cap))
    cb = int(min(max(round(float(olb["circular"].iloc[0])), 1), cap))
    return sb, cb


def ar_fit(r: np.ndarray, pmax: int = 10) -> tuple[np.ndarray, np.ndarray]:
    """AR(p) по МНК с выбором p по AIC; возвращает коэффициенты и центрированные остатки."""
    x = np.asarray(r, np.float64) - np.mean(r)
    n = len(x)
    best = (np.inf, np.zeros(0), x[pmax:] - x[pmax:].mean())
    for p in range(pmax + 1):
        y = x[pmax:]
        if p == 0:
            coef = np.zeros(0)
            res = y
        else:
            design = np.column_stack([x[pmax - i : n - i] for i in range(1, p + 1)])
            coef, *_ = np.linalg.lstsq(design, y, rcond=None)
            res = y - design @ coef
        aic = len(y) * np.log(np.mean(res**2)) + 2 * p
        if aic < best[0]:
            best = (aic, coef, res - res.mean())
    return best[1], best[2]


def ar_whiten(x: np.ndarray, coefs: np.ndarray, history: np.ndarray, mean: float) -> np.ndarray:
    """Остатки AR-фильтра для ряда x; history – последние p значений перед x (по времени)."""
    p = len(coefs)
    full = np.concatenate([history[-p:] if p else history[:0], x]) - mean
    out = full[p:].copy()
    for i in range(1, p + 1):
        out -= coefs[i - 1] * full[p - i : len(full) - i]
    return out


def calibrate(
    ref: np.ndarray,
    scheme: str,
    h: int,
    b_count: int,
    seed: int,
    tol: float = 0.0,
    specs=DETECTORS,
    ell_mult: float = 1.0,
    period: int = 24,
    burn: int = 200,
) -> np.ndarray:
    """Бутстреп-максимумы скоров (B, D) для опоры ref."""
    r = np.asarray(ref, np.float64)
    kinds, params = spec_arrays(specs)
    out = np.empty((b_count, len(specs)))
    seed = int(seed % (2**31 - 1))
    if scheme == "iid":
        _boot_mbb(r, 1, h, b_count, tol, kinds, params, seed, out)
    elif scheme == "mbb":
        ell = max(1, round(block_lengths(r)[1] * ell_mult))
        _boot_mbb(r, ell, h, b_count, tol, kinds, params, seed, out)
    elif scheme == "sb":
        ell = max(1.0, block_lengths(r)[0] * ell_mult)
        _boot_sb(r, float(ell), h, b_count, tol, kinds, params, seed, out)
    elif scheme == "sieve":
        coefs, resid = ar_fit(r)
        _boot_sieve(coefs, resid, len(r), h, b_count, tol, burn, kinds, params, seed, out)
    elif scheme == "sieve_t":
        from scipy import stats

        coefs, resid = ar_fit(r)
        df, _, scale = stats.t.fit(resid, floc=0.0)
        df = float(min(max(df, 2.1), 200.0))
        _boot_sieve_t(coefs, df, float(scale), len(r), h, b_count, tol, burn, kinds, params, seed, out)
    elif scheme == "smbb":
        base = max(1, round(block_lengths(r)[1] * ell_mult))
        ell = period * max(1, math.ceil(base / period))
        _boot_smbb(r, ell, period, h, b_count, tol, kinds, params, seed, out)
    else:
        raise ValueError(scheme)
    return out


def _rank_array(values, name: str, ndim: int) -> np.ndarray:
    """Validate numeric arrays on the binary64 scale used by first_cross."""
    if np.ma.is_masked(values):
        raise ValueError(f"{name} must not contain masked values")
    array = np.asarray(values)
    if array.ndim != ndim or array.dtype.kind not in "fiu":
        raise ValueError(f"{name} must be a {ndim}-dimensional real array")
    if not np.all(array < np.inf):
        raise ValueError(f"{name} must contain only finite values or -inf for an empty period")
    with np.errstate(over="ignore", invalid="ignore"):
        numeric = array.astype(np.float64, copy=False)
        if (
            numeric is not array
            and array.dtype.itemsize >= numeric.dtype.itemsize
            and not np.array_equal(numeric.astype(array.dtype), array)
        ):
            raise ValueError(f"{name} must be exactly representable in binary64")
    return numeric


def pvalues_from_max(boot_max: np.ndarray, obs_max: np.ndarray) -> np.ndarray:
    """Compute one upper rank per detector; -inf denotes a complete empty period."""
    boot_max = _rank_array(boot_max, "boot_max", ndim=2)
    obs_max = _rank_array(obs_max, "obs_max", ndim=1)
    if boot_max.shape[1] != obs_max.size:
        raise ValueError("obs_max must contain one maximum per boot_max column")
    b = boot_max.shape[0]
    return (1.0 + (boot_max >= obs_max[None, :]).sum(axis=0)) / (b + 1.0)


def thresholds(boot_max: np.ndarray, levels) -> np.ndarray:
    """Return inclusive first_cross cutoffs equivalent to rank <= level."""
    boot_max = _rank_array(boot_max, "boot_max", ndim=2)
    levels = _rank_array(levels, "levels", ndim=1)
    if np.any((levels < 0) | (levels >= 1)):
        raise ValueError("levels must be in [0, 1)")
    b = boot_max.shape[0]
    ordered = np.sort(boot_max, axis=0)
    out = np.full((len(levels), boot_max.shape[1]), np.inf)
    with np.errstate(over="ignore"):
        for i, level in enumerate(levels):
            rank = _rank_at_level(float(level), b + 1)
            if rank:
                out[i] = np.nextafter(ordered[-rank], np.inf)
    return out
