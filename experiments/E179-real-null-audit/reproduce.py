"""Audit one frozen reference bank on labelled ZeMA cycles. See README before use."""

import argparse
import hashlib
import io
import json
import math
import platform
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from river.drift import PageHinkley
from scipy.stats import hypergeom

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(CODE))
from fleetcal.panel import PanelCalibration

ZIP = HERE.parent / "E05J-real-score-transfer/input/hydraulics.zip"
ZIP_SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
PROFILE_SHA = "867987ca884b2f0fd607ad3918329eba887d095af2befa21122cea518eaa584a"
SEEDS = (179001, 179002)
SPEC = {
    "cooler": (0, (100, 20, 3), ("TS1", "TS2"), 1873, 480),
    "pump": (2, (0, 1, 2), ("FS1",), 1049, 280),
}
GROUPS = ("normal", "weak", "strong")
ORDER = (
    "ph_fixed60",
    "ph_rank60",
    "ph_fixed125",
    "ph_rank125",
    "mae_fixed60",
    "mae_rank60",
    "mae_fixed125",
    "mae_rank125",
)
LABELS = [
    "PH · макс. 60",
    "PH · ранг 60",
    "PH · макс. 125",
    "PH · ранг 125",
    "MAE · макс. 60",
    "MAE · ранг 60",
    "MAE · макс. 125",
    "MAE · ранг 125",
]
PH_ARGS = {"min_instances": 10, "delta": 0.005, "alpha": 0.9999, "threshold": 8.0, "mode": "up"}


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def encode(value, *, pretty=False):
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2 if pretty else None) + "\n"
    ).encode()


def roles(profile, case):
    column, codes, _, stop, size = SPEC[case]
    stable = profile[:, 4] == 0
    normal, weak, strong = (np.flatnonzero(stable & (profile[:, column] == code)) for code in codes)
    check((len(normal), len(weak), len(strong)) == (489, 480, 480), "profile counts")
    fit, bank, test = normal[:60], normal[60:185], normal[185:]
    check(len(test) == 304 and bank[-1] == stop and fit[-1] < bank[0] and bank[-1] < test[0], "roles")
    if case == "pump":
        weak, strong = weak[weak > stop], strong[strong > stop]
    else:
        check(weak[-1] < fit[0] and strong[-1] < fit[0], "earlier contrast")
    check(len(weak) == len(strong) == size, "contrast counts")
    audit = np.concatenate((test, weak, strong))
    check(len(set(np.concatenate((fit, bank, audit)))) == len(fit) + len(bank) + len(audit), "overlap")
    return fit, bank, audit


def native(values):
    detector = PageHinkley(**PH_ARGS)
    scores = np.full(len(values), -np.inf)
    reset = True
    for i, raw in enumerate(values):
        x = float(raw)
        detector.update(x)
        if reset:
            n = 0
            mean = total = 0.0
            minimum = math.inf
        n += 1
        mean += (x - mean) / n
        total = 0.9999 * total + (x - mean) - 0.005
        minimum = min(minimum, total)
        score = total - minimum
        reset = n >= 10 and score > 8.0
        check(reset == detector.drift_detected, "PH flag")
        if reset:
            observed = float(detector._sum_increase - detector._min_increase)
            check(abs(score - observed) <= 1e-10, "PH native score")
            scores[i] = observed
    return scores


def paths(sensors, fit, rows):
    forecast = np.median(sensors[fit], axis=0)
    scale = np.maximum(0.10, np.median(np.abs(sensors[fit] - forecast), axis=(0, 1)))
    loss = np.abs(sensors[rows] - forecast)
    mae = loss.cumsum(axis=1) / np.arange(1, 61)[None, :, None]
    mae[:, :9] = -np.inf
    ph = np.empty_like(mae)
    for i, path in enumerate(loss / scale):
        for j, series in enumerate(path.T):
            ph[i, :, j] = native(series)
    return {"ph": ph, "mae": mae}, {"forecast": forecast.tolist(), "scale": scale.tolist()}


def as_rows(array):
    return [[None if value == -math.inf else value for value in row] for row in array.tolist()]


def decisions(names, bank, query, fixed):
    n = len(bank)
    h = query.shape[1]
    ref = np.max(bank, axis=1)
    cal = PanelCalibration(names, as_rows(bank), horizon=h, fixed_maximum=fixed)
    order = 1 if fixed else (n + 1) // 20
    threshold = sorted(ref, reverse=True)[order - 1]
    possible = math.isfinite(threshold)
    diag = cal.diagnostics()
    check(diag["threshold"] == (float(threshold) if possible else None) and diag["ready"] == possible, "threshold")
    maxima = query.max(axis=(1, 2))
    ranks = 1 + (ref[None, :] >= maxima[:, None]).sum(axis=1)
    result = np.zeros((len(query), len(names)), dtype=int)
    for i, scores in enumerate(query):
        monitor = cal.monitor()
        hits = np.flatnonzero(scores.max(axis=1) > threshold) if possible else []
        first = int(hits[0]) if len(hits) else -1
        if first >= 0:
            winner = int(np.argmax(scores[first]))
            result[i, winner] = first + 1
        for t, row in enumerate(as_rows(scores)):
            actual = monitor.observe(row)
            expected = (names[winner],) if t == first else ()
            check(actual == expected, ("first", i, t, actual, expected))
        row = monitor.result()
        check(row["closed"] and row["fleet"]["rank"] == ranks[i] and row["fleet"]["p_value"] is None, "rank")
        check(row["fleet"]["denominator"] == n + 1 and len(row["proposals"]) == int(first >= 0), "closure")
        if first >= 0:
            candidate = row["proposals"][0]
            check(candidate["tick"] == first + 1 and candidate["address"] == names[winner], "proposal")
    return result, ranks, diag


def score_grid(ranks, m):
    count = len(ranks)
    k = np.arange(1, m + 2)
    cdf = (ranks[:, None] <= k).sum(axis=0)
    difference = cdf * (m + 1) - k * count
    bad = k[difference > 0]
    return {
        "first_violation": int(bad[0]) if len(bad) else None,
        "max_excess": float(difference.max() / (count * (m + 1))),
        "max_excess_at": int(k[difference.argmax()]) if len(bad) else None,
        "cdf_counts": cdf.tolist(),
    }


def summary(times):
    positive = np.where(times > 0, times, 61).min(axis=1)
    found = positive[positive <= 60]
    return {
        "cycles": len(times),
        "addresses": int(np.count_nonzero(times)),
        "per_address": np.count_nonzero(times, axis=0).tolist(),
        "found": len(found),
        "by30": int(np.sum(found <= 30)),
        "median": float(np.median(found)) if len(found) else None,
        "rate": float(np.count_nonzero(times) / len(times)),
    }


def inspect_interval(population, sampled, observed):
    total = np.arange(population + 1)
    high = hypergeom.sf(observed - 1, population, total, sampled)
    low = hypergeom.cdf(observed, population, total, sampled)
    keep = total[(high >= 0.025) & (low >= 0.025)]
    return [int(keep[0]), int(keep[-1])]


def inspection(times):
    count = len(times)
    checks = {}
    for seed in SEEDS:
        indices = np.random.Generator(np.random.PCG64(seed)).choice(count, 152, replace=False)
        found = int(np.count_nonzero(times[indices]))
        checks[str(seed)] = {
            "sampled": len(indices),
            "observed": found,
            "total_interval": inspect_interval(count, len(indices), found),
        }
    return checks


def baseline(scores):
    flags = np.isfinite(scores)
    all_times = np.where(flags.any(axis=1), flags.argmax(axis=1) + 1, 0)
    first = np.zeros_like(all_times)
    for i, row in enumerate(all_times):
        if row.any():
            tick = int(row[row > 0].min())
            first[i, scores[i, tick - 1].argmax()] = tick
    return {"native_all": all_times, "native_first": first}


def audit_case(profile, case, sensors):
    _, _, names, _, size = SPEC[case]
    fit, bank, audit = roles(profile, case)
    series, fit_values = paths(sensors, fit, np.concatenate([bank, audit]))
    groups = dict(zip(GROUPS, [slice(0, 304), slice(304, 304 + size), slice(304 + size, None)], strict=True))
    stats = {}
    records = {}
    for key, times in baseline(series["ph"][125:]).items():
        stats[key] = {label: summary(times[s]) for label, s in groups.items()}
        records[key] = {"times": times.tolist()}
    for kind, values in series.items():
        maxima = values[:125].max(axis=1)
        for n in (60, 125):
            for fixed in (True, False):
                key = kind + ("_fixed" if fixed else "_rank") + str(n)
                times, ranks, diagnostic = decisions(names, maxima[-n:], values[125:], fixed)
                stats[key] = {label: summary(times[s]) for label, s in groups.items()}
                stats[key]["calibration"] = diagnostic
                stats[key]["grid"] = score_grid(ranks[:304], n)
                records[key] = {"times": times.tolist(), "ranks": ranks.tolist()}
                if key == "ph_fixed60":
                    stats[key]["inspection"] = inspection(times[:304])
    target = stats["ph_fixed60"]
    checks = {
        "active": target["calibration"]["ready"],
        "budget": target["normal"]["addresses"] <= 15,
        "sensitivity": 5 * target["strong"]["found"] >= 3 * size,
        "whole_grid": target["grid"]["first_violation"] is None,
    }
    events = [
        [int(i), int(t + 1), int(j), float(series["ph"][i, t, j])] for i, t, j in np.argwhere(np.isfinite(series["ph"]))
    ]
    detail = {
        "fit": fit.tolist(),
        "training": fit_values,
        "bank": bank.tolist(),
        "audit": audit.tolist(),
        "names": names,
        "native_events_bank_then_audit": events,
        "records": records,
    }
    return {"checks": checks, "strategies": stats}, detail


def smoke():
    bank = np.column_stack([np.arange(60), np.arange(60)])
    query = np.full((3, 60, 2), -np.inf)
    query[1, 10] = 59
    query[2, 14] = [62, 63]
    times, ranks, _ = decisions(("x", "y"), bank, query, True)
    check(times.tolist() == [[0, 0], [0, 0], [0, 15]] and ranks.tolist() == [61, 2, 1], "smoke")
    check(np.isfinite(native(np.repeat([0.0, 10.0], 30))).any(), "PH smoke")
    check(inspect_interval(20, 20, 3) == [3, 3] and inspect_interval(20, 10, 0) == [0, 4], "interval smoke")
    check(score_grid(np.arange(1, 62), 60)["first_violation"] is None, "grid smoke")
    print("E179 smoke passed")


def figure(stats):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(12, 6.6), layout="constrained")
    ax = fig.subplots(2, 2, sharex="col")
    for row, (case, title) in enumerate([("cooler", "Охлаждение · TS1 и TS2"), ("pump", "Насос · FS1")]):
        values = stats[case]["strategies"]
        y = np.arange(len(ORDER))
        for col, group in enumerate(["normal", "strong"]):
            chart = ax[row, col]
            den = values[ORDER[0]][group]["cycles"]
            n = [values[k][group]["found"] for k in ORDER]
            percent = 100 * np.array(n) / den
            mark = 5 if not col else 60
            chart.axvline(mark, color="#ba5118", linestyle="--", linewidth=1.2)
            chart.barh(
                y, percent, color=["#173a53" if key.startswith("ph") else "#167960" for key in ORDER], height=0.62
            )
            for i, (key, x, num) in enumerate(zip(ORDER, percent, n, strict=True)):
                text = f"{num}/{den}" if values[key]["calibration"]["ready"] else "нет порога"
                chart.text(max(7 if not col else 0, x + 1.1), i, text, va="center", fontsize=9)
            chart.set_yticks(y, LABELS if not col else [""] * len(ORDER), fontsize=9)
            chart.invert_yaxis()
            chart.spines[["top", "right", "left"]].set_visible(False)
            chart.set_xlim(0, 123)
            chart.set_xticks(np.arange(0, 101, 20))
            chart.set_title(title + "  ·  " + ("сильное ухудшение" if col else "штатный режим"), fontsize=11)
            if row:
                chart.set_xlabel("Доля циклов с заявкой, %")
    data = io.BytesIO()
    fig.savefig(data, format="png", dpi=130)
    return data.getvalue()


def compute():
    check(digest(ZIP.read_bytes()) == ZIP_SHA, "archive")
    stats = {}
    output = {}
    with ZipFile(ZIP) as z:
        raw = z.read("profile.txt")
        check(digest(raw) == PROFILE_SHA, "profile hash")
        profile = np.loadtxt(io.BytesIO(raw), dtype=int)
        check(profile.shape == (2205, 5), "profile shape")
        for case, (_, _, names, _, _) in SPEC.items():
            arrays = []
            for name in names:
                with z.open(f"{name}.txt") as member:
                    table = np.loadtxt(member)
                width = 10 if name == "FS1" else 1
                check(table.shape == (2205, 60 * width) and np.isfinite(table).all(), "sensor shape")
                arrays.append(table.reshape(2205, 60, width).mean(axis=-1))
            stats[case], detail = audit_case(profile, case, np.stack(arrays, axis=-1))
            output[f"results/{case}.json"] = encode(detail)
    output["results/summary.json"] = encode(stats, pretty=True)
    output["report/audit.png"] = figure(stats)
    return stats, output


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for action in ("smoke", "run", "verify"):
        group.add_argument("--" + action, action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        return
    stats, output = compute()
    source_files = [
        Path(__file__).resolve(),
        CODE / "fleetcal/panel.py",
        CODE / "fleetcal/fleet.py",
        CODE / "fleetcal/period.py",
    ]
    current = {
        "state": "complete",
        "inputs": {"archive": ZIP_SHA, "profile": PROFILE_SHA},
        "sources": {
            str(p.relative_to(CODE).as_posix()): digest(p.read_bytes().replace(b"\r\n", b"\n")) for p in source_files
        },
        "versions": {
            "python": platform.python_version(),
            "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
            **{p: version(p) for p in ("river", "numpy", "scipy", "matplotlib")},
        },
        "artifacts": {k: digest(content) for k, content in output.items()},
    }
    path = HERE / "results/status.json"
    if args.run:
        for name, content in output.items():
            target = HERE / name
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(content)
        path.write_bytes(encode(current, pretty=True))
    saved = json.loads(path.read_text(encoding="utf-8"))
    check(saved == current, "manifest changed")
    for name, value in saved["artifacts"].items():
        content = (HERE / name).read_bytes()
        if name.endswith(".json"):
            content = content.replace(b"\r\n", b"\n")
        check(digest(content) == value, name)
    print("E179 verified", {k: s["checks"] for k, s in stats.items()})


if __name__ == "__main__":
    main()
