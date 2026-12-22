"""Input classifier and flag replay. The scoring path has no access to scenario markers."""

import hashlib
from collections import defaultdict

import numpy as np
from scipy.spatial import cKDTree

from fleetcal.native import _river_detector, flag_score

WARM = 2048
H = 720
HISTORY = 19
DETECTORS = ("adwin", "ddm", "ph")
POLICIES = ("severity", "recent32", "binary")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def mistakes(data):
    classes = np.array([2, 3, 4, 5, 11, 12])
    check(data.ndim == 2 and data.shape[1] == 34 and np.isfinite(data).all(), "input shape or missing entry")
    labels = classes.searchsorted(data[:, -1])
    check((labels < len(classes)).all() and np.array_equal(classes[labels], data[:, -1]), "unknown class")
    x = data[:, :-1]
    sigma = x[:WARM].std(axis=0)
    x = (x - x[:WARM].mean(axis=0)) / np.where(sigma > 0, sigma, 1)
    model = cKDTree(x[:WARM])
    train = np.eye(len(classes))[labels[:WARM]]
    pred = []
    for start in range(WARM, len(x), 128):
        _, idx = model.query(x[start : start + 128], k=5, workers=1)
        pred.extend(train[idx].sum(axis=1).argmax(axis=1).tolist())
    return (np.asarray(pred) != labels[WARM:]).astype(np.uint8)


def native(bits):
    flags = defaultdict(list)
    for name in DETECTORS:
        detector = _river_detector(name)
        for t, bit in enumerate(bits):
            detector.update(bit)
            if detector.drift_detected:
                flags[t].append(name)
    return dict(sorted(flags.items()))


def scan(bits):
    """Emit every native flag, with one hypothetical issue per policy per period."""
    events = []
    periods = []
    bank = {p: [] for p in POLICIES}
    path = bits.tolist()
    for start in range(0, len(path), H):
        period = path[start : start + H]
        marks = native(period)
        maxima = dict.fromkeys(POLICIES, None)
        issued = {}
        b = len(bank["severity"])
        for t, names in marks.items():
            scores = {
                "severity": flag_score(period[: t + 1]),
                "recent32": sum(period[t - 31 : t + 1]) / 32 if t >= 31 else 0.0,
                "binary": 1.0,
            }
            evidence = {}
            for policy, score in scores.items():
                previous = maxima[policy]
                maxima[policy] = score if previous is None else max(score, previous)
                numerator = 1 + sum(value is not None and value >= score for value in bank[policy])
                passing = 20 * numerator <= b + 1
                issue = passing and policy not in issued
                if b < HISTORY:
                    reason = "insufficient_history"
                elif not passing:
                    reason = "rank"
                elif not issue:
                    reason = "already_issued"
                else:
                    reason = "first_crossing"
                    issued[policy] = WARM + start + t
                evidence[policy] = {
                    "score": score,
                    "rank": [numerator, b + 1],
                    "p_value": None,
                    "would_issue": issue,
                    "reason": reason,
                }
            events.append(
                {
                    "index": WARM + start + t,
                    "period": start // H + 1,
                    "tick": t + 1,
                    "detectors": names,
                    "bank_periods": b,
                    "evidence": evidence,
                }
            )
        periods.append(
            {
                "period": start // H + 1,
                "start": WARM + start,
                "end_exclusive": WARM + start + len(period),
                "complete": len(period) == H,
                "bank_periods": b,
                "maxima": maxima,
                "first_crossing": issued,
            }
        )
        if len(period) == H and b < HISTORY:
            for policy, value in maxima.items():
                bank[policy].append(value)
    continuous = [{"index": WARM + t, "detectors": names} for t, names in native(path).items()]
    return {
        "periods": periods,
        "events": events,
        "continuous": continuous,
        "mistakes_sha256": hashlib.sha256(bits.tobytes()).hexdigest(),
    }
