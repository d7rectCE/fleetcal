"""Measured times, model and source-defined events for the UCI 322 audit."""

from itertools import islice

import numpy as np
from scipy.spatial import cKDTree

FIT = 360000
SIZE = 2048
EVERY = 10


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(source, fit=FIT):
    header = source.readline().decode("utf-8-sig").strip()
    check("time" in header.lower(), "time header missing")
    train = np.linspace(0, fit - 1, SIZE, dtype=int)
    check(len(set(train)) == SIZE, "insufficient training prefix")
    pieces = []
    fit_rows = []
    switches = []
    start = ties = 0
    previous = None
    while True:
        batch = list(islice(source, 100000))
        if not batch:
            break
        a = np.loadtxt(batch, dtype=float, ndmin=2)
        check(a.shape == (len(batch), 19) and np.isfinite(a).all(), "invalid UCI rows")
        stop = start + len(a)
        time_diff = np.diff(a[:, 0], prepend=previous[0] if previous is not None else -np.inf)
        check((time_diff >= 0).all(), "time regression")
        ties += int((time_diff == 0).sum())
        before = previous[2] > 0 if previous is not None else a[0, 2] > 0
        raw = np.flatnonzero(np.diff(a[:, 2] > 0, prepend=before)) + start
        switches.extend(raw[raw >= fit].tolist())
        indices = train[(train >= start) & (train < stop)] - start
        if len(indices):
            fit_rows.append(a[indices])
        first = max(fit + EVERY - 1, start + (EVERY - 1 - (start - fit)) % EVERY)
        if first < stop:
            pieces.append(a[first - start :: EVERY].copy())
        previous = a[-1].copy()
        start = stop
    train = np.concatenate(fit_rows)
    test = np.concatenate(pieces)
    check(len(train) == SIZE and len(test) == (start - fit) // EVERY, "incorrect row grid")
    check(np.all(np.diff(test[:, 0]) >= 0), "time reversal on selected grid")
    meta = {
        "raw_rows": start,
        "ties": ties,
        "raw_tail": (start - fit) % EVERY,
        "first_selected_time": float(test[0, 0]),
        "last_selected_time": float(test[-1, 0]),
        "train_end": float(train[-1, 0]),
        "test_rows": len(test),
        "selected_gap_seconds_min_median_max": np.quantile(np.diff(test[:, 0]), [0, 0.5, 1]).tolist(),
    }
    return train, test, np.asarray(switches, dtype=int), meta


def classify(train, test):
    x = train[:, 3:]
    mean = x.mean(axis=0)
    sigma = x.std(axis=0)
    sd = np.where(sigma > 0, sigma, 1)
    y = train[:, 2] > 0
    tree = cKDTree((x - mean) / sd)
    out = []
    for start in range(0, len(test), 4096):
        z = (test[start : start + 4096, 3:] - mean) / sd
        _, ids = tree.query(z, k=5, workers=1)
        out.append(y[ids].sum(axis=1) >= 3)
    pred = np.concatenate(out)
    return (pred != (test[:, 2] > 0)).astype(np.uint8)


def anchors(train, test, raw, fit=FIT):
    states = np.vstack((train[-1, 1:3], test[:, 1:3]))
    target = np.flatnonzero(np.diff(states[:, 1] > 0))
    any_setpoint = np.flatnonzero((np.diff(states, axis=0) != 0).any(axis=1))
    # A visible transition is associated with the last raw transition before the sampled endpoint.
    sampled = fit + EVERY * target + EVERY - 1
    positions = raw.searchsorted(sampled, side="right") - 1
    check((positions >= 0).all(), "no matching raw transition")
    offsets = sampled - raw[positions]
    check((offsets < EVERY).all() and (offsets >= 0).all(), "transition timing")
    return (
        target,
        any_setpoint,
        {
            "raw": len(raw),
            "observed": len(target),
            "skipped": len(raw) - len(target),
            "offset_in_raw_samples": offsets.tolist(),
        },
    )
