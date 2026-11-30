"""Replay dated gas-sensor assays with matched and counterfactual commands."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd
import scipy
from scipy.spatial import ConvexHull
from scipy.stats import binomtest

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "input" / "gas-flow.zip"
SHA256 = "7b062960dbef1a9e8aefc62bc7dbac09bdadb8cbb40793cf2b8e122da1862f90"
H = 300
CHANNELS = 16
SCHEDULE = np.arange(5, H + 1, 5)
LEVELS = (0.05, 0.10, 0.20)
SEEDS = (401071, 401072)
CASES = ("matched", "near", "far")
POLICIES = (
    ("phase_all", "phase", "all"),
    ("ridge_all", "ridge", "all"),
    ("phase_support", "phase", "support"),
    ("ridge_support", "ridge", "support"),
    ("ridge_class", "ridge", "class"),
)
METADATA = ("batch", "ace_conc", "eth_conc", "gas", "lab", "col")


def load():
    """Validate roles against both published tables and aggregate only the raw stream."""
    with ARCHIVE.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError("Unexpected checksum for the official archive")
    fields = ("sensor", "sample", "exp", *METADATA)
    reading_fields = [f"dR_t{i}" for i in range(1, H * 25 + 1)]
    with ZipFile(ARCHIVE) as archive:
        with io.TextIOWrapper(archive.open("features.csv"), encoding="utf8") as stream:
            descriptions = list(csv.DictReader(stream))
        metadata = {int(row["exp"]): tuple(row[key] for key in METADATA) for row in descriptions}
        experiments = sorted(metadata)
        if len(descriptions) != 58 or len(metadata) != 58:
            raise ValueError("Expected 58 distinct assays")
        positions = {experiment: i for i, experiment in enumerate(experiments)}
        values = np.empty((58, CHANNELS, H))
        seen = set()
        samples = {}
        with (
            archive.open("rawdata.csv.gz") as compressed,
            gzip.GzipFile(fileobj=compressed) as uncompressed,
            io.TextIOWrapper(uncompressed, encoding="utf8") as stream,
        ):
            rows = csv.reader(stream)
            if next(rows) != [*fields, *reading_fields]:
                raise ValueError("Unexpected raw table header")
            for row in rows:
                sensor, sample, experiment = map(int, row[:3])
                key = (experiment, sensor)
                if key in seen or not 1 <= sensor <= CHANNELS:
                    raise ValueError(f"Repeated or invalid channel {key}")
                if tuple(row[3 : len(fields)]) != metadata[experiment]:
                    raise ValueError(f"Two tables disagree for {experiment}")
                if samples.setdefault(experiment, sample) != sample:
                    raise ValueError(f"Unexpected sample identifier for {experiment}")
                raw = np.asarray(row[len(fields) :], dtype=float)
                if raw.size != H * 25 or not np.isfinite(raw).all():
                    raise ValueError(f"Incomplete trajectory {key}")
                values[positions[experiment], sensor - 1] = raw.reshape(H, 25).mean(axis=-1)
                seen.add(key)
    if len(seen) != len(experiments) * CHANNELS or sorted(samples.values()) != list(range(1, 59)):
        raise ValueError("Incomplete panel or sample identifiers")
    labels = np.array([[float(x) for x in metadata[experiment][1:3]] for experiment in experiments])
    batches = np.array([metadata[experiment][0] for experiment in experiments])
    return np.array(experiments), batches, labels, values


def splits(batches, smoke):
    days = np.array([int(batch.split("-")[1]) for batch in batches])
    fit, bank, test = (np.flatnonzero(mask) for mask in (days == 1, days == 2, days >= 3))
    if (fit.size, bank.size, test.size) != (19, 20, 19):
        raise ValueError("Temporal split disagrees with the protocol")
    yield "forward", fit, bank, test
    if not smoke:
        for seed in SEEDS:
            permutation = np.random.default_rng(seed).permutation(batches.size)
            fit, held = (np.sort(part) for part in (permutation[:19], permutation[19:]))
            yield f"random_{seed}", fit, held, held


def declared_labels(labels, fit):
    options = np.unique(labels[fit], axis=0)
    # Published concentrations are in tenths, so ties can be resolved exactly.
    difference = np.rint(10 * (labels[:, None] - options)).astype(int)
    distance = np.abs(difference).sum(axis=-1)
    distinct = distance > 0
    near = options[np.where(distinct, distance, np.inf).argmin(axis=-1)]
    far = options[np.where(distinct, distance, -np.inf).argmax(axis=-1)]
    return np.stack((labels, near, far))


def inside_hull(commands, train_labels):
    eq = ConvexHull(np.unique(train_labels, axis=0)).equations
    return (commands @ eq[:, :2].T + eq[:, 2] <= 1e-10).all(axis=-1)


def design(labels):
    return np.stack((np.ones(labels.shape[:-1]), labels[..., 0], labels[..., 1], labels.prod(axis=-1)), axis=-1)


def fit_norm(values, labels, fit, family):
    if family == "phase":
        coefficient = np.median(values[fit], axis=0)

        def predict(commands):
            return coefficient

    else:
        x = design(labels[fit])
        coefficient = np.linalg.solve(
            x.T @ x + np.diag([0.0, 0.05, 0.05, 0.05]), x.T @ values[fit].reshape(fit.size, -1)
        ).reshape(4, CHANNELS, H)

        def predict(commands):
            return np.einsum("...k,kst->...st", design(commands), coefficient)

    residual = values[fit] - predict(labels[fit])
    deviation = 1.4826 * np.median(np.abs(residual - np.median(residual, axis=0)), axis=0)
    floor = np.maximum(0.1 * np.median(deviation, axis=-1, keepdims=True), 1e-8)
    scale = np.maximum(deviation, floor)
    center = (np.abs(residual) / scale).mean(axis=0)
    return predict, scale, center


def cusum_path(absolute, center):
    # Reflection of a cumulative sum at its running minimum, including a zero start.
    total = np.cumsum(absolute - center - 0.25, axis=-1)
    reflected = total - np.minimum(0.0, np.minimum.accumulate(total, axis=-1))
    return reflected[..., 4::5]


def calc_scores(absolute, center):
    return {"cusum": cusum_path(absolute, center), "mean5": absolute.reshape(*absolute.shape[:-1], -1, 5).mean(axis=-1)}


def evaluate_family(values, labels, commands, fit, family, timed_case):
    started = perf_counter()
    predict, scale, center = fit_norm(values, labels, fit, family)
    training_seconds = perf_counter() - started
    absolute = np.broadcast_to(np.abs(values - predict(commands)) / scale, (*commands.shape[:2], CHANNELS, H))
    scores = calc_scores(absolute, center)
    norms = {
        name: np.maximum(np.quantile(path[0, fit].max(axis=-1), 0.90, axis=0), 1e-8) for name, path in scores.items()
    }
    groups = {name: (path / norms[name][:, None]).max(axis=-2) for name, path in scores.items()}
    # Same single-panel workload for the two detectors, with input already aggregated.
    timings = {"fit_s": training_seconds}
    for name in scores:
        started = perf_counter()
        for _ in range(300):
            normal = np.abs(values[timed_case] - predict(labels[timed_case])) / scale
            if name == "cusum":
                path = cusum_path(normal, center)
            else:
                path = normal.reshape(CHANNELS, -1, 5).mean(axis=-1)
            (path / norms[name][:, None]).max(axis=-2)
        timings[f"{name}_us_per_panel"] = 1e6 * (perf_counter() - started) / 300
    native = absolute[..., 4::5].max(axis=-2)
    return scores, groups, native, timings


def first_flag(path, threshold):
    positions = np.flatnonzero(path > threshold)
    return int(SCHEDULE[positions[0]]) if positions.size else None


def rank_rows(path, bank, levels, scope, unit):
    peak = float(path.max())
    supported = bank is not None
    count = len(bank) if supported else 0
    tail = empirical_tail(bank, peak) if count else None
    for level in levels:
        cutoff = strict_threshold(bank, level) if count else np.inf
        at = first_flag(path, cutoff)
        if (at is not None) != (tail is not None and tail <= level):
            raise AssertionError("Rank and crossing disagree")
        if not supported:
            status = "unsupported_regime"
        elif not count:
            status = "insufficient_reference"
        elif not np.isfinite(cutoff):
            status = "unreachable_threshold"
        else:
            status = "alarm" if at is not None else "no_alarm"
        yield {
            "scope": scope,
            "unit": unit,
            "level": level,
            "bank": count,
            "minimum_tail": 1 / (count + 1) if count else None,
            "p": tail,
            "peak": peak,
            "threshold": cutoff if np.isfinite(cutoff) else None,
            "available": bool(np.isfinite(cutoff)),
            "status": status,
            "alarm_at": at,
        }


def select_bank(candidates, index, case, mode, labels, commands, support):
    members = candidates[candidates != index]
    if mode == "all":
        return members
    if not support[case, index]:
        return None
    members = members[support[0, members]]
    if mode == "class":
        members = members[(labels[members] == commands[case, index]).all(axis=-1)]
    return members


def replay_split(name, fit, candidates, tests, experiments, labels, data, smoke):
    commands = declared_labels(labels, fit)
    support = inside_hull(commands, labels[fit])
    if smoke:
        tests = np.array([tests[support[0, tests]][0], tests[~support[0, tests]][0]])
    families = {family: evaluate_family(data, labels, commands, fit, family, tests[0]) for family in ("phase", "ridge")}
    policies = [policy for policy in POLICIES if not smoke or policy[0] in ("phase_all", "ridge_all", "ridge_support")]
    decisions = []
    audit = []
    for policy, family, mode in policies:
        scores, groups, _, _ = families[family]
        for index in tests:
            for case, state in enumerate(CASES):
                members = select_bank(candidates, index, case, mode, labels, commands, support)
                common = {"split": name, "exp": experiments[index], "case": state, "policy": policy}
                audit.append(
                    {
                        **common,
                        "actual_ace": labels[index, 0],
                        "actual_eth": labels[index, 1],
                        "declared_ace": commands[case, index, 0],
                        "declared_eth": commands[case, index, 1],
                        "in_hull": support[case, index],
                        "members": "" if members is None else " ".join(map(str, experiments[members])),
                    }
                )
                for detector in ("cusum",) if smoke else scores:
                    group = groups[detector]
                    bank = None if members is None else np.sort(group[0, members].max(axis=-1)).tolist()
                    for row in rank_rows(group[case, index], bank, LEVELS, "group", "array"):
                        decisions.append({**common, "detector": detector, **row})
                    paths = scores[detector]
                    for sensor in range(CHANNELS):
                        channel = paths[:, :, sensor]
                        bank = None if members is None else np.sort(channel[0, members].max(axis=-1)).tolist()
                        for row in rank_rows(channel[case, index], bank, (0.05, 0.05 / CHANNELS), "local", sensor + 1):
                            decisions.append({**common, "detector": detector, **row})
    native_rows = []
    for family, (_, _, native, _) in families.items():
        for index in tests:
            for case, state in enumerate(CASES):
                at = first_flag(native[case, index], 3)
                native_rows.append(
                    {"split": name, "family": family, "exp": experiments[index], "case": state, "alarm_at": at}
                )
    return (
        decisions,
        audit,
        native_rows,
        {
            "fit": experiments[fit].tolist(),
            "bank_candidates": experiments[candidates].tolist(),
            "tests": experiments[tests].tolist(),
            "timing": {family: result[3] for family, result in families.items()},
        },
    )


def summarize(decisions):
    grouped = decisions[decisions.scope == "group"].groupby(["split", "policy", "detector", "level", "case"])
    rows = []
    for keys, block in grouped:
        split, policy, detector, q, case = keys
        n = int(block.available.sum())
        flags = int(block.alarm_at.notna().sum())
        ci = binomtest(flags, n).proportion_ci() if n and case == "matched" else (None, None)
        upper = binomtest(flags, n, alternative="less").proportion_ci().high if n and case == "matched" else None
        rows.append(
            {
                "split": split,
                "policy": policy,
                "detector": detector,
                "q": q,
                "case": case,
                "total": len(block),
                "available": n,
                "flags": flags,
                "early": int(block.alarm_at.le(150).sum()),
                "ci_low": ci[0],
                "ci_high": ci[1],
                "upper_95": upper,
                "median_seconds": block.alarm_at.dropna().median() if flags else None,
            }
        )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    started = perf_counter()
    experiments, batches, labels, values = load()
    manifest = {
        "sha256": SHA256,
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "seconds_decode": perf_counter() - started,
        "roles": {},
        "batch_by_experiment": dict(zip(map(str, experiments), batches.tolist(), strict=True)),
    }
    decisions, audit, native = [], [], []
    for split, fit, bank, test in splits(batches, args.smoke):
        d, b, n, details = replay_split(split, fit, bank, test, experiments, labels, values, args.smoke)
        decisions.extend(d)
        audit.extend(b)
        native.extend(n)
        manifest["roles"][split] = details
    output.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(decisions)
    frame.to_csv(output / "decisions.csv", index=False)
    pd.DataFrame(audit).to_csv(output / "banks.csv", index=False)
    pd.DataFrame(native).to_csv(output / "native.csv", index=False)
    summarize(frame).to_csv(output / "summary.csv", index=False)
    manifest["seconds_total"] = perf_counter() - started
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    print(f"{len(decisions)} decisions, {len(audit)} bank selections, {manifest['seconds_total']:.2f} s")


if __name__ == "__main__":
    main()
