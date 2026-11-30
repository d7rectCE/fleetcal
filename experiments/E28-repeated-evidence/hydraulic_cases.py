"""Exact held-out roles from measured 60-second interventions."""

import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from repeat_rule import replay

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "E05J-real-score-transfer"))
from hydraulic_cycles import H, load, trajectories

SEEDS = (202611222801, 202611222802)
SCORES = {"PS1": 1, "FS1": 1, "TS1": 0, "VS1": 2, "EPS1": 1}
CASES = {"normal": (), "pressure": (0,), "pressure_temperature": (0, 2), "whole": tuple(range(5))}
LEVELS = (0.05, 0.1, 0.2)


def standardized_paths(data, train, scale):
    values = np.stack([trajectories(data[name], train)[:, :, index] for name, index in SCORES.items()], axis=1)
    peaks = values[0].max(axis=-1)[:, scale]
    med = np.median(peaks, axis=1)
    upper = np.quantile(peaks, 0.90, axis=1)
    spread = np.maximum(upper - med, np.maximum(np.abs(med) * 0.1, 1e-12))
    return ((values - med[:, None, None]) / spread[:, None, None]).transpose(0, 2, 3, 1)


def reference_peak(normal, members, parts):
    return normal[members].reshape(len(members), parts, H // parts, len(SCORES)).max(axis=(2, 3))


def role_rows(seed, draw, role, paths, references):
    experimental = np.repeat(paths[0, role][None], len(CASES), axis=0)
    for case, local in enumerate(CASES.values()):
        if local:
            indices = list(local)
            experimental[case][:, indices] = paths[1, role][:, indices]
    for parts, bank in references.items():
        observed = experimental.reshape(len(CASES), parts, H // parts, len(SCORES))
        for order in (1,) if parts == 1 else (1, 2, 3):
            for level in LEVELS:
                methods = (True, False) if order == 2 else (True,)
                for address in methods:
                    outcome = replay(observed, bank, order, level, address=address)
                    for i, (case, changed) in enumerate(CASES.items()):
                        alarm = outcome.hour[i] > 0
                        sensor = int(outcome.selected[i])
                        true = bool(alarm and sensor in changed) if address else None
                        false = bool(alarm and not true) if address or not changed else None
                        yield {
                            "seed": seed,
                            "draw": draw,
                            "role": role,
                            "case": case,
                            "parts": parts,
                            "confirmations": order,
                            "level": level,
                            "address": address,
                            "available": bool(outcome.available[i]),
                            "hour": int(outcome.hour[i]),
                            "selected": list(SCORES)[sensor] if sensor >= 0 else None,
                            "alarm": bool(alarm),
                            "true_assignment": true,
                            "false_alert": false,
                            "tail": outcome.tail[i],
                        }


def run_hydraulic(smoke):
    start = perf_counter()
    data = load()
    timing = {"load_s": perf_counter() - start, "paths_s": 0.0, "decisions_s": 0.0}
    output = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        for draw in range(2 if smoke else 32):
            permutation = rng.permutation(48)
            train, scale, roles = np.split(permutation, [4, 8])
            start = perf_counter()
            paths = standardized_paths(data, train, scale)
            timing["paths_s"] += perf_counter() - start
            start = perf_counter()
            peak = {parts: reference_peak(paths[0], roles, parts) for parts in (1, 3)}
            for i, role in enumerate(roles):
                references = {parts: np.sort(np.delete(maxima, i, axis=0).T, axis=1) for parts, maxima in peak.items()}
                output.extend(role_rows(seed, draw, int(role), paths, references))
            timing["decisions_s"] += perf_counter() - start
    counts = pd.DataFrame(output).dropna(subset="false_alert")
    keys = ["seed", "draw", "case", "parts", "confirmations", "level", "address"]
    check = counts.groupby(keys).false_alert.mean().reset_index()
    if (check.false_alert > check.level + 1e-14).any():
        raise AssertionError("false alert budget failed over a complete set of held-out roles")
    print(f"ZeMA: {len(output)} measured role decisions", flush=True)
    return output, timing
