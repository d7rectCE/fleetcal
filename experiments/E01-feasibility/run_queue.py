"""Очередь экспериментов с автосохранением.

Каждая часть повторов пишется в свой файл results/<exp>/<config>__cNNNN.npz через временный файл и
переименование, поэтому оборванный прогон не оставляет битых файлов. При перезапуске готовые
части пропускаются. В конце собирается отчёт.

    python -X utf8 run_queue.py --workers 3
    python -X utf8 run_queue.py --smoke        проверочный прогон в папке smoke/
"""

import argparse
import ctypes
import json
import multiprocessing as mp
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent


def result_path(root: Path, task: dict) -> Path:
    return root / task["exp"] / f"{task['id']}__c{task['chunk']:04d}.npz"


def worker_init():
    if os.name == "nt":
        ctypes.windll.kernel32.SetPriorityClass(
            ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000
        )


def execute(args):
    task, root = args
    import numpy as np

    from exps import run_task

    t0 = time.time()
    try:
        out = run_task(task)
    except Exception:  # noqa: BLE001 - ошибка одной части не должна останавливать очередь
        return task, time.time() - t0, traceback.format_exc()
    path = result_path(Path(root), task)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.npz")
    meta = dict(task, seconds=round(time.time() - t0, 2))
    np.savez_compressed(tmp, meta=np.array(json.dumps(meta)), **out)
    os.replace(tmp, path)
    return task, time.time() - t0, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    from exps import build_tasks

    tasks = build_tasks()
    root = HERE / ("smoke" if args.smoke else "results")
    if args.smoke:
        seen, small = set(), []
        for t in tasks:
            if t["id"] + t["exp"] not in seen:
                seen.add(t["id"] + t["exp"])
                small.append(dict(t, reps=2 if t["exp"] == "e5" else 6))
        tasks = small
    root.mkdir(parents=True, exist_ok=True)
    log = open(root / "progress.log", "a", encoding="utf8", buffering=1)  # noqa: SIM115

    def say(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        log.write(line + "\n")

    for p in root.rglob("*.tmp.npz"):
        p.unlink()
    pending = [t for t in tasks if not result_path(root, t).exists()]
    say(
        f"Задач всего {len(tasks)}, готово {len(tasks) - len(pending)}, в очереди {len(pending)}, процессов {args.workers}"
    )

    if (
        os.name == "nt"
    ):  # не давать системе уснуть, пока идёт счёт (экран может гаснуть)
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)

    weights = {
        "e1": 1.0,
        "e2": 1.0,
        "e3": 1.4,
        "e4": 0.7,
        "e5": 2.6,
        "e6": 1.2,
        "e8": 0.4,
    }
    total_w = sum(weights[t["exp"]] for t in pending) or 1.0
    done_w, start, done, failed = 0.0, time.time(), 0, 0
    ctx = mp.get_context("spawn")
    with ctx.Pool(args.workers, initializer=worker_init, maxtasksperchild=40) as pool:
        for task, secs, err in pool.imap_unordered(
            execute, [(t, str(root)) for t in pending], chunksize=1
        ):
            done += 1
            if err:
                failed += 1
                (root / "errors.log").open("a", encoding="utf8").write(
                    json.dumps(task) + "\n" + err + "\n"
                )
                say(
                    f"ОШИБКА {task['exp']} {task['id']} c{task['chunk']}: {err.strip().splitlines()[-1]}"
                )
                continue
            done_w += weights[task["exp"]]
            elapsed = time.time() - start
            eta = elapsed / done_w * (total_w - done_w)
            say(
                f"[{done}/{len(pending)}] {task['exp']} {task['id']} c{task['chunk']} {secs:.0f} с; "
                f"прошло {elapsed / 3600:.2f} ч, осталось ~{eta / 3600:.2f} ч"
            )
    say(f"Очередь пройдена: выполнено {done - failed}, ошибок {failed}. Собираю отчёт.")
    rep = subprocess.run(
        [sys.executable, "-X", "utf8", str(HERE / "report.py"), str(root)],
        capture_output=True,
        check=False,
        text=True,
    )
    say(
        "Отчёт: "
        + (rep.stdout.strip().splitlines() or ["?"])[-1]
        + (" " + rep.stderr[-500:] if rep.returncode else "")
    )
    if os.name == "nt":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    main()
