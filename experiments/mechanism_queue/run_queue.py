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
import mechanism_engine as engine
import numpy as np


def atomic_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def manifest():
    paths = list((ROOT / "fleetcal").rglob("*.py")) + list(HERE.glob("*.py"))
    paths += [ROOT / "experiments" / folder / "README.md" for folder in engine.FOLDERS.values()]
    paths += list((ROOT / "tests").glob("*.py")) + [ROOT / "pyproject.toml", HERE / "run.cmd"]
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
        if data["p"].shape[0] != task["reps"] or not np.isfinite(data["p"]).all():
            raise ValueError(f"Invalid result: {path}")
        p = data["p"]
        arms = {"E": 4, "F": 3, "G": 2, "H": 4}[task["group"]]
        if p.shape != (task["reps"], arms, 2) or not np.all((p > 0) & (p <= 1)):
            raise ValueError(f"Invalid p-value dimensions/range: {path}")
        for arm in range(arms):
            denominator = task["cfg"]["outer"] + 1 if task["group"] == "G" and arm == 1 else task["cfg"]["b"] + 1
            if not np.allclose(p[:, arm] * denominator, np.rint(p[:, arm] * denominator), atol=1e-9, rtol=0):
                raise ValueError(f"Invalid p-value grid: {path}")


def worker(args):
    task, digest, smoke = args
    start = time.perf_counter()
    try:
        out = engine.run_task(task)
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
        os.replace(tmp, path)
        valid_result(path, task, digest)
        return {"ok": True, "task": task, "seconds": time.perf_counter() - start}
    except Exception:  # noqa: BLE001 -- retain traceback; parent records failure and returns nonzero
        return {"ok": False, "task": task, "error": traceback.format_exc()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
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
            dict(t, reps=1, cfg=dict(t["cfg"], b=32, **({"outer": 7} if t["group"] == "G" else {})))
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
            os.replace(temporary, archive)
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
    with mp.get_context("spawn").Pool(args.workers, maxtasksperchild=30) as pool:
        for result in pool.imap_unordered(worker, ((t, digest, args.smoke) for t in pending)):
            if result["ok"]:
                done += 1
                t = result["task"]
                log(
                    f"DONE {done}/{len(tasks)} {t['group']} {t['cid']} chunk={t['chunk']} seconds={result['seconds']:.1f}"
                )
            else:
                failed += 1
                log("ERROR " + json.dumps(result, ensure_ascii=False))
            status("running")
    log(f"END completed={done}/{len(tasks)} failed={failed}")
    if not args.smoke and not failed:
        import mechanism_summary as summarize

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
