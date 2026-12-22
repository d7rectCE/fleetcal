"""E166. Проверка после флагов PH и ADWIN на тех же входах и эпизодах, что в E165."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from confirm import trace
from fx_data import HISTORY, load_fx, misses
from fx_replay import DEADLINE, LENGTH, PREFIX, _flags, _narrowed
from river import drift

REFERENCE = Path(__file__).resolve().parents[1] / "E165-stream-pvalue" / "results" / "archive.json"
BRANCHES = {"raw": "confirm", "adwin": "adwin_confirm"}
METHODS = ("raw", "confirm", "adwin", "adwin_confirm")
CONDITIONS = ("base", "one", "all")


def _interval(pair, times, y, flags, starts, scores, t):
    """Reconstruct every eligible weight at the chosen time from counts, not from trace."""
    if not t:
        return None
    eligible = np.flatnonzero(flags[: t - 1]) + 1
    s = int(starts[t - 1])
    score = float(scores[t - 1])
    if not len(eligible):
        if s or score:
            raise AssertionError("Confirmation without a previous flag")
        return None
    if not 0 < s < t or not flags[s - 1]:
        raise AssertionError("Winner must be a flag strictly before the decision")
    j = int(np.searchsorted(eligible, s)) + 1
    # 1-based flag s and decision t. The evidence uses y[s:t] in Python.
    prefix = np.cumsum(y[:t], dtype=np.int64)
    ones = prefix[-1] - prefix[eligible - 1]
    log_e = ones * math.log(0.40 / 0.15) + (t - eligible - ones) * math.log(0.60 / 0.85)
    log_e -= (0.40 - 0.15) / (0.15 * 0.85) * 0.30
    number = np.arange(1, len(eligible) + 1, dtype=np.float64)
    weighted = log_e - np.log(number * (number + 1))
    if not math.isclose(weighted[j - 1], max(weighted), abs_tol=1e-9):
        raise AssertionError("Winning flag does not maximize the direct weighted product")
    if not math.isclose(score, math.exp(weighted[j - 1]), rel_tol=1e-9, abs_tol=1e-300):
        raise AssertionError("Incorrect evidence at the first decision")
    return {
        "pair": pair,
        "j": j,
        "s": s,
        "t": t,
        "flag_time": str(times[s - 1]),
        "start_time": str(times[s]),
        "decision_time": str(times[t - 1]),
        "n": t - s,
        "errors": int(ones[j - 1]),
        "p_flag": math.exp(-max(0.0, log_e[j - 1])),
        "score": score,
        "p_local": 1 / max(1.0, score),
    }


def _replay(bits, times=None, names=None):
    first, crossings, claims = {}, {}, {}
    series = np.ascontiguousarray(bits.T)
    for raw, method in BRANCHES.items():
        detector = drift.ADWIN if raw == "adwin" else lambda: drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        flags = np.stack([_flags(detector(), y) for y in series])
        traced = [trace(y, f) for y, f in zip(series, flags, strict=True)]
        scores = np.stack([scores for scores, _ in traced])
        for rule, panel, threshold in ((raw, flags, 1), (method, scores, 100)):
            hits = np.vstack((panel >= threshold, panel.sum(axis=0) >= threshold))
            counts = hits.sum(axis=1)
            first[rule] = np.where(counts, hits.argmax(axis=1) + 1, 0).tolist()
            crossings[rule] = counts.tolist()
        if times is not None:
            local, together = [], []
            t = first[method][-1]
            for i, pair in enumerate(names):
                args = (pair, times, series[i], flags[i], traced[i][1], scores[i])
                local.append(_interval(*args, first[method][i]))
                together.append(_interval(*args, t))
            claims[method] = {"local": local, "global": None}
            if t:
                claims[method]["global"] = {
                    "t": t,
                    "decision_time": str(times[t - 1]),
                    "p": float(1 / scores[:, t - 1].mean()),
                    "intervals": together,
                }
    return {"errors": bits.sum(axis=0).tolist(), "first": first, "crossings": crossings}, claims


def _compare(result, prior):
    for key in ("meta", "names", "n_bits", "first_time", "last_time", "errors", "remainder"):
        if result[key] != prior[key]:
            raise AssertionError(f"Different E165 coverage or input: {key}")
    for raw in BRANCHES:
        if result["continuous"][raw] != prior["continuous"][raw]:
            raise AssertionError(f"Different E165 continuous first dates: {raw}")
    for block, old in zip(result["blocks"], prior["blocks"], strict=True):
        if (block["start"], block["end"]) != (old["start"], old["end"]):
            raise AssertionError("Different E165 block boundaries")
        for condition in CONDITIONS:
            current, baseline = block[condition], old[condition]
            if current["errors"] != baseline["errors"]:
                raise AssertionError("Different E165 error counts")
            for raw in BRANCHES:
                for key in ("first", "crossings"):
                    if current[key][raw] != baseline[key][raw]:
                        raise AssertionError(f"Different E165 {key} for {raw} at {block['start']} in {condition}")


def calculate(folder: Path) -> dict:
    reference = REFERENCE.read_bytes()
    times, changes, names, meta = load_fx(folder)
    times = times[HISTORY:]
    bits, half = misses(changes), _narrowed(changes)
    if len(names) != 5 or len(bits) < LENGTH or np.any(half < bits):
        raise AssertionError("Unexpected panel size or invalid intervention")
    full, claims = _replay(bits, times, names)
    continuous = {}
    for method, first in full["first"].items():
        dates = [str(times[t - 1]) if t else None for t in first]
        continuous[method] = {"local": dates[:-1], "global": dates[-1]}

    blocks = []
    for start in range(0, len(bits) - LENGTH + 1, LENGTH):
        end = start + LENGTH
        block = {"start": str(times[start]), "end": str(times[end - 1])}
        for condition, k in zip(CONDITIONS, (0, 1, 5), strict=True):
            scenario = bits[start:end].copy()
            scenario[PREFIX:, :k] = half[start + PREFIX : end, :k]
            block[condition], _ = _replay(scenario)
            for method in METHODS:
                before = np.asarray(block["base"]["first"][method])
                after = np.asarray(block[condition]["first"][method])
                if not np.array_equal(np.where(before <= PREFIX, before, 0), np.where(after <= PREFIX, after, 0)):
                    raise AssertionError("A future intervention changed a prior decision")
        blocks.append(block)
    result = {
        "meta": meta,
        "names": names,
        "n_bits": len(bits),
        "first_time": str(times[0]),
        "last_time": str(times[-1]),
        "errors": full["errors"],
        "continuous": continuous,
        "crossings": full["crossings"],
        "claims": claims,
        "blocks": blocks,
        "remainder": len(bits) % LENGTH,
    }
    _compare(result, json.loads(reference))
    result["verified_e165_sha256"] = hashlib.sha256(reference).hexdigest()
    return result


def summarize(result: dict) -> list[dict]:
    """E165-compatible rows. Count added and lost timely hits on the same episodes."""
    rows = []
    for method in METHODS:
        for scope, i in (("local", 0), ("global", -1)):
            hits = np.asarray([[b[c]["first"][method][i] for b in result["blocks"]] for c in CONDITIONS])
            timely = (hits > PREFIX) & (hits <= PREFIX + DEADLINE)
            for condition, hit, ok in zip(CONDITIONS, hits, timely, strict=True):
                delay = hit - PREFIX
                rows.append(
                    {
                        "method": method,
                        "scope": scope,
                        "condition": condition,
                        "n": len(hit),
                        "alarms": int((hit > 0).sum()),
                        "early": int(((hit > 0) & (hit <= PREFIX)).sum()),
                        "timely": int(ok.sum()),
                        "added": int((ok & ~timely[0]).sum()),
                        "lost": int((timely[0] & ~ok).sum()),
                        "late": int((delay > DEADLINE).sum()),
                        "none": int((hit == 0).sum()),
                        "median_delay": float(np.median(delay[ok])) if ok.any() else None,
                        "capped_delay": float(np.where(ok, delay, DEADLINE).mean()),
                    }
                )
    return rows
