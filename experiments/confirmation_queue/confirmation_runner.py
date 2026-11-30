"""Prepare E01P; full run needs a separate coordinator approval tied to manifest."""

import argparse
import ctypes
import hashlib
import importlib.metadata
import json
import multiprocessing as mp
import os
import platform
import sys
import time
import traceback
import zipfile
from pathlib import Path

import confirmation_engine as engine
import numpy as np

HERE, ROOT = engine.HERE, engine.ROOT
EXPERIMENT = ROOT / "experiments" / "E01P-latent-calibration"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f".{os.getpid()}.tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temporary, path)


def source_paths():
    return sorted(
        [
            *HERE.glob("*.py"),
            *HERE.glob("*.md"),
            *HERE.glob("*.ps1"),
            EXPERIMENT / "README.md",
            ROOT / "docs" / "project" / "briefs" / "2026-11-16-E01P-preparation.md",
            ROOT / "tests" / "test_confirmation_queue.py",
            ROOT / "experiments" / "mechanism_queue" / "mechanism_engine.py",
            *list((ROOT / "fleetcal").glob("*.py")),
            ROOT / "pyproject.toml",
            ROOT / "uv.lock",
        ]
    )


def manifest():
    plan = engine.tasks()
    return {
        "schema": 1,
        "experiment": "E01P",
        "base_seed": engine.BASE_SEED,
        "tasks": plan,
        "seed_guards": engine.validate_seed_plan(plan),
        "python": sys.version,
        "platform": platform.platform(),
        "versions": {p: importlib.metadata.version(p) for p in ("numpy", "scipy", "numba", "river", "pytest")},
        "files": {str(p.relative_to(ROOT)).replace("\\", "/"): file_hash(p) for p in source_paths()},
        "workers_max": 3,
        "threads_per_worker": 1,
        "duration_policy": "forecast_only_no_hard_deadline",
        "duration_policy_amended": "2026-11-16",
        "acceptance": {
            "q_primary": 0.005,
            "arm": "latent_margin2",
            "detector": "cusum_0.25",
            "CP_one_sided_confidence": 0.975,
            "P1_upper_max": 0.005,
            "P2_lower_min": 0.5,
            "P2_scale": 1.5,
            "per_family_two_cell_joint_confidence": 0.95,
        },
    }


def manifest_digest(value):
    return hashlib.sha256(engine.canonical(value).encode()).hexdigest()


def compute_hashes():
    paths = [
        HERE / "confirmation_engine.py",
        ROOT / "experiments" / "mechanism_queue" / "mechanism_engine.py",
        *list((ROOT / "fleetcal").glob("*.py")),
    ]
    return {str(p.relative_to(ROOT)).replace("\\", "/"): file_hash(p) for p in paths}


def prepare():
    pinned = manifest()
    path = HERE / "manifest.json"
    if path.exists():
        require(
            json.loads(path.read_text(encoding="utf-8")) == pinned, "Existing manifest changed; review before repinning"
        )
    else:
        atomic_json(path, pinned)
    snapshot = HERE / "source_snapshot.zip"
    if not snapshot.exists():
        temp = HERE / "source_snapshot.tmp"
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as archive:
            for rel in pinned["files"]:
                archive.write(ROOT / rel, rel)
        os.replace(temp, snapshot)
    verify_snapshot(pinned)
    result = {
        "state": "prepared_not_launched",
        "manifest": manifest_digest(pinned),
        "source_snapshot_sha256": file_hash(snapshot),
        "seed_guards": pinned["seed_guards"],
        "independent_prelaunch_review": "pending",
        "full_run_started": False,
    }
    atomic_json(HERE / "preparation.json", result)
    return result


def verify_snapshot(pinned):
    require(manifest() == pinned, "Current sources/environment/tasks differ from pinned manifest")
    with zipfile.ZipFile(HERE / "source_snapshot.zip") as archive:
        require(archive.testzip() is None, "Corrupt source snapshot")
        require(set(archive.namelist()) == set(pinned["files"]), "Snapshot member mismatch")
        for rel, digest in pinned["files"].items():
            require(hashlib.sha256(archive.read(rel)).hexdigest() == digest, f"Snapshot mismatch: {rel}")


def result_path(task, smoke=False):
    base = HERE / "preflight" / "smoke" if smoke else EXPERIMENT / "results"
    return base / f"{task['cid']}_c{task['cohort']}_{task['chunk']:04d}.npz"


def validate_payload(data, task, digest):
    r, c = task["reps"], task["cfg"]
    shapes = {
        "p": (r, 3, 2),
        "observed_max": (r, 2),
        "thresholds": (r, 3, 2, 2),
        "hits": (r, 3, 2, 2),
        "exceedance_counts": (r, 2, 2),
        "bootstrap_limits": (r, 2, 2, 2),
        "fit_diagnostics": (r, 2, 8),
        "seed_words": (r, 8),
        "bootstrap_seed": (r,),
        "scheme_seconds": (r, 2),
        "repeat_seconds": (r,),
        "tau": (r,),
        "variants": (3,),
        "det_names": (2,),
        "fit_fields": (8,),
        "levels": (2,),
        "task": (),
        "manifest": (),
        "elapsed": (),
    }
    require(set(data) == set(shapes), "Unexpected result fields")
    for key, shape in shapes.items():
        require(data[key].shape == shape, f"Shape {key}")
        if key not in {"task", "manifest", "variants", "det_names", "fit_fields"}:
            require(data[key].dtype.kind in "fiu", f"Dtype {key}")
            require(
                np.all(np.isfinite(data[key]) | ((data[key] == np.inf) & (key == "thresholds"))), f"Nonfinite {key}"
            )
    require(str(data["task"]) == engine.canonical(task) and str(data["manifest"]) == digest, "Metadata mismatch")
    require(data["variants"].tolist() == list(engine.VARIANTS), "Variant labels")
    require(data["det_names"].tolist() == [s.name for s in engine.SPECS], "Detector labels")
    require(data["fit_fields"].tolist() == list(engine.FIT_FIELDS), "Fit labels")
    require(np.array_equal(data["levels"], engine.LEVELS), "Levels")
    p, counts, hits = data["p"], data["exceedance_counts"], data["hits"]
    require(np.all((counts >= 0) & (counts <= c["b"]) & (counts == np.rint(counts))), "Exceedance counts")
    require(np.array_equal(p[:, :2], (1.0 + counts) / (c["b"] + 1)), "p/count/grid mismatch")
    require(np.array_equal(p[:, 2], np.minimum(1, 2 * p[:, 1])), "Margin mismatch")
    require(np.all((p > 0) & (p <= 1)), "p range")
    require(np.all((hits >= 0) & (hits <= c["h"]) & (hits == np.rint(hits))), "Hit range")
    require(
        np.array_equal(hits < c["h"], p[:, :, None, :] <= np.array(engine.LEVELS)[None, None, :, None]),
        "p/hit mismatch",
    )
    require(
        np.array_equal(data["observed_max"][:, None, None, :] >= data["thresholds"], hits < c["h"]),
        "Maximum/cutoff/hit mismatch",
    )
    require(np.all(hits[:, 2] >= hits[:, 1]), "Margin adds earlier alarms")
    require(np.all(data["thresholds"][:, 2] >= data["thresholds"][:, 1]), "Margin cutoff order")
    require(np.all(data["tau"] == c["tau"]), "tau mismatch")
    require(np.all(data["bootstrap_limits"][:, :, 0] <= data["bootstrap_limits"][:, :, 1]), "Bootstrap limits")
    fit = data["fit_diagnostics"]
    require(np.all((fit[:, :, 2] >= 0) & (fit[:, :, 2] <= 10) & (fit[:, :, 2] == np.rint(fit[:, :, 2]))), "AR order")
    require(np.all(fit[:, :, 1] > 0) and np.all(fit[:, :, 3] >= 0), "Fit sd/radius")
    require(np.all(fit[:, 0, 4] == 0) and np.array_equal(fit[:, 1, 4], fit[:, 1, 3] >= 0.999), "Fit repairs")
    require(np.array_equal(fit[:, :, 5], np.clip(fit[:, :, 7], 2.1, 200)), "df clipping")
    require(np.all(fit[:, :, 6:] > 0), "Scale/df")
    require(
        np.all(data["scheme_seconds"] >= 0) and np.all(data["repeat_seconds"] >= data["scheme_seconds"].sum(axis=1)),
        "Timings",
    )
    require(float(data["elapsed"]) >= data["repeat_seconds"].sum() > 0, "Elapsed")
    for i in range(r):
        require(np.array_equal(data["seed_words"][i], engine.seed_material(task, i)), "Seed material")
        require(data["bootstrap_seed"][i] == engine.bootstrap_seed(task, i), "Bootstrap seed")


def valid_result(path, task, digest):
    with np.load(path, allow_pickle=False) as archive:
        validate_payload({k: archive[k] for k in archive.files}, task, digest)


def worker(payload):
    task, digest, smoke = payload
    start = time.perf_counter()
    out = engine.run_task(task)
    out.update(
        task=np.array(engine.canonical(task)), manifest=np.array(digest), elapsed=np.array(time.perf_counter() - start)
    )
    validate_payload(out, task, digest)
    path = result_path(task, smoke)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(f".{os.getpid()}.tmp")
    with temp.open("wb") as stream:
        np.savez_compressed(stream, **out)
    os.replace(temp, path)
    valid_result(path, task, digest)
    return {"task": task, "elapsed": time.perf_counter() - start}


def authorize(approval_path, pinned, workers):
    require(1 <= workers <= 3, "Workers must be 1..3")
    require(approval_path is not None and approval_path.is_file(), "Full launch needs later coordinator approval file")
    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    require(
        approval.get("authorized") is True and bool(approval.get("coordinator_message")),
        "Coordinator authorization missing",
    )
    require(approval.get("manifest") == manifest_digest(pinned), "Approval manifest mismatch")
    timing = json.loads((HERE / "preflight" / "pilot.json").read_text(encoding="utf-8"))
    require(timing["compute_hashes"] == compute_hashes(), "Pilot sources changed")
    require(timing["completed"] is True, "Pilot incomplete")
    # 2026-11-16 user amendment: duration is a forecast, not a launch gate.
    # Preserve historical pilot.json, including its now-unused budget_pass field.


def run(pinned, workers, approval_path):
    authorize(approval_path, pinned, workers)
    verify_snapshot(pinned)
    digest = manifest_digest(pinned)
    lock = (HERE / "queue.lock").open("a+b")
    if os.name == "nt":
        import msvcrt
        from ctypes import wintypes

        if not lock.tell():
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        kernel.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise ctypes.WinError()
        kernel.SetThreadExecutionState(0x80000001)
    tasks = pinned["tasks"]
    expected = {result_path(t) for t in tasks}
    require(set((EXPERIMENT / "results").glob("*.npz")) <= expected, "Unexpected result files")
    pending = []
    for task in tasks:
        path = result_path(task)
        if path.exists():
            valid_result(path, task, digest)
        else:
            pending.append(task)
    done = len(tasks) - len(pending)

    def status(state, error=None):
        record = {
            "state": state,
            "pid": os.getpid(),
            "workers": workers,
            "completed": done,
            "total": len(tasks),
            "manifest": digest,
            "updated": time.strftime("%Y-%m-%d %H:%M:%S %z"),
            "error": error,
        }
        atomic_json(HERE / "status.json", record)
        with (HERE / "progress.log").open("a", encoding="utf-8") as stream:
            stream.write(engine.canonical(record) + "\n")

    status("computing")
    try:
        with mp.get_context("spawn").Pool(workers, maxtasksperchild=30) as pool:
            for _ in pool.imap_unordered(worker, ((task, digest, False) for task in pending)):
                done += 1
                status("computing")
    except Exception:  # noqa: BLE001 -- persist traceback and fail the queue, never silently retry
        status("failed", traceback.format_exc())
        return 1
    status("summarizing")
    try:
        import confirmation_summary

        confirmation_summary.export(pinned, EXPERIMENT / "report")
    except Exception:  # noqa: BLE001 -- summary failure must remain explicit after successful computation
        status("summary_failed", traceback.format_exc())
        return 1
    status("complete")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--prepare", action="store_true")
    choice.add_argument("--run", action="store_true")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--approval-file", type=Path)
    args = parser.parse_args()
    if args.prepare:
        print(json.dumps(prepare(), indent=2))
        return 0
    pinned = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    return run(pinned, args.workers, args.approval_file)


if __name__ == "__main__":
    mp.freeze_support()
    sys.exit(main())
