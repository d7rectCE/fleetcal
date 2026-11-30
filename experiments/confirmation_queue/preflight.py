"""Bounded prelaunch checks only. Never calls the full queue."""

import argparse
import json
import multiprocessing as mp
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = HERE / "preflight"
for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "NUMBA_NUM_THREADS",
):
    os.environ[variable] = "1"
_cache_path = str(OUTPUT / "nc")
os.environ["NUMBA_CACHE_DIR"] = ("\\\\?\\" + _cache_path) if os.name == "nt" else _cache_path
os.environ["MPLCONFIGDIR"] = str(OUTPUT / "matplotlib_cache")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True


def save(name, data):
    from confirmation_runner import atomic_json

    atomic_json(OUTPUT / name, data)


def bounded_subprocess(arguments, seconds, label):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    begun = time.perf_counter()
    with (
        (OUTPUT / f"{label}.stdout.log").open("w", encoding="utf-8") as stdout,
        (OUTPUT / f"{label}.stderr.log").open("w", encoding="utf-8") as stderr,
    ):
        proc = subprocess.Popen(arguments, cwd=ROOT, stdout=stdout, stderr=stderr, env=os.environ.copy())
        timed_out = False
        try:
            code = proc.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            # Only this owned subprocess tree; venv launcher otherwise leaves base Python alive on Windows.
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], check=False, capture_output=True)
            else:
                proc.kill()
            proc.wait(timeout=10)
            code = 124
    record = {
        "command": arguments,
        "exit_code": code,
        "timed_out": timed_out,
        "wall_seconds_including_startup": time.perf_counter() - begun,
        "limit_seconds": seconds,
        "threads": {
            v: os.environ[v]
            for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS")
        },
    }
    save(f"{label}_execution.json", record)
    print(json.dumps(record, indent=2), flush=True)
    return code


def pilot_warmup():
    import confirmation_engine as engine

    task = engine.tasks()[0]
    task = dict(task, cfg=dict(task["cfg"], b=8), reps=1, purpose="pilot_warmup")
    engine.run_task(task)


def pilot_work(task):
    import confirmation_engine as engine

    begin = time.perf_counter()
    out = engine.run_task(task)
    return {
        "dgp": task["cfg"]["dgp"],
        "scale": task["cfg"]["scale"],
        "task": task,
        "direct_seconds": float(out["scheme_seconds"][0, 0]),
        "latent_seconds": float(out["scheme_seconds"][0, 1]),
        "repeat_seconds": float(out["repeat_seconds"][0]),
        "task_seconds": time.perf_counter() - begin,
        "shape": list(out["p"].shape),
        "pid": os.getpid(),
    }


def pilot_child():
    begun = time.perf_counter()
    import confirmation_engine as engine
    from confirmation_runner import compute_hashes

    # One full-size repeat for each of the three scenarios per DGP, prespecified; no outcome-based selection.
    plan = [dict(t, reps=1, purpose="pilot") for t in engine.tasks() if t["chunk"] == 0 and t["cohort"] == 0]
    before = compute_hashes()
    with mp.get_context("spawn").Pool(3, initializer=pilot_warmup) as pool:
        rows = list(pool.imap_unordered(pilot_work, plan))
    rows.sort(key=lambda r: (r["dgp"], r["scale"]))
    slow = {dgp: max(r["repeat_seconds"] for r in rows if r["dgp"] == dgp) for dgp in ("ar1_t3", "arma11_t3")}
    mean = {dgp: sum(r["repeat_seconds"] for r in rows if r["dgp"] == dgp) / 3 for dgp in slow}
    # Frozen before pilot: worst of three for each DGP, +20% and 180s startup/checkpoint reserve.
    upper = (1.20 * sum(v * 12000 for v in slow.values()) / 3 + 180) / 3600
    central = sum(v * 12000 for v in mean.values()) / 3 / 3600
    record = {
        "completed": True,
        "duration_policy": "forecast_only_no_hard_deadline",
        "full_run_started": False,
        "workers": 3,
        "full_repeats_measured": len(rows),
        "per_dgp": 3,
        "samples": rows,
        "compute_hashes": before,
        "measured_wall_including_JIT": time.perf_counter() - begun,
        "seconds_per_repeat_max_by_dgp": slow,
        "seconds_per_repeat_mean_by_dgp": mean,
        "predicted_wall_hours_central": central,
        "predicted_wall_hours_upper": upper,
        "prediction_rule": "1.20 * sum_DGP(12000 * max_of_three_full_repeat_seconds) / 3 workers + 180 seconds",
        "limitation": "Small timing sample with three concurrent workers; conservative engineering estimate, not a probabilistic guarantee.",
        "scientific_outcomes_saved_or_used": False,
    }
    if compute_hashes() != before:
        raise ValueError("Computation sources changed during pilot")
    save("pilot.json", record)
    print(json.dumps(record, indent=2), flush=True)
    return 0


def smoke_child():
    import confirmation_engine as engine
    import confirmation_runner as runner
    import confirmation_summary as summary

    plan = [dict(t, cfg=dict(t["cfg"], b=32), reps=1, purpose="smoke") for t in engine.tasks() if t["chunk"] == 0]
    pinned = dict(runner.manifest(), tasks=plan, mode="smoke_not_evaluation")
    digest = runner.manifest_digest(pinned)
    save("smoke_manifest.json", pinned)
    for task in plan:
        runner.worker((task, digest, True))
    summary.export(pinned, OUTPUT / "smoke_report", path_for=lambda t: runner.result_path(t, smoke=True))
    save("smoke.json", {"completed": len(plan), "expected": 12, "purpose": "smoke", "full_run_started": False})
    print("12/12 smoke parts and numerical summary complete; no evaluation data written", flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for flag in ("tests", "targeted-tests", "smoke", "pilot", "smoke-child", "pilot-child"):
        mode.add_argument(f"--{flag}", action="store_true")
    args = parser.parse_args()
    if args.tests or args.targeted_tests:
        return bounded_subprocess(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                "-m",
                "pytest",
                "tests/test_confirmation_queue.py" if args.targeted_tests else "tests",
                "-q",
                "-p",
                "no:cacheprovider",
                "--basetemp",
                str(OUTPUT / "pytest_tmp"),
            ],
            290,
            "targeted_tests" if args.targeted_tests else "tests",
        )
    if args.smoke:
        return bounded_subprocess(
            [sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--smoke-child"], 290, "smoke"
        )
    if args.pilot:
        return bounded_subprocess(
            [sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--pilot-child"], 1180, "pilot"
        )
    return pilot_child() if args.pilot_child else smoke_child()


if __name__ == "__main__":
    mp.freeze_support()
    sys.exit(main())
