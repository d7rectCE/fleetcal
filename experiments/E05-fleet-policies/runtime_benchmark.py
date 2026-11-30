"""Measure cached finite-horizon monitoring independently of its scientific level."""

import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from monitor_state import Calibration, PeriodState

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
DATA = ROOT.parent / "E03-scada-residuals" / "results"
DESTINATION = ROOT / "results"
HORIZON, BOOTSTRAP_COUNT = 720, 8191


def plain(scores, saved, threshold):
    running = sum_window = 0.0
    window_count = 0
    first = np.full(2, saved.horizon, dtype=int)
    for time_index, obs in enumerate(scores):
        if np.isfinite(obs):
            value = (abs(obs) - saved.center) / saved.scale
            running = max(0.0, running + value - saved.allowance)
            if running > threshold[0] and first[0] == saved.horizon:
                first[0] = time_index
            sum_window += value
            window_count += 1
        if (time_index + 1) % saved.window == 0:
            if (
                window_count >= saved.minimum_window
                and sum_window / window_count > threshold[1]
                and first[1] == saved.horizon
            ):
                first[1] = time_index
            sum_window = 0.0
            window_count = 0
    return first


def load_series(unit):
    columns = ["target_year", "healthy_soft", "r_healthy_soft"]
    frame = pd.read_csv(DATA / f"{unit}.csv.gz", usecols=columns)
    signed = frame["r_healthy_soft"].where(frame["healthy_soft"])
    return (
        signed.loc[frame["target_year"].eq(2020)].iloc[:2000].to_numpy(),
        signed.loc[frame["target_year"].eq(2021)].iloc[:HORIZON].to_numpy(),
    )


def run_updates(data, saved, method):
    if method == "standard":
        threshold = saved.thresholds(0.005)
        return np.array([plain(path, saved, threshold) for path in data])
    states = [PeriodState(saved, 0.005) for _ in data]
    for observations in data.T:
        for state, observation in zip(states, observations, strict=True):
            state.update(observation)
            if method == "rank_each_hour":
                state.p_values()
    return np.array([state.first for state in states])


def main():
    sys.path.insert(0, str(E04))
    from calibrate import first_alerts, observed_paths, simulate_maxima

    DESTINATION.mkdir(exist_ok=True)
    definitions = {
        "horizon": HORIZON,
        "profile": "none",
        "calibration": "garch_t",
    }
    notes = [
        "# E05B. Стоимость калибровки с сохранёнными максимумами",
        "",
        f"{platform.platform()}, Python {platform.python_version()}, NumPy {np.__version__}.",
        "",
        "| Опора | B | Начальная подгонка с бутстрепом, с | Сохранение, мс | Чтение, мс | Файл, КиБ |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    cached = []
    for i, unit in enumerate(("Kelmarsh_01", "Penmanshiel_11")):
        seed = 202611210701 + i
        ref, monitor = load_series(unit)
        list(simulate_maxima(ref, HORIZON, 0, 0, 2, seed, profile="none", calibration="garch_t"))
        start = time.perf_counter()
        batches = list(
            simulate_maxima(ref, HORIZON, 0, 0, BOOTSTRAP_COUNT, seed, profile="none", calibration="garch_t")
        )
        maxima = np.sort(np.vstack(batches), axis=0)
        fit_seconds = time.perf_counter() - start
        saved = Calibration(maxima, np.nanmean(np.abs(ref)), np.nanstd(np.abs(ref)), HORIZON, margin=2)
        path = DESTINATION / f"{unit}-diagnostic-calibration.npz"
        tic = time.perf_counter()
        saved.save(path, {**definitions, "unit": unit, "reference": "2020, first 2000 UTC hours", "seed": seed})
        save_ms = (time.perf_counter() - tic) * 1000
        tic = time.perf_counter()
        loaded, _ = Calibration.load(path)
        read_ms = (time.perf_counter() - tic) * 1000
        batch, _, _ = first_alerts(
            observed_paths(ref, monitor), iter(batches), BOOTSTRAP_COUNT, [0.005], [2], require_full=True
        )
        stream = run_updates(monitor[None, :], loaded, "cached")
        if not np.array_equal(batch, stream):
            raise RuntimeError("Saved calibration does not reproduce the batch decision")
        injected = monitor.copy()
        cutoff = loaded.thresholds(0.005)[0]
        injected[72] = loaded.center + loaded.scale * (max(cutoff, 0) + loaded.allowance + 1)
        positive_batch, _, _ = first_alerts(
            observed_paths(ref, injected), iter(batches), BOOTSTRAP_COUNT, [0.005], [2], require_full=True
        )
        positive_stream = run_updates(injected[None, :], loaded, "cached")
        if positive_batch[0, 0] == HORIZON or not np.array_equal(positive_batch, positive_stream):
            raise RuntimeError("A positive CUSUM crossing was not reproduced")
        notes.append(
            f"| {unit} | {BOOTSTRAP_COUNT} | {fit_seconds:.3f} | {save_ms:.2f} | "
            f"{read_ms:.2f} | {path.stat().st_size / 1024:.1f} |"
        )
        cached.append((monitor, loaded))
    notes.extend(
        [
            "",
            (
                "Пакетная и почасовая обработка дали одинаковые решения на обоих исторических отрезках "
                "и на двух контрольных отрезках с гарантированным пересечением CUSUM."
            ),
            "",
            "| K | Вариант | Настенное время на час парка, мс | Процессорное время на час парка, мс |",
            "|---:|---|---:|---:|",
        ]
    )
    measure = []
    monitor, saved = cached[0]
    for size in (1, 10, 100):
        data = np.tile(monitor, (size, 1))
        reference = run_updates(data, saved, "standard")
        rounds = max(2, 128 // size)
        measured_hours = rounds * HORIZON
        for method in ("standard", "cached", "rank_each_hour"):
            wall, cpu = [], []
            for _ in range(5):
                elapsed, process = time.perf_counter(), time.process_time()
                for _ in range(rounds):
                    output = run_updates(data, saved, method)
                wall.append((time.perf_counter() - elapsed) * 1000 / measured_hours)
                cpu.append((time.process_time() - process) * 1000 / measured_hours)
                if not np.array_equal(output, reference):
                    raise RuntimeError("Monitoring variants produced different first alerts")
            notes.append(f"| {size} | {method} | {np.median(wall):.4f} | {np.median(cpu):.4f} |")
            measure.append({"size": size, "method": method, "wall_ms": wall, "cpu_ms": cpu})
    notes.extend(
        [
            "",
            (
                "Время — медиана пяти замеров на одной машине. Каждый замер повторяет полный период. "
                "На фоне выполнялась независимая серия E04."
            ),
            "Качество калибровки и фактический уровень остаются отдельным экспериментом.",
            "",
        ]
    )
    pd.DataFrame(measure).to_json(DESTINATION / "runtime-times.json", orient="records", indent=2)
    out = ROOT / "report"
    out.mkdir(exist_ok=True)
    (out / "RUNTIME.md").write_text("\n".join(notes), encoding="utf-8")


if __name__ == "__main__":
    main()
