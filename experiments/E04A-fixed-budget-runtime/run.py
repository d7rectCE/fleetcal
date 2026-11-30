"""Paired benchmark of fixed-budget decisions with and without curtailment."""

import argparse
import csv
import importlib.util
import platform
import sys
import time
from pathlib import Path

import numpy as np
from decisions import first_alerts
from scipy.signal import lfilter

from fleetcal.detectors import CUSUM, WINMEAN, DetectorSpec, spec_arrays

ROOT = Path(__file__).resolve().parent
ABOVE = ROOT.parent / "mechanism_queue"
SPECS = (DetectorSpec(CUSUM, 0.25), DetectorSpec(WINMEAN, 168))
SCENARIOS = (("gaussian_null", 0.6, 0, 1), ("t3_null", 0.8, 3, 1), ("t3_scale", 0.8, 3, 1.5))
N, H = 2000, 720
LEVELS = np.array([0.0005, 0.005])


def load_bootstrap():
    sys.path.insert(0, str(ABOVE))
    try:
        spec = importlib.util.spec_from_file_location("mechanism_engine", ABOVE / "mechanism_engine.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module._model_boot
    finally:
        sys.path.pop(0)


def simulated_sample(rng, phi, df, amplification):
    eps = rng.standard_t(df, N + H + 200) / np.sqrt(3) if df else rng.standard_normal(N + H + 200)
    signed = lfilter([1], [1, -phi], eps)[200:]
    signed[N + 72 :] *= amplification
    loss = np.abs(signed)
    return (loss[N:] - loss[:N].mean()) / loss[:N].std()


def simulated_batches(bootstrap, seed, phi, df, total):
    rng = np.random.default_rng(seed)
    kinds, params = spec_arrays(SPECS)
    coefs = np.array([phi])
    scale = 1 / np.sqrt(3) if df else 1.0
    for start in range(0, total, 32):
        count = min(total - start, 32)
        yield bootstrap(coefs, df, scale, 0.0, N, H, count, rng.integers(2**32), True, 0.0, 200, kinds, params)


def edge_checks():
    specs = (DetectorSpec(CUSUM, 0.25),)
    observed = np.full(6, 0.25)
    for rows, expected in [
        ([[-1], [-1], [-1]], [0]),
        ([[0], [-1], [-1]], [6]),
        ([[1], [1], [1]], [6]),
    ]:
        for early in (False, True):
            alerts, _ = first_alerts(observed, specs, iter(np.array(rows).reshape(3, 1, 1)), 3, [0.25], 1, early=early)
            np.testing.assert_array_equal(alerts.ravel(), expected)
    alerts, sampled = first_alerts(observed, specs, iter([]), 3, [0.20], 1, early=True)
    assert sampled == 0 and alerts.item() == 6


def benchmark(bootstrap, repeats, total):
    rows = []
    for i, (name, phi, df, scale) in enumerate(SCENARIOS):
        for cohort in [2026112104, 2026112105]:
            rng = np.random.default_rng(np.random.SeedSequence([cohort, i]))
            for repeat in range(repeats):
                observed = simulated_sample(rng, phi, df, scale)
                seed = int(rng.integers(2**32))
                levels = np.concatenate([LEVELS / 2, LEVELS])
                runs = {}
                for early in (False, True) if repeat % 2 else (True, False):
                    start = time.perf_counter()
                    result, sampled = first_alerts(
                        observed,
                        SPECS,
                        simulated_batches(bootstrap, seed, phi, df, total),
                        total,
                        levels,
                        1,
                        early=early,
                    )
                    runs[early] = (result, sampled, time.perf_counter() - start)
                full, early = runs[False], runs[True]
                if not np.array_equal(full[0], early[0]):
                    raise AssertionError((name, cohort, repeat, full[0], early[0]))
                rows.append(
                    {
                        "scenario": name,
                        "cohort": cohort,
                        "repeat": repeat,
                        "seed": seed,
                        "full_paths": full[1],
                        "curtailed_paths": early[1],
                        "full_seconds": full[2],
                        "curtailed_seconds": early[2],
                        "alerts": int((full[0] < H).sum()),
                    }
                )
            print(name, cohort, f"{repeats}/{repeats}", flush=True)
    return rows


def write_report(rows, directory, total):
    report = [
        "# E04A. Проверка стоимости вычисления фиксированных решений",
        "",
        f"Python {platform.python_version()}, NumPy {np.__version__}, B={total}.",
        "",
        "В каждой паре получены одинаковые признаки тревог и индексы первого пересечения.",
        "",
        "| Сценарий | Повторы | Полные пути | Пути с ранней остановкой | Ускорение по путям | Ускорение по времени |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, *_ in SCENARIOS:
        group = [row for row in rows if row["scenario"] == name]
        full_paths = sum(row["full_paths"] for row in group)
        paths = sum(row["curtailed_paths"] for row in group)
        full_time = sum(row["full_seconds"] for row in group)
        time_used = sum(row["curtailed_seconds"] for row in group)
        report.append(
            f"| {name} | {len(group)} | {full_paths} | {paths} | {full_paths / paths:.2f}× | {full_time / time_used:.2f}× |"
        )
    report.extend(
        ["", "Время измерено на одном процессе после прогрева. Прогоны используют известный нулевой генератор.", ""]
    )
    directory.mkdir(exist_ok=True)
    (directory / "REPORT.md").write_text("\n".join(report), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    edge_checks()
    bootstrap = load_bootstrap()
    list(simulated_batches(bootstrap, 2026112104, 0.6, 3, 1))
    total, repeats = (399, 2) if args.smoke else (8191, 16)
    rows = benchmark(bootstrap, repeats, total)
    results = ROOT / ("smoke" if args.smoke else "results")
    results.mkdir(exist_ok=True)
    with (results / "timing.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_report(rows, results if args.smoke else ROOT / "report", total)


if __name__ == "__main__":
    main()
