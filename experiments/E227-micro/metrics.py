"""Path counts for the frozen E227 windows, indexed by observation position."""

import numpy as np
from scipy.special import betaincinv

HORIZON = 720
START = 257
STOP = 513
PULSE_STOP = 281
DEADLINE = 192


def _count(mask):
    return int(np.count_nonzero(mask))


def _clopper_pearson(successes, n):
    lower = float(betaincinv(successes, n - successes + 1, 0.025)) if successes else 0.0
    upper = float(betaincinv(successes + 1, n - successes, 0.975)) if successes < n else 1.0
    return [lower, upper]


def _window(hits, start, stop):
    window = hits[:, start - 1 : stop - 1]
    seen = window.any(axis=1)
    penalty = np.where(seen, window.argmax(axis=1) + 1, stop - start)
    return seen, float(penalty.mean())


def measure(spec: dict, hits: np.ndarray) -> dict:
    """Measure crossings or issues without inferring change localization or delivery time."""
    hits = np.asarray(hits)
    if hits.ndim != 2 or hits.shape[1] != HORIZON or hits.dtype != bool or len(hits) == 0:
        raise ValueError(f"hits must be a nonempty boolean matrix with {HORIZON} columns")
    affected = _count(hits.any(axis=1))
    result = {
        "n": len(hits),
        "any": affected,
        "first": None,
        "second": None,
        "both": None,
        "before": None,
        "post": None,
        "mean_penalty_first": None,
        "mean_penalty_second": None,
        "cp95": None,
    }

    kind = spec["kind"]
    if kind == "null":
        result["cp95"] = _clopper_pearson(affected, len(hits))
        return result
    start = spec.get("start", START)
    if not 1 <= start <= HORIZON:
        raise ValueError("onset must be within the horizon")
    result["before"] = _count(hits[:, : start - 1].any(axis=1))
    if kind == "spike":
        result["post"] = _count(hits[:, start - 1 :].any(axis=1))
        return result

    stop = spec.get("stop", PULSE_STOP if kind == "pulse" else STOP)
    if not start < stop or stop + DEADLINE > HORIZON + 1:
        raise ValueError("onset and return windows must be nonempty and within the horizon")
    first, first_penalty = _window(hits, start, min(start + DEADLINE, stop))
    second, second_penalty = _window(hits, stop, stop + DEADLINE)
    result.update(
        first=_count(first),
        second=_count(second),
        both=_count(first & second),
        mean_penalty_first=first_penalty,
        mean_penalty_second=second_penalty,
    )
    return result
