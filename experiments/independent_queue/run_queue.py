"""Detached, resumable queue. A manifest pins code, environment and every task."""

import argparse
import ctypes
import hashlib
import importlib.metadata
import json
import multiprocessing as mp
import os
import sys
import time
import traceback
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import engine
import numpy as np


def atomic_replace(tmp, path):
    deadline = time.monotonic() + 15
    while True:
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.1)


def atomic_json(path, value):
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    atomic_replace(tmp, path)


def manifest():
    paths = list((ROOT / "fleetcal").rglob("*.py")) + list(HERE.glob("*.py"))
    paths += [ROOT / "experiments" / folder / "README.md" for folder in engine.FOLDERS.values()]
    paths += [ROOT / "pyproject.toml", HERE / "run.cmd"]
    return {
        "tasks": engine.tasks(),
        "python": sys.version,
        "versions": {p: importlib.metadata.version(p) for p in ("numpy", "scipy", "numba", "river", "matplotlib")},
        "files": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)},
    }


def result_path(task, smoke=False):
    folder = "smoke" if smoke else "results"
    return ROOT / "experiments" / engine.FOLDERS[task["group"]] / folder / f"{task['cid']}_{task['chunk']:04d}.npz"


def valid_result(path, task, digest):
    with np.load(path, allow_pickle=False) as data:
        if str(data["task"]) != engine.canonical(task) or str(data["manifest"]) != digest:
            raise ValueError(f"Metadata mismatch: {path}")
        cfg = task["cfg"]
        shape = (task["reps"], len(engine.variants(cfg)), engine.channels(cfg), len(engine.detector_indices(cfg)))
        nq = engine.probabilities(cfg).shape[1]
        shapes = {
            "maxima": shape,
            "hits": shape + (nq,),
            "loss_before_alarm": shape + (nq,),
            "changed": (task["reps"], cfg["k"]),
            "tau": (task["reps"],),
            "extra_loss": (task["reps"], cfg["k"]),
            "baseline_delta": (task["reps"],),
        }
        for field, expected in shapes.items():
            if data[field].shape != expected or not np.isfinite(data[field]).all():
                raise ValueError(f"Invalid {field}: {path}")
        if not np.all((data["hits"] >= 0) & (data["hits"] <= engine.H)):
            raise ValueError(f"Invalid hits: {path}")
        if not np.all(np.isin(data["tau"], [engine.TAU, engine.H])):
            raise ValueError(f"Invalid tau: {path}")
        if data["variants"].tolist() != list(engine.variants(cfg)) or data["detectors"].tolist() != [
            engine.NAMES[d] for d in engine.detector_indices(cfg)
        ]:
            raise ValueError(f"Invalid labels: {path}")
        if not np.array_equal(data["changed"], data["extra_loss"] > 0):
            raise ValueError(f"Invalid change labels: {path}")
        if not np.all(data["extra_loss"] >= 0) or not np.all(data["loss_before_alarm"] >= 0):
            raise ValueError(f"Negative injected losses: {path}")
        if cfg["stage"] == "train" and not np.all(data["hits"] == engine.H):
            raise ValueError(f"Train must not use thresholds: {path}")


def build_thresholds(tasks, digest, smoke):
    for base in engine.bases():
        for cohort in (0, 1):
            cfg = dict(base, cohort=cohort)
            selected = [
                t
                for t in tasks
                if t["cfg"]["base"] == cfg["base"] and t["cfg"]["cohort"] == cohort and t["cfg"]["stage"] == "train"
            ]
            arrays, fingerprints = [], []
            for task in selected:
                path = result_path(task, smoke)
                valid_result(path, task, digest)
                fingerprints.append(hashlib.sha256(path.read_bytes()).hexdigest())
                with np.load(path, allow_pickle=False) as data:
                    arrays.append(data["maxima"])
            values = engine.thresholds_from_max(np.concatenate(arrays), engine.probabilities(cfg))
            if not smoke and not np.isfinite(values).all():
                raise ValueError("Insufficient training for finite thresholds")
            path = engine.threshold_path(cfg, smoke)
            path.parent.mkdir(exist_ok=True)
            provenance = engine.canonical(fingerprints)
            if path.exists() and not smoke:
                with np.load(path, allow_pickle=False) as data:
                    if (
                        str(data["manifest"]) != digest
                        or str(data["provenance"]) != provenance
                        or not np.array_equal(data["thresholds"], values)
                    ):
                        raise ValueError(f"Threshold cache differs: {path}")
            else:
                tmp = path.with_suffix(".tmp")
                with tmp.open("wb") as f:
                    np.savez_compressed(f, thresholds=values, manifest=digest, provenance=provenance)
                atomic_replace(tmp, path)


def worker(args):
    task, digest, smoke = args
    start = time.perf_counter()
    try:
        out = engine.run_task(task, smoke=smoke)
        for key, array in out.items():
            if np.issubdtype(array.dtype, np.number) and not np.isfinite(array).all():
                raise ValueError(f"Nonfinite {key}")
        path = result_path(task, smoke)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(
                f, **out, task=engine.canonical(task), manifest=digest, elapsed=time.perf_counter() - start
            )
        atomic_replace(tmp, path)
        valid_result(path, task, digest)
        return {"ok": True, "task": task, "seconds": time.perf_counter() - start}
    except Exception:  # noqa: BLE001 -- retain traceback; parent records failure and returns nonzero
        return {"ok": False, "task": task, "error": traceback.format_exc()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    HERE.mkdir(exist_ok=True)
    # OS lock is released automatically after a crash; stale files cannot block resume.
    lock = (HERE / ("smoke.lock" if args.smoke else "queue.lock")).open("a+b")
    if os.name == "nt":
        import msvcrt

        lock.seek(0)
        if not lock.read(1):
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        from ctypes import wintypes

        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        kernel.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise ctypes.WinError()
    current = manifest()
    digest = hashlib.sha256(engine.canonical(current).encode()).hexdigest()
    tasks = current["tasks"]
    if args.smoke:
        tasks = [
            dict(
                t,
                reps=32 if t["cfg"]["stage"] == "train" else 2,
                cfg=dict(t["cfg"]),
            )
            for t in tasks
            if t["chunk"] == 0
        ]
    else:
        path = HERE / "manifest.json"
        if path.exists() and json.loads(path.read_text(encoding="utf-8")) != current:
            raise RuntimeError("Code/protocol/environment changed. Restore pinned files before resuming.")
        archive = HERE / "source_snapshot.zip"
        if not archive.exists():
            temporary = HERE / "source_snapshot.tmp"
            with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as z:
                for rel in current["files"]:
                    z.write(ROOT / rel, rel)
            atomic_replace(temporary, archive)
        with zipfile.ZipFile(archive) as z:
            for rel, expected in current["files"].items():
                if hashlib.sha256(z.read(rel.replace("\\", "/"))).hexdigest() != expected:
                    raise RuntimeError(f"Snapshot mismatch: {rel}")
        if not path.exists():
            atomic_json(path, current)
    log_path = HERE / ("smoke.log" if args.smoke else "progress.log")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S %z") + " " + msg
        print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")

    pending = []
    for task in tasks:
        path = result_path(task, args.smoke)
        if path.exists() and not args.smoke:
            valid_result(path, task, digest)
        else:
            pending.append(task)
    done, failed = len(tasks) - len(pending), 0
    status_path = HERE / ("smoke_status.json" if args.smoke else "status.json")

    def status(state):
        atomic_json(
            status_path,
            {
                "state": state,
                "pid": os.getpid(),
                "workers": args.workers,
                "total": len(tasks),
                "completed": done,
                "failed": failed,
                "updated": time.strftime("%Y-%m-%d %H:%M:%S %z"),
                "manifest": digest,
            },
        )

    log(f"START pid={os.getpid()} workers={args.workers} saved={done}/{len(tasks)}")
    status("running")
    for stage in ("train", "eval"):
        if stage == "eval":
            build_thresholds(tasks, digest, args.smoke)
        stage_tasks = [t for t in pending if t["cfg"]["stage"] == stage]
        log(f"STAGE {stage} pending={len(stage_tasks)}")
        with mp.get_context("spawn").Pool(args.workers, maxtasksperchild=30) as pool:
            for result in pool.imap_unordered(worker, ((t, digest, args.smoke) for t in stage_tasks)):
                if result["ok"]:
                    done += 1
                    t = result["task"]
                    log(
                        f"DONE {done}/{len(tasks)} {stage} {t['group']} {t['cid']} chunk={t['chunk']} seconds={result['seconds']:.1f}"
                    )
                else:
                    failed += 1
                    log("ERROR " + json.dumps(result, ensure_ascii=False))
                status("running")
        if failed:
            status("failed")
            return 1
    log(f"END completed={done}/{len(tasks)} failed={failed}")
    if not args.smoke and not failed:
        import summary as summarize

        try:
            summarize.main()
        except Exception:  # noqa: BLE001 -- leave an explicit failed-summary status for detached users
            status("summary_failed")
            log(traceback.format_exc())
            return 1
    status("failed" if failed else "complete")
    return 1 if failed else 0


if __name__ == "__main__":
    mp.freeze_support()
    sys.exit(main())
