from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import platform
import subprocess
import sys
import time
from ctypes import wintypes
from datetime import datetime
from importlib.metadata import distributions
from pathlib import Path

import numpy as np
from kernel import batch, clopper_pearson, decisions

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
RESULTS = HERE / "results"
POLICIES = ("native", "rank", "threshold", "mean")
FIELDS = ("upper", "bank_flags_max", "bank_mae_mean_max", "base_mae", "query_mae")
COMMAND = "code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/run.py --confirm"
ACCEPT_MAX = 65


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"duplicate JSON key {name}")
        result[name] = value
    return result


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_constant, object_pairs_hook=unique_object)


def save_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def local_time():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def peak_mib():
    if sys.platform != "win32":
        return None

    class Counters(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("fault_count", wintypes.DWORD)] + [
            (field, ctypes.c_size_t)
            for field in (
                "peak_working",
                "working",
                "peak_paged",
                "paged",
                "peak_nonpaged",
                "nonpaged",
                "page",
                "peak_page",
            )
        ]

    get_process = ctypes.windll.kernel32.GetCurrentProcess
    get_process.restype = wintypes.HANDLE
    get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
    get_memory.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
    get_memory.restype = wintypes.BOOL
    stats = Counters()
    stats.size = ctypes.sizeof(stats)
    return stats.peak_working / 2**20 if get_memory(get_process(), ctypes.byref(stats), stats.size) else None


def read_config():
    config = load_json(HERE / "config.json")
    assert config["law"] == "stationary_gaussian_ar1"
    assert (config["fit_ticks"], config["horizon"], config["chunk_size"], config["bank_paths"]) == (2048, 720, 24, 299)
    assert (config["phi"], config["alpha"], config["primary_k"], config["abstention_k"]) == (0.7, 0.05, 10, 100)
    assert (config["cohorts"], config["confidence"], config["first_changed_tick"], config["bias"]) == (
        [0, 1],
        0.95,
        361,
        1.0,
    )
    assert config["native_upper_multiplier"] == 3.0
    assert (config["null_repetitions_per_cohort"], config["alternative_repetitions_per_cohort"]) == (8000, 500)
    assert (config["batch_repetitions"], config["smoke_repetitions"], config["compute_cap_seconds"]) == (8, 32, 1200)
    assert config["root_seed"] == 20261130148
    assert config["role_codes"] == {
        "fit": 0,
        "bank": 1,
        "audit": 2,
        "alternative_fit": 3,
        "alternative_bank": 4,
        "alternative_base": 5,
        "smoke": 6,
    }
    assert budget_upper(ACCEPT_MAX, 16000, config) <= config["alpha"] < budget_upper(ACCEPT_MAX + 1, 16000, config)
    return config


def budget_upper(alarms, total, config):
    return config["primary_k"] * clopper_pearson(alarms, total, config["confidence"])[1]


def role_rngs(config, cohort, alternative=False, smoke=False):
    codes = config["role_codes"]
    names = ("alternative_fit", "alternative_bank", "alternative_base") if alternative else ("fit", "bank", "audit")
    prefix = [config["root_seed"], cohort]
    if smoke:
        prefix.append(codes["smoke"])
    return tuple(np.random.default_rng(np.random.SeedSequence([*prefix, codes[name]])) for name in names)


def smoke(config):
    receipt = HERE / "technical-smoke.json"
    if receipt.exists():
        raise FileExistsError(receipt)
    start = time.perf_counter()
    generators = role_rngs(config, 0, smoke=True)
    size = config["batch_repetitions"]
    for _ in range(config["smoke_repetitions"] // size):
        data = batch(config, generators, size, alternative=True)
        decisions(data, "query_mae", config)
        decisions(data, "base_mae", config)
    seconds = time.perf_counter() - start
    projection = seconds * 17000 / config["smoke_repetitions"]
    result = {
        "completed_at": local_time(),
        "repetitions": config["smoke_repetitions"],
        "wall_seconds": seconds,
        "peak_working_set_mib": peak_mib(),
        "projected_seconds": projection,
        "feasible": projection <= 0.8 * config["compute_cap_seconds"],
        "code_hashes": source_hashes(),
    }
    save_json(receipt, result)
    print({name: value for name, value in result.items() if name != "code_hashes"}, flush=True)


def source_hashes():
    files = (
        sorted(HERE.glob("*.py"))
        + [HERE / "README.md", HERE / "GAP.md", HERE / "config.json"]
        + sorted((PROJECT / "code/fleetcal").rglob("*.py"))
        + [PROJECT / "code/pyproject.toml", PROJECT / "code/uv.lock"]
    )
    return {path.relative_to(PROJECT).as_posix(): sha256(path) for path in files}


def environment():
    return {
        "python": sys.version,
        "platform": platform.platform(),
        "distributions": {item.metadata["Name"]: item.version for item in distributions()},
    }


def freeze(config):
    timing = load_json(HERE / "technical-smoke.json")
    parity = load_json(HERE / "api-parity.json")
    assert parity["analysis_chunks"] == 30 and parity["upper_flags_match"]
    assert timing["feasible"] and timing["code_hashes"] == source_hashes()
    save_json(
        HERE / "freeze.json",
        {
            "frozen_at": local_time(),
            "command": COMMAND,
            "sources": source_hashes(),
            "preflight": {
                file: sha256(HERE / file)
                for file in ("api-parity.json", "api-parity.log", "technical-smoke.json", "tests.log")
            },
            "environment": environment(),
            "primary_max_null_alarms": ACCEPT_MAX,
            "upper_at_max": budget_upper(ACCEPT_MAX, 16000, config),
            "upper_at_max_plus_one": budget_upper(ACCEPT_MAX + 1, 16000, config),
        },
    )
    print("Frozen configuration; primary critical count: <=65/16000.", flush=True)


def check_freeze():
    frozen = load_json(HERE / "freeze.json")
    assert frozen["command"] == COMMAND and frozen["primary_max_null_alarms"] == ACCEPT_MAX
    assert frozen["sources"] == source_hashes()
    assert frozen["environment"] == environment()
    assert all(sha256(HERE / name) == digest for name, digest in frozen["preflight"].items())
    return frozen


def collect(config, cohort, alternative):
    count = config["alternative_repetitions_per_cohort" if alternative else "null_repetitions_per_cohort"]
    generators = role_rngs(config, cohort, alternative)
    blocks = {name: [] for name in FIELDS}
    for offset in range(0, count, config["batch_repetitions"]):
        output = batch(config, generators, min(config["batch_repetitions"], count - offset), alternative)
        for name in FIELDS:
            blocks[name].append(output[name])
    return {name: np.concatenate(values, axis=0) for name, values in blocks.items()}


def rate_row(values, config):
    count = int(np.count_nonzero(values))
    total = len(values)
    lower, upper = clopper_pearson(count, total, config["confidence"])
    k = config["primary_k"]
    return {
        "alarms": count,
        "trials": total,
        "ev": k * count / total,
        "ev_lower_onesided": k * lower,
        "ev_upper_onesided": k * upper,
    }


def change_row(values, config):
    onset = config["first_changed_tick"]
    early = (0 < values) & (values < onset)
    changed = values >= onset
    detected = int(changed.sum())
    total = len(values)
    return {
        "total": total,
        "early": int(early.sum()),
        "after_change": detected,
        "no_alert": int((values == 0).sum()),
        "after_change_ci95": list(clopper_pearson(detected, total, 0.975)),
        "median_delay_hours_if_detected": float(np.median(values[changed] - onset)) if detected else None,
    }


def summarize(config, records):
    null_values = {name: [] for name in POLICIES}
    alt_values = {name: [] for name in POLICIES}
    cohort_rows = {}
    for cohort in config["cohorts"]:
        null, alt = records[cohort]
        for alternative, block in ((False, null), (True, alt)):
            count = config["alternative_repetitions_per_cohort" if alternative else "null_repetitions_per_cohort"]
            chunks = config["horizon"] // config["chunk_size"]
            assert set(block) == set(FIELDS)
            assert block["bank_flags_max"].shape == (count, config["bank_paths"])
            assert block["base_mae"].shape == block["query_mae"].shape == (count, chunks)
            assert block["upper"].shape == block["bank_mae_mean_max"].shape == (count,)
            assert all(np.isfinite(block[name]).all() for name in FIELDS if name != "bank_flags_max")
            assert not np.any(np.isposinf(block["bank_flags_max"]) | np.isnan(block["bank_flags_max"]))
        assert np.array_equal(null["query_mae"], null["base_mae"])
        prefix = (config["first_changed_tick"] - 1) // config["chunk_size"]
        assert np.array_equal(alt["query_mae"][:, :prefix], alt["base_mae"][:, :prefix])
        null_times = decisions(null, "query_mae", config)
        alt_times = decisions(alt, "query_mae", config)
        alt_base = decisions(alt, "base_mae", config)
        for name in POLICIES:
            time_values = alt_times[name]
            base_values = alt_base[name]
            assert np.array_equal(
                np.where(time_values < config["first_changed_tick"], time_values, 0),
                np.where(base_values < config["first_changed_tick"], base_values, 0),
            )
            null_values[name].append(null_times[name])
            alt_values[name].append(alt_times[name])
        cohort_rows[str(cohort)] = {
            "null": {name: rate_row(null_times[name], config) for name in POLICIES},
            "alternative": {name: change_row(alt_times[name], config) for name in POLICIES},
            "empty_banks": int(np.isneginf(null["bank_flags_max"]).all(axis=-1).sum()),
            "empty_null_queries": int((null_times["native"] == 0).sum()),
        }
    null_rows = {name: rate_row(np.concatenate(null_values[name]), config) for name in POLICIES}
    alt_rows = {name: change_row(np.concatenate(alt_values[name]), config) for name in POLICIES}
    primary = null_rows["rank"]
    nonzero_release = primary["alarms"] + alt_rows["rank"]["after_change"] + alt_rows["rank"]["early"] > 0
    within = primary["ev_upper_onesided"] <= config["alpha"]
    assert within == (primary["alarms"] <= ACCEPT_MAX)
    risk_verdict = (
        "within_budget" if within else "above_budget" if primary["ev_lower_onesided"] > config["alpha"] else "uncertain"
    )
    return {
        "null": null_rows,
        "alternative": alt_rows,
        "cohorts": cohort_rows,
        "engineering": "PASS",
        "statistical_risk_verdict": risk_verdict,
        "nonzero_rank_release": nonzero_release,
        "overall": "PASS" if within and nonzero_release else "NOT_ACCEPTED",
        "k100": {"status": "insufficient_reference", "q": 0.0005, "rank_floor": 1 / 300},
    }


def audit(config):
    check_freeze()
    started = time.perf_counter()
    records = {}
    for cohort in config["cohorts"]:
        records[cohort] = (collect(config, cohort, False), collect(config, cohort, True))
        print(f"Cohort {cohort} trajectories complete.", flush=True)
    summary = summarize(config, records)
    for cohort, (null, alt) in records.items():
        with (RESULTS / f"cohort-{cohort}.npz").open("xb") as stream:
            np.savez_compressed(stream, **{**null, **{f"alt_{name}": value for name, value in alt.items()}})
    save_json(RESULTS / "summary.json", summary)
    save_json(
        RESULTS / "timing.json",
        {"audit_wall_seconds": time.perf_counter() - started, "peak_working_set_mib": peak_mib()},
    )
    print(
        f"Engineering {summary['engineering']}; risk {summary['statistical_risk_verdict']}; {summary['overall']}.",
        flush=True,
    )


def confirm(config):
    check_freeze()
    RESULTS.mkdir(exist_ok=False)
    started = time.perf_counter()
    started_at = local_time()
    child = [sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--_audit"]
    state = "STOP"
    detail = "incomplete"
    returncode = None
    try:
        with (RESULTS / "stdout.log").open("xb") as log:
            try:
                child_result = subprocess.run(
                    child,
                    check=False,
                    input=b"E148 watchdog parent\n",
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=config["compute_cap_seconds"],
                )
                returncode = child_result.returncode
                detail = f"exit code {returncode}"
                state = "complete" if returncode == 0 else "STOP"
            except subprocess.TimeoutExpired:
                detail = "watchdog exceeded 1200 seconds; audit process killed"
    finally:
        save_json(
            RESULTS / "status.json",
            {
                "state": state,
                "detail": detail,
                "child_exit_code": returncode,
                "started_at": started_at,
                "finished_at": local_time(),
                "watchdog_wall_seconds": time.perf_counter() - started,
                "command": COMMAND,
                "child_argv": child,
                "freeze_sha256": sha256(HERE / "freeze.json"),
                "artifact_sha256": {path.name: sha256(path) for path in sorted(RESULTS.iterdir())},
            },
        )
    print(f"{state}: {detail}", flush=True)
    if state != "complete":
        raise SystemExit(1)


def verify(config):
    check_freeze()
    status = load_json(RESULTS / "status.json")
    assert status["state"] == "complete" and status["child_exit_code"] == 0
    assert status["freeze_sha256"] == sha256(HERE / "freeze.json")
    expected = {"stdout.log", "summary.json", "timing.json"} | {f"cohort-{cohort}.npz" for cohort in config["cohorts"]}
    assert set(status["artifact_sha256"]) == expected
    assert all(sha256(RESULTS / name) == digest for name, digest in status["artifact_sha256"].items())
    records = {}
    for cohort in config["cohorts"]:
        with np.load(RESULTS / f"cohort-{cohort}.npz", allow_pickle=False) as contents:
            assert set(contents.files) == set(FIELDS) | {f"alt_{name}" for name in FIELDS}
            records[cohort] = (
                {name: contents[name] for name in FIELDS},
                {name: contents[f"alt_{name}"] for name in FIELDS},
            )
    assert summarize(config, records) == load_json(RESULTS / "summary.json")
    print(
        "Verified frozen sources, artifact digests and all same-score decisions from stored scores; no simulation.",
        flush=True,
    )


def main():
    if not __debug__:
        raise RuntimeError("optimization would remove mandatory checks")
    parser = argparse.ArgumentParser()
    actions = parser.add_mutually_exclusive_group(required=True)
    for action in ("smoke", "freeze", "confirm", "verify"):
        actions.add_argument(f"--{action}", dest="action", action="store_const", const=action)
    actions.add_argument("--_audit", dest="action", action="store_const", const="audit", help=argparse.SUPPRESS)
    action = parser.parse_args().action
    if action == "audit":
        if len(sys.argv) != 2 or not RESULTS.is_dir() or sys.stdin.buffer.readline() != b"E148 watchdog parent\n":
            raise RuntimeError("audit must run through --confirm")
        if any(path.name != "stdout.log" for path in RESULTS.iterdir()) or not (RESULTS / "stdout.log").is_file():
            raise RuntimeError("audit result directory already used or not reserved")
    dispatch = {"smoke": smoke, "freeze": freeze, "confirm": confirm, "verify": verify, "audit": audit}
    dispatch[action](read_config())


if __name__ == "__main__":
    main()
