"""Pre-period hour selection by paired daily wins, with a fallback to full history."""

import math

import numpy as np

from .error_transform import _context

MODES = ("full", "hour", "near1", "near3", "years", "season", "season_hour")
CENTERS = np.array([14, 45, 73, 104, 134, 165, 195, 226, 257, 287, 318, 348])


def choose(daily, labels):
    """daily[day, hour, model] contains mean Brier or all NaNs for no coverage."""
    a = np.asarray(daily, float)
    if a.shape != (60, 24, len(labels)) or tuple(labels) not in (MODES[:4], MODES):
        raise ValueError("expected 60 days, 24 hours and the registered candidates")
    if np.isinf(a).any() or np.any(np.isnan(a) != np.isnan(a[:, :, :1])) or np.any((a < 0) | (a > 1)):
        raise ValueError("all candidates must use the same observed Brier cells")
    out = []
    for h in range(24):
        x = a[:, h, :]
        x = x[np.isfinite(x[:, 0])]
        means = x.mean(axis=0).tolist() if len(x) else [None] * len(labels)
        rows = {}
        best = 0
        for j, key in enumerate(labels[1:], 1):
            delta = x[:, 0] - x[:, j]
            wins = int((delta > 0).sum())
            losses = int((delta < 0).sum())
            score = wins * math.log(1.5) + losses * math.log(0.5)
            passed = len(x) >= 45 and score >= math.log(5760) and means[j] < means[0]
            rows[key] = {"wins": wins, "losses": losses, "log_e": score, "pass": bool(passed)}
            if passed and means[j] < means[best]:
                best = j
        out.append(
            {
                "hour": h,
                "days": len(x),
                "scores": dict(zip(labels, means, strict=True)),
                "tests": rows,
                "selected": labels[best],
            }
        )
    return out


def _fit(count):
    # (..., 54 contexts, 2 outcomes)
    ones = count[..., 1]
    n = count.sum(axis=-1)
    avg = (ones.sum(axis=-1) + 0.5) / (n.sum(axis=-1) + 1)

    def by_previous(x):
        return x.reshape(*x.shape[:-1], 3, 18).sum(axis=-1)

    local = (by_previous(ones) + 20 * avg[..., None]) / (by_previous(n) + 20)
    return (ones + 20 * local.repeat(18, axis=-1)) / (n + 20)


def _cyclic(x, k):
    return sum(np.roll(x, h, axis=0) for h in range(-k, k + 1))


def _counts(bits, ext, hours, day=None):
    if not np.any(bits >= 0):
        raise ValueError("empty training row")
    key = _context(bits, ext, "full")[1] + 54 * hours.astype(np.int32)
    if day is not None:
        key = key + 54 * 24 * day.astype(np.int32)
    keep = bits >= 0
    size = (24, 54, 2) if day is None else (365, 24, 54, 2)
    return np.bincount((2 * key + bits)[keep], minlength=math.prod(size)).reshape(size)


def fit_tables(bits, ext, hours, annual=None):
    """Fit one address. Optional annual tuple is (bits, external, hour, day0)."""
    c = _counts(bits, ext, hours)
    # Dictionaries store [month, hour, context], with singleton broadcast axes.
    tables = {
        "full": _fit(c.sum(axis=0))[None, None, :],
        "hour": _fit(c)[None, :, :],
        "near1": _fit(_cyclic(c, 1))[None, :, :],
        "near3": _fit(_cyclic(c, 3))[None, :, :],
    }
    if annual is not None:
        days = _counts(*annual)
        tables["years"] = _fit(days.sum(axis=(0, 1)))[None, None, :]
        windows = np.array([days[(d + np.arange(-45, 46)) % 365].sum(axis=0) for d in CENTERS])
        tables["season"] = _fit(windows.sum(axis=1))[:, None, :]
        tables["season_hour"] = np.stack([_fit(_cyclic(w, 1)) for w in windows])
    return tables


def predict(table, x, ext, month, hour, history):
    key = _context(x, ext, "full", history)[1]
    return table[month % len(table), hour % table.shape[1], key]


def freeze(tables, decisions):
    """Build the immutable lookup [zero-based month, hour, context] for replay."""
    if len(decisions) != 24 or any(t["hour"] != i for i, t in enumerate(decisions)):
        raise ValueError("one decision per clock hour in order")
    result = np.empty((12, 24, 54))
    for h, t in enumerate(decisions):
        table = tables[t["selected"]]
        result[:, h] = table[:, h % table.shape[1]]
    result.setflags(write=False)
    return result
