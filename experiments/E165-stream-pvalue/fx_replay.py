"""E165. Проверка на архиве и парные изменения радиуса прогнозного интервала."""

from pathlib import Path

import numpy as np
from fx_data import HISTORY, RANK, load_fx, misses
from river import drift
from stream import RULES, paths

METHODS = (*RULES, "ph_default", "ph_pending", "adwin", "adwin_pending")
INDICATORS = {"raw", "mean", "ph_default", "adwin"}
LENGTH, PREFIX, DEADLINE = 1024, 512, 192


def _narrowed(changes: np.ndarray) -> np.ndarray:
    # Половина прежнего радиуса. Сравнение эквивалентно удвоению только
    # текущего модуля. История всегда состоит из исходных наблюдений.
    past = np.lib.stride_tricks.sliding_window_view(changes[:-1], HISTORY, axis=0)
    current = 2 * changes[HISTORY:, :, None]
    out = np.empty(current.shape[:2], dtype=np.uint8)
    for start in range(0, len(out), 4096):
        block = slice(start, start + 4096)
        out[block] = np.count_nonzero(past[block] < current[block], axis=-1) >= RANK
    return out


def _contexts(y: np.ndarray) -> dict:
    previous = 2 * y[:-2] + y[1:-1]
    table = {}
    for x in range(4):
        selected = y[2:][previous == x]
        n, ones = len(selected), int(selected.sum())
        table[f"{x:02b}"] = {"n": n, "ones": ones, "rate": ones / n if n else None}
    return table


def _flags(detector, y: np.ndarray) -> np.ndarray:
    flags = np.empty_like(y)
    for t, bit in enumerate(y):
        detector.update(int(bit))
        flags[t] = detector.drift_detected
    return flags


def _scores(y: np.ndarray) -> dict:
    candidate = _flags(drift.PageHinkley(mode="up", threshold=8, delta=0.01), y)
    scores = dict(zip(RULES, paths(y, candidate), strict=True))
    for detector, raw, pending in (
        (drift.PageHinkley(), "ph_default", "ph_pending"),
        (drift.ADWIN(), "adwin", "adwin_pending"),
    ):
        flags = _flags(detector, y)
        scores[raw] = flags
        scores[pending] = paths(y, flags)[RULES.index("pending")]
    return scores


def _replay(bits: np.ndarray) -> dict:
    """Five local first hits and one fleet hit. Use 1-based positions, zero for none."""
    if bits.shape[1] != 5:
        raise ValueError("The protocol specifies five series")
    series = [_scores(np.ascontiguousarray(y)) for y in bits.T]
    first, crossings = {}, {}
    for method in METHODS:
        panel = np.stack([s[method] for s in series])
        threshold = 1 if method in INDICATORS else 100
        hits = np.vstack((panel >= threshold, panel.sum(axis=0) >= threshold))
        counts = hits.sum(axis=1)
        first[method] = np.where(counts, hits.argmax(axis=1) + 1, 0).tolist()
        crossings[method] = counts.tolist()
    return {"errors": bits.sum(axis=0).tolist(), "first": first, "crossings": crossings}


def calculate(folder: Path) -> dict:
    times, changes, names, meta = load_fx(folder)
    times = times[HISTORY:]
    bits = misses(changes)
    if len(bits) < LENGTH:
        raise ValueError("No complete episode")
    half = _narrowed(changes)
    if np.any(half < bits):
        raise AssertionError("Narrowing the radius cannot remove an error")

    continuous = {}
    for method, first in _replay(bits)["first"].items():
        dates = [str(times[t - 1]) if t else None for t in first]
        continuous[method] = {"local": dates[:-1], "global": dates[-1]}

    blocks = []
    for start in range(0, len(bits) - LENGTH + 1, LENGTH):
        end = start + LENGTH
        base = bits[start:end]
        block = {"start": str(times[start]), "end": str(times[end - 1]), "base": _replay(base)}
        for condition, k in (("one", 1), ("all", 5)):
            altered = base.copy()
            altered[PREFIX:, :k] = half[start + PREFIX : end, :k]
            replay = _replay(altered)
            for method in METHODS:
                before = np.asarray(block["base"]["first"][method])
                after = np.asarray(replay["first"][method])
                early = ((before > 0) & (before <= PREFIX)) | ((after > 0) & (after <= PREFIX))
                if np.any(before[early] != after[early]):
                    raise AssertionError("The intervention changed a decision before it started")
            block[condition] = replay
        blocks.append(block)
    return {
        "meta": meta,
        "names": names,
        "n_bits": len(bits),
        "first_time": str(times[0]),
        "last_time": str(times[-1]),
        "errors": bits.sum(axis=0).tolist(),
        "contexts": {pair: _contexts(y) for pair, y in zip(names, bits.T, strict=True)},
        "continuous": continuous,
        "blocks": blocks,
        "remainder": len(bits) % LENGTH,
    }


def summarize(result: dict) -> list[dict]:
    """Paired episode counts. An early first hit prevents a timely hit."""
    rows = []
    blocks = result["blocks"]
    for method in METHODS:
        for scope, index in (("local", 0), ("global", -1)):
            for condition in ("base", "one", "all"):
                hit = np.asarray([block[condition]["first"][method][index] for block in blocks])
                delay = hit - PREFIX
                timely = (delay >= 1) & (delay <= DEADLINE)
                if condition == "base":
                    reference = timely
                rows.append(
                    {
                        "method": method,
                        "scope": scope,
                        "condition": condition,
                        "n": len(blocks),
                        "alarms": int((hit > 0).sum()),
                        "early": int(((hit > 0) & (hit <= PREFIX)).sum()),
                        "timely": int(timely.sum()),
                        "added": int((timely & ~reference).sum()),
                        "lost": int((reference & ~timely).sum()),
                        "late": int((delay > DEADLINE).sum()),
                        "none": int((hit == 0).sum()),
                        "median_delay": float(np.median(delay[timely])) if timely.any() else None,
                        "capped_delay": float(np.where(timely, delay, DEADLINE).mean()),
                    }
                )
    return rows
