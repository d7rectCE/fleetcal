"""One fixed, score-only timing fixture; use the existing environment."""

import csv
import hashlib
import json
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from fleetcal import PeriodCalibration, PeriodMonitor
from fleetcal.period import strict_threshold

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
CELL = {
    "law": "ar_gaussian",
    "cohort": 0,
    "bank": 0,
    "scope": "native_flags",
    "m": 1999,
    "K": 10,
    "q": 0.005,
    "H_ticks": 96,
    "window_ticks": 24,
    "paths_per_scenario": 256,
    "nannyml_score_version": "0.13.1",
}
WARMUP, ROUNDS, LIMIT = 3, 9, 60
BUILD_REPS, ONLINE_REPS = 32, 10
WINDOWS = CELL["H_ticks"] // CELL["window_ticks"]
EMPTY_MAXIMUM = -1.0
METHODS = ("build_annotation", "build_threshold", "online_annotation", "online_threshold", "online_native")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_fixture():
    receipt = read_json(RESULTS / "run-receipt.json")
    manifest_path = RESULTS / "manifest.json"
    if receipt["state"] != "complete" or sha(manifest_path) != receipt["manifest_sha256"]:
        raise ValueError("requires a verified complete E147 manifest")
    manifest = read_json(manifest_path)
    config = manifest["config"]
    if (config["horizon"], config["window"], config["alpha"] / CELL["K"], config["versions"]["nannyml"]) != (
        CELL["H_ticks"],
        CELL["window_ticks"],
        CELL["q"],
        CELL["nannyml_score_version"],
    ):
        raise ValueError("fixture configuration differs from E147")
    score_file = f"scores-{CELL['cohort']}-{CELL['law']}.npz"
    rates_file = f"rates-{CELL['cohort']}-{CELL['law']}.csv"
    hashes = {name: sha(RESULTS / name) for name in (score_file, rates_file)}
    if any(value != manifest["artifacts"][name] for name, value in hashes.items()):
        raise ValueError("frozen input hashes differ")
    period_file = Path(sys.modules["fleetcal.period"].__file__)
    if sha(period_file) != manifest["sources"]["../../fleetcal/period.py"]:
        raise ValueError("public period implementation differs from the frozen source")
    size = CELL["paths_per_scenario"]
    with np.load(RESULTS / score_file, allow_pickle=False) as archive:
        bank = archive["bank"][CELL["bank"], : CELL["m"], :, 1]
        normal = archive["null"][:size, :, 1]
        bias = archive["alternatives"][config["alternatives"].index("bias"), :size, :, 1]
        upper = float(archive["native_upper"])
    if (
        not np.isfinite(upper)
        or upper < 0
        or any(
            array.shape != (count, WINDOWS) or not np.isfinite(array).all() or (array < 0).any()
            for array, count in ((bank, CELL["m"]), (normal, size), (bias, size))
        )
    ):
        raise ValueError("invalid or incomplete nonnegative MAE fixture")
    with (RESULTS / rates_file).open(encoding="utf-8", newline="") as handle:
        stored = [
            row
            for row in csv.DictReader(handle)
            if (row["detector"], row["scope"], int(row["bank"]), int(row["m"]), int(row["K"]), row["scenario"])
            == ("nannyml_mae", CELL["scope"], CELL["bank"], CELL["m"], CELL["K"], "null")
            and row["method"] in ("period_rank", "simple_threshold")
        ]
    if {row["method"] for row in stored} != {"period_rank", "simple_threshold"} or len(stored) != 2:
        raise ValueError("requires both stored E147 threshold counterparts")
    if len({float(row["threshold"]) for row in stored}) != 1 or any(float(row["q"]) != CELL["q"] for row in stored):
        raise ValueError("stored threshold mismatch")
    return (
        tuple(map(tuple, bank.tolist())),
        tuple(map(tuple, np.concatenate((normal, bias)).tolist())),
        upper,
        float(stored[0]["threshold"]),
        {**hashes, "manifest.json": receipt["manifest_sha256"], "fleetcal/period.py": sha(period_file)},
    )


def maxima(bank, upper):
    return tuple(max((score for score in path if score > upper), default=EMPTY_MAXIMUM) for path in bank)


def build_annotation(bank, upper, level):
    return PeriodCalibration(
        maxima(bank, upper), horizon=WINDOWS, minimum_observations=1, level=level, null_basis="exchangeable_maxima"
    )


def build_threshold(bank, upper, level):
    return strict_threshold(sorted(maxima(bank, upper)), level)


def online_annotation(path, upper, calibration):
    monitor = PeriodMonitor(calibration)
    ticks = []
    for score in path:
        flag = score > upper
        monitor.observe(score if flag else None)
        current = calibration.tails(score)[1] if flag else None
        result = monitor.result()
        running = 1.0 if result.rank_tail is None else result.rank_tail
        ticks.append((flag, current, running, result.alarm_at))
    return tuple(ticks)


def online_threshold(path, upper, cutoff):
    first_alarm = None
    for tick, score in enumerate(path, 1):
        if score > upper and score > cutoff and first_alarm is None:
            first_alarm = tick
    return first_alarm


def online_native(path, upper):
    first_alarm = None
    for tick, score in enumerate(path, 1):
        if score > upper and first_alarm is None:
            first_alarm = tick
    return first_alarm


def check_paths(paths, upper, calibration, cutoff):
    current_lookups = running_lookups = empty = 0
    for path in paths:
        running = 1.0
        first_native = first_release = None
        expected = []
        for tick, score in enumerate(path, 1):
            flag = score > upper
            current = None
            if flag:
                current = (1 + sum(value >= score for value in calibration.maxima)) / (1 + len(calibration.maxima))
                running = min(running, current)
                first_native = first_native or tick
                current_lookups += 1
                if current <= calibration.level:
                    first_release = first_release or tick
            if first_native is not None:
                running_lookups += 1
            expected.append((flag, current, running, first_release))
        if online_annotation(path, upper, calibration) != tuple(expected):
            raise ValueError("annotation differs from direct rank/candidate decisions")
        if online_threshold(path, upper, cutoff) != first_release or online_native(path, upper) != first_native:
            raise ValueError("baseline first decisions differ from rank/native decisions")
        empty += first_native is None
    return {
        "current_rank_lookups": current_lookups,
        "running_rank_lookups": running_lookups,
        "empty_query_periods": empty,
    }


def measured(call):
    wall_start, cpu_start = time.perf_counter_ns(), time.process_time_ns()
    call()
    cpu_end, wall_end = time.process_time_ns(), time.perf_counter_ns()
    return {"wall_ns": wall_end - wall_start, "process_ns": cpu_end - cpu_start}


def repeat_build(build, bank, upper):
    for _ in range(BUILD_REPS):
        build(bank, upper, CELL["q"])


def repeat_online(online, paths, *args):
    for _ in range(ONLINE_REPS):
        for path in paths:
            online(path, *args)


def fixture_and_gate():
    bank, paths, upper, stored_cutoff, hashes = load_fixture()
    calibration = build_annotation(bank, upper, CELL["q"])
    cutoff = build_threshold(bank, upper, CELL["q"])
    raw_bank = np.asarray(bank)
    expected_maxima = np.sort(np.where(raw_bank > upper, raw_bank, EMPTY_MAXIMUM).max(axis=1))
    if not np.array_equal(calibration.maxima, expected_maxima):
        raise ValueError("frozen calibration did not retain the expected maxima")
    if cutoff != stored_cutoff or calibration.threshold != cutoff:
        raise ValueError("frozen and live strict thresholds differ")
    gate = check_paths(paths, upper, calibration, cutoff)
    gate.update(
        empty_bank_periods=calibration.maxima.count(EMPTY_MAXIMUM),
        strict_cutoff=cutoff,
        native_upper=upper,
        checked_paths=len(paths),
        checked_windows=len(paths) * WINDOWS,
    )
    return bank, paths, upper, calibration, cutoff, gate, hashes


def worker():
    bank, paths, upper, calibration, cutoff, gate, hashes = fixture_and_gate()
    calls = {
        "build_annotation": lambda: repeat_build(build_annotation, bank, upper),
        "build_threshold": lambda: repeat_build(build_threshold, bank, upper),
        "online_annotation": lambda: repeat_online(online_annotation, paths, upper, calibration),
        "online_threshold": lambda: repeat_online(online_threshold, paths, upper, cutoff),
        "online_native": lambda: repeat_online(online_native, paths, upper),
    }
    rounds = []
    for index in range(WARMUP + ROUNDS):
        offset = index % len(METHODS)
        order = METHODS[offset:] + METHODS[:offset]
        samples = {method: measured(calls[method]) for method in order}
        if index >= WARMUP:
            rounds.append({"order": order, "samples": samples})
    return {
        "fixture": CELL,
        "gate": gate,
        "input_sha256": hashes,
        "protocol_sha256": sha(HERE / "README.md"),
        "benchmark_sha256": sha(Path(__file__)),
        "python": sys.version,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "warmup": WARMUP,
        "worker_timeout_seconds": LIMIT,
        "builds_per_sample": BUILD_REPS,
        "periods_per_online_sample": ONLINE_REPS * len(paths),
        "windows_per_online_sample": ONLINE_REPS * len(paths) * WINDOWS,
        "json_validation_and_io_in_timing": False,
        "rounds": rounds,
    }


def valid_sampling(value):
    if (
        value["warmup"] != WARMUP
        or len(value["rounds"]) != ROUNDS
        or value["worker_timeout_seconds"] != LIMIT
        or value["builds_per_sample"] != BUILD_REPS
        or value["periods_per_online_sample"] != ONLINE_REPS * value["gate"]["checked_paths"]
        or value["windows_per_online_sample"] != ONLINE_REPS * value["gate"]["checked_windows"]
        or value["json_validation_and_io_in_timing"] is not False
    ):
        return False
    for index, row in enumerate(value["rounds"], WARMUP):
        offset = index % len(METHODS)
        if tuple(row["order"]) != METHODS[offset:] + METHODS[:offset] or set(row["samples"]) != set(METHODS):
            return False
        if any(
            set(sample) != {"wall_ns", "process_ns"}
            or any(type(time_ns) is not int or time_ns < 0 for time_ns in sample.values())
            for sample in row["samples"].values()
        ):
            return False
    return True


def metrics(value):
    output = {}
    for method in METHODS:
        build = method.startswith("build_")
        denominator = value["builds_per_sample"] if build else value["periods_per_online_sample"]
        output[method] = {
            "unit": "us/bank" if build else "us/period",
            **{
                normalized_clock: spread(
                    [item["samples"][method][raw_clock] / (1000 * denominator) for item in value["rounds"]]
                )
                for normalized_clock, raw_clock in (("wall", "wall_ns"), ("process", "process_ns"))
            },
        }
    output["annotation_minus_threshold_wall_us_per_period"] = spread(
        [
            (item["samples"]["online_annotation"]["wall_ns"] - item["samples"]["online_threshold"]["wall_ns"])
            / (1000 * value["periods_per_online_sample"])
            for item in value["rounds"]
        ]
    )
    return output


def spread(samples):
    return {"median": statistics.median(samples), "min": min(samples), "max": max(samples)}


def render(value):
    def show(stats):
        return f"{stats['median']:.3f} [{stats['min']:.3f}; {stats['max']:.3f}]"

    aggregate = value["normalized"]
    labels = (
        "Построение аннотатора",
        "Построение строгого порога",
        "Аннотатор: текущий и нарастающий ранги",
        "Строгий порог: первая тревога",
        "Нативный верх: первая тревога",
    )
    rows = "\n".join(
        f"| {label} | {aggregate[method]['unit']} | {show(aggregate[method]['wall'])} |"
        f" {show(aggregate[method]['process'])} |"
        for label, method in zip(labels, METHODS, strict=True)
    )
    gate = value["gate"]
    gap = show(aggregate["annotation_minus_threshold_wall_us_per_period"])
    return f"""# E147 — цена аннотации на готовом MAE

Инженерный микрозамер, не статистический аудит. Одна зафиксированная [ячейка](README.md): AR Gaussian, cohort 0, bank 0, m=1999, K=10, q=0.005, H=96 тактов (четыре окна), только верхние нативные флаги. На входе готовые синтетические скоры NannyML 0.13.1. Обучение и вычисление MAE не измерялись.

**Ворота пройдены до замеров.** Порог совпал с сохранённым E147. Первые выпуски и все текущие/нарастающие ранги независимо проверены прямым счётом на {gate["checked_paths"]} путях ({gate["checked_windows"]} окон); {gate["empty_bank_periods"]} полных периодов без флагов сохранены в опоре. В одном проходе по путям было {gate["current_rank_lookups"]} поисков текущего ранга, {gate["running_rank_lookups"]} поисков нарастающего ранга и {gate["empty_query_periods"]} периодов без флагов. `observe` сам проверяет порог; ранги фактически вычисляют `tails` и `result`, оба включены в замер.

| Участок | Единица | Wall, медиана [min; max] | CPU процесса, медиана [min; max] |
| --- | --- | --- | --- |
{rows}

Парная разность wall-time по раундам, аннотатор минус эквивалентный порог: **{gap} мкс/период**. Это цена дополнительных полей и состояния в этой реализации; строгий порог намеренно возвращает меньше информации, хотя даёт ту же тревогу в то же окно. Замер не включает JSON, валидацию и I/O. Исходные наносекунды, порядок и версии среды — в [results.json](results.json): {len(value["rounds"])} измеренных раундов после {value["warmup"]} прогревочных, {value["builds_per_sample"]} построения банка или {value["periods_per_online_sample"]} периодов ({value["windows_per_online_sample"]} окон) на образец.

Исторический полный API Evidently + NannyML в [сводке E147](../utility-report/REPORT.md) — другой объём работы. Из этих чисел нельзя вывести относительное удорожание всего NannyML, скорость библиотек, полевые свойства или SLA. Здесь не переоценивались риск и чувствительность.

[Протокол](README.md) · [Команды и вывод](COMMANDS.md)
"""


def main(args):
    output = HERE / "results.json"
    report = HERE / "REPORT.md"
    if args == ["--worker"]:
        print(json.dumps(worker(), allow_nan=False))
    elif args == ["--verify"]:
        value = read_json(output)
        *_, gate, hashes = fixture_and_gate()
        if (
            value["fixture"] != CELL
            or value["gate"] != gate
            or value["input_sha256"] != hashes
            or value["benchmark_sha256"] != sha(Path(__file__))
            or value["protocol_sha256"] != sha(HERE / "README.md")
            or not valid_sampling(value)
            or value["normalized"] != metrics(value)
            or report.read_bytes() != render(value).encode("utf-8")
        ):
            raise SystemExit("receipt, fixture, or rendered report mismatch")
        print("verified fixture, saved timing summaries and report without retiming")
    elif not args:
        if output.exists() or report.exists():
            raise SystemExit("refusing to overwrite the recorded timing run; use --verify")
        completed = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--worker"],
            capture_output=True,
            encoding="utf-8",
            check=True,
            timeout=LIMIT,
        )
        value = json.loads(completed.stdout)
        if not valid_sampling(value):
            raise SystemExit("timing run did not match the fixed sampling plan")
        value["normalized"] = metrics(value)
        output.write_bytes((json.dumps(value, indent=2, allow_nan=False) + "\n").encode("utf-8"))
        report.write_bytes(render(value).encode("utf-8"))
        print(f"passed score gate on {value['gate']['checked_paths']} paths; recorded {len(value['rounds'])} rounds")
        print("saved results.json and REPORT.md")
    else:
        raise SystemExit("usage: benchmark_cost.py [--verify]")


if __name__ == "__main__":
    main(sys.argv[1:])
