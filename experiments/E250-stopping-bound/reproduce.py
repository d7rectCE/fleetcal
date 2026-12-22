"""Reproduce E250. Run the exact checks and two pilots before either main seed."""

import argparse
import hashlib
import json
import math
import platform
import time
from pathlib import Path

import numba
import numpy as np
from bound import NULLS, PRICES, STEPS, evaluate, generate, tables
from test_bound import test_generator, test_tables, test_tiny

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "results"
REPORT = ROOT / "report"
SEEDS = (25011, 25012)
N = 100_000
SLACK = math.sqrt(math.log(24 / 0.05) / (2 * N))
NAMES = ("A", "B", "R3")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def put(path, data, verify):
    if verify or path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Writes would change {path.name}")
    else:
        with path.open("xb") as out:
            out.write(data)


def sample(seed, n, lookup):
    uniforms = np.random.default_rng(np.random.SeedSequence([seed, 0]))
    date_rng = np.random.default_rng(np.random.SeedSequence([seed, 1]))
    dates = date_rng.integers(1, 530, size=n, dtype=np.int64)
    values = np.empty((n, 3, 4))
    bits_hash = hashlib.sha256()
    for lo in range(0, n, 2000):
        ix = slice(lo, lo + 2000)
        s = dates[ix]
        x = generate(uniforms.integers(400, size=(len(s), 1440), dtype=np.int64), s)
        bits_hash.update(np.packbits(x, axis=1))
        for j, null in enumerate(NULLS):
            values[ix, j] = evaluate(x, s, null, lookup[j])
    return values, {"dates": digest(dates), "packed_bits": bits_hash.hexdigest(), "W": digest(values)}


def run(seed, n, lookup, verify):
    path = RAW / f"{'pilot' if n < N else 'main'}-{seed}.npy"
    then = time.perf_counter()
    values, hashes = sample(seed, n, lookup)
    if path.exists() or verify:
        if not np.array_equal(np.load(path, allow_pickle=False), values):
            raise ValueError(f"Different W for {seed}")
    else:
        with path.open("xb") as out:
            np.save(out, values, allow_pickle=False)
    print(f"{seed} {n} paths in {time.perf_counter() - then:.2f} s", flush=True)
    stats = {"n": n, "sha256": hashes}
    for j, name in enumerate(NAMES):
        means = [math.fsum(values[:, j, i]) / n for i in range(len(PRICES))]
        stats[name] = {"means": means}
        if n == N:
            upper = np.minimum(1, np.array(means) + PRICES / 2000 + SLACK + 1e-8)
            best = int(upper.argmin())
            stats[name].update(upper=upper.tolist(), best_price=int(PRICES[best]), bound=float(upper[best]))
    return stats


def report(summary):
    out = [
        "# E250. Ограничение через цену ожидания",
        "",
        "[Протокол и доказательство](../README.md) · [Числа](summary.json)",
        "",
        "| Нуль | Сид | c | Верх мощности |",
        "|---|---:|---:|---:|",
    ]
    for name in NAMES:
        for seed in SEEDS:
            item = summary["main"][seed][name]
            out.append(f"| {name} | {seed} | {item['best_price']} | {item['bound']:.8f} |")
    excluded = ", ".join(name for name, result in summary["excluded"].items() if result) or "нет"
    out += [
        "",
        (
            f"Цель 80% исключена на обоих сидах для следующих нулей — {excluded}. "
            "В остальных случаях вопрос достижимости по этому расчёту открыт. "
            "При R≠A парковый вывод предполагает фон из 99 независимых адресов R в обоих сценариях."
        ),
        "",
        (
            f"На сид по {N} траекторий U. Одновременная гарантия ≥95% на 24 границы "
            f"по Хёффдингу с добавкой {SLACK:.10f}, численным запасом 10⁻⁸ и c/2000. "
            "Мощность относится к первому выпуску за 192 факта от скрытого начала, "
            "в среднем по датам и равномерному адресу. Уровень выпускающего алгоритма здесь не оценивается."
        ),
        "",
        (
            "На малых деревьях полная обратная рекурсия с дробями не превысила точный верх. "
            "На обоих пилотах все вклады попали в [0,1]."
        ),
        "",
        "### Численные запасы",
        "",
        (
            "В binary64 для положительных произведений и сумм на ветви до 20 000 округлений "
            "относительная ошибка менее 3·10⁻¹². На ветви префикса меньше 1 440 отношений, "
            "в накопленной массе множества F меньше 18 529 таблиц, у каждой до 191 рёбер. "
            "Вероятность отдельного будущего слова не меньше 0,06¹⁹¹. "
            "Отношения R/A по одному ребру лежат в [15/17,4/3], R/Q в [1/3,17/11]. "
            "При делении на Q(F) цена уже не превосходит 2(1+191·3¹⁹¹), Q(F)≥0,18¹⁹¹. "
            "Значимые массы остаются в нормальном диапазоне. При выборе F по поисковой таблице "
            "любое непустое множество даёт допустимый верх. "
            "Для X=Pₖ и Y=Pₖ₋ₕ имеем 0≤Y≤X. При ε=10⁻⁸ прибавка εX к вычисленной разности X−Y "
            "покрывает абсолютные ошибки обоих слагаемых и вычитания. "
            "Множитель 1−ε на цене и 1+ε на вычитаемой массе и знаменателе "
            "покрывают оставшиеся ошибки в сторону уменьшения порога. Отрицательные пороги заменяются нулём. "
            "Округление 1−min и суммирование math.fsum покрывает итоговый запас 10⁻⁸."
        ),
    ]
    return ("\n".join(out) + "\n").encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot-only", action="store_true")
    args = parser.parse_args()
    if not args.verify:
        RAW.mkdir(exist_ok=True)
        REPORT.mkdir(exist_ok=True)
    protocol = (ROOT / "README.md").read_bytes().split(b"\n<!-- RESULT -->")[0]
    put(RAW / "protocol.md", protocol, args.verify)
    test_tables()
    test_generator()
    test_tiny()
    lookup = [tables(row) for row in NULLS]
    pilot = {seed: run(seed, 100, lookup, args.verify) for seed in (25001, 25002)}
    put(RAW / "pilot.json", encode(pilot), args.verify)
    if args.pilot_only:
        return
    results = {seed: run(seed, N, lookup, args.verify) for seed in SEEDS}
    summary = {
        "protocol_sha256": digest(protocol),
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "numba": numba.__version__},
        "prices": PRICES.tolist(),
        "steps": STEPS.tolist(),
        "hoeffding_24": SLACK,
        "roundoff": 1e-8,
        "main": results,
        "excluded": {name: all(results[seed][name]["bound"] < 0.8 for seed in SEEDS) for name in NAMES},
    }
    put(REPORT / "summary.json", encode(summary), args.verify)
    put(REPORT / "REPORT.md", report(summary), args.verify)
    print(report(summary).decode())


if __name__ == "__main__":
    main()
