"""Full-B timing, isolated from scientific results."""

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[var] = "1"
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import engine


def timed(task):
    start = time.perf_counter()
    result = engine.run_task(dict(task, reps=1))
    return {
        "group": task["group"],
        "cfg": task["cfg"],
        "seconds": time.perf_counter() - start,
        "shape": list(result["p"].shape),
    }


def main():
    selected = []
    seen = set()
    for t in engine.tasks():
        c = t["cfg"]
        key = (t["group"], c["kind"], c.get("noise"), c.get("k"))
        if key not in seen:
            seen.add(key)
            selected.append(t)
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(timed, selected))
    estimate = 0.0
    for t in engine.tasks():
        c = t["cfg"]
        row = next(
            r
            for r in rows
            if (r["group"], r["cfg"]["kind"], r["cfg"].get("noise"), r["cfg"].get("k"))
            == (t["group"], c["kind"], c.get("noise"), c.get("k"))
        )
        estimate += row["seconds"] * t["reps"]
    out = {"timings": rows, "serial_seconds": estimate, "hours_at_six": estimate / 6 / 3600}
    dest = Path(__file__).resolve().parent
    (dest / "timing.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (dest / "PREFLIGHT.md").write_text(
        "# Технический пилот\n\n"
        "Изолированный запуск: по одному наблюдению с полным B для каждого типа нагрузки, 6 процессов. "
        "Наблюдения не входят в научные результаты; меняются только число повторов и назначение запуска.\n\n"
        f"Линейная оценка полной очереди: {out['hours_at_six']:.1f} ч при 6 процессах. "
        "Это ориентир с компиляцией, без гарантии: скорость зависит от AR-порядка, нагрузки и температуры CPU. "
        "Разумный диапазон 0,7–1,5 от оценки. Сокращения сетки по итогам научных результатов нет.\n\n"
        "Подробные времена и формы массивов: timing.json. Счёт: 3400 частей; 90 000 периодов E01B, "
        "4200 парков E01C, 5000 периодов E01D.\n",
        encoding="utf-8",
    )
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
