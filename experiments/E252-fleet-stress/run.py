"""Reproduce E252 with the same full parks and path checksums."""

import argparse
import hashlib
import json
import math
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

import numpy as np
from audit import tiny
from stress import CHANGED, DIRTY, HEALTHY, HERE, ORDER, park_batch

RAW = HERE / "results"
REPORT = HERE / "report"
SEEDS = (25211, 25212)
N = 40_000
EPS = 1e-8


def bounds(values, limit=1.0):
    n = len(values)
    mean = float(values.mean())
    sd = float(values.std(ddof=1))
    log = math.log(2 * 512 / 0.05)
    rad = math.sqrt(2 * log / n) * sd + 7 * limit * log / (3 * (n - 1)) + EPS
    return {"mean": mean, "sd": sd, "lo": max(0.0, mean - rad), "hi": min(limit, mean + rad)}


def summarize(data, j):
    # Columns: false, all, no bank, too short, timely, denied U, Q releases, early.
    v, reports, blocked, short, hits, missed, dirty, early = data.T
    result = {
        "EV": bounds(v, 100),
        "truncated_3": bounds(np.minimum(v, 3), 3),
        "FDR": bounds(v / np.maximum(1, reports)),
        "P_V_ge_3": bounds(v >= 3),
        "blocked": bounds(blocked / 100),
        "short": bounds(short / 100),
        "V_histogram": np.bincount(v).tolist(),
        "total_reports": int(reports.sum()),
    }
    result["EV"]["lo"] = max(result["EV"]["lo"], result["truncated_3"]["lo"])
    if DIRTY[j].any():
        result.update(Q_reports=bounds(dirty, 2), EV_if_Q_healthy=bounds(v + dirty, 100))
    if CHANGED[j].any():
        result.update(
            timely=bounds(hits / 10),
            blocked_U=bounds(missed / 10),
            early_U=bounds(early / 10),
            hits_histogram=np.bincount(hits, minlength=11).tolist(),
        )
    return result


def simulate(seed, n, pilot=False):
    rng = np.random.default_rng([seed, 0])
    dates = np.random.default_rng([seed, 1]).integers(1, 530, size=n, dtype=np.int64)
    digest = hashlib.sha256()
    draws_hash = hashlib.sha256()
    data = np.empty((n, len(ORDER), 8), np.int16)
    gap_min = 1e10
    total_selected = 0
    start = perf_counter()
    for lo in range(0, n, 80):
        idx = slice(lo, lo + 80)
        s = dates[idx]
        draws = rng.integers(1000, size=(len(s), 100, 1440), dtype=np.uint16)
        draws_hash.update(draws)
        bins, times, count, gap = park_batch(draws, s, pilot)
        total_selected += count
        gap_min = min(gap, gap_min)
        digest.update(bins)
        digest.update(times)
        released = times > 0
        early = times < s[:, None, None]
        timely = (~early) & (times < s[:, None, None] + 192)
        for k, event in enumerate(
            (
                released & HEALTHY,
                released,
                bins < 0,
                bins == -2,
                timely & CHANGED,
                (bins < 0) & CHANGED,
                released & DIRTY,
                released & early & CHANGED,
            )
        ):
            data[idx, :, k] = event.sum(axis=2)
        if (lo + len(s)) % 8000 == 0:
            print(seed, lo + len(s), round(perf_counter() - start, 1), flush=True)
    return {
        "seed": seed,
        "n": n,
        "draws_sha256": draws_hash.hexdigest(),
        "dates_sha256": hashlib.sha256(dates).hexdigest(),
        "bins_stops_sha256": digest.hexdigest(),
        "selected": total_selected,
        "min_relative_gap": gap_min,
        "cases": {name: summarize(data[:, j], j) for j, name in enumerate(ORDER)},
    }


def decision(cases):
    if all(c["EV"]["lo"] > 0.05 for c in cases):
        return "уровень нарушен"
    if all("timely" in c and c["timely"]["hi"] < 0.8 for c in cases):
        return "мощность ниже цели"
    if all(c["EV"]["hi"] <= 0.05 and ("timely" not in c or c["timely"]["lo"] >= 0.8) for c in cases):
        return "поддержан"
    return "не определён"


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def store(file, data, verify):
    if file.exists() or verify:
        if file.read_bytes() != data:
            raise ValueError(f"{file.name} differs")
        return
    file.parent.mkdir(exist_ok=True, parents=True)
    with file.open("xb") as f:
        f.write(data)


def report(summary):
    lines = [
        "# E252. Совместные парки",
        "",
        "[Протокол](../README.md) · [Интервалы и гистограммы](summary.json)",
        "",
        "Два сида по 40 000 парков в каждой строке. Вероятности в долях, E[V] в заявках.",
        "",
        "| Фон | E[V] | FDR | P(V≥3) | Доля без допуска | Успех U | Перенос |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for key in ORDER:
        cases = [item["cases"][key] for item in summary["series"]]
        values = [
            " / ".join(f"{r[k]['mean']:.5f}" for r in cases) if k in cases[0] else "—"
            for k in ("EV", "FDR", "P_V_ge_3", "blocked", "timely")
        ]
        lines.append(" | ".join(["| " + key, *values, summary["verdicts"][key] + " |"]))
    lines.extend(["", "При двух ранее изменённых адресах Q их заявки исключены из V и входят в знаменатель FDR."])
    for key in ("two_Q", "two_Q_U"):
        count = " / ".join(f"{r['cases'][key]['EV_if_Q_healthy']['mean']:.5f}" for r in summary["series"])
        lines.append(f"Если считать Q штатными, среднее V в {key} равно {count}.")
    lines += [
        "",
        "Интервалы учитывают зависимость внутри парка. Для нижней оценки E[V] также использовано усечение V на трёх.",
        "Неопределённость прямой оценки не меняет вывода E251 при выполнении его предпосылок.",
        "Варианты используют общие случайные числа. Число независимых парков по вариантам не суммируется.",
    ]
    return ("\n".join(lines) + "\n").encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot-only", action="store_true")
    args = parser.parse_args()
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("<!-- RESULT -->")[0].strip() + "\n"
    store(RAW / "protocol.md", protocol.encode(), args.verify)
    audit = {"tiny": tiny(), "pilot": simulate(25201, 20, True)}
    store(RAW / "checks.json", encode(audit), args.verify)
    print("Tiny and pilot checks passed", flush=True)
    if args.pilot_only:
        return
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(simulate, seed, N) for seed in SEEDS]
        series = []
        for seed, job in zip(SEEDS, jobs, strict=True):
            result = job.result()
            store(RAW / f"main-{seed}.json", encode(result), args.verify)
            series.append(result)
    summary = {
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "series": series,
        "verdicts": {name: decision([r["cases"][name] for r in series]) for name in ORDER},
    }
    store(REPORT / "summary.json", encode(summary), args.verify)
    store(REPORT / "REPORT.md", report(summary), args.verify)
    print(report(summary).decode())


if __name__ == "__main__":
    main()
