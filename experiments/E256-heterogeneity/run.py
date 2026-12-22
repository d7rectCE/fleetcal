"""Reproduce the E256 bounds on the exact E251 sample, without threshold selection."""

import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor

from audit import tiny
from envelope import SETTINGS, all_ones, certify
from reference import HERE, TAIL, bank, pilot, replay

SEEDS = (25111, 25112)


def analyze(seed):
    identity, coarse, freq = replay(seed)
    fine = bank.interpolate(coarse)
    results = [certify(fine, freq, identity["n"], c, b) for c, b in SETTINGS]
    return {"reference": identity, "settings": results}


def render(summary):
    out = [
        "# E256. Достаточные полосы при отклонениях от общего закона",
        "",
        "[Протокол и вывод](../README.md) · [Числа](summary.json)",
        "",
        "В каждой строке худшие из двух одновременных границ. Значения для чтения округлены до шести знаков.",
        "",
        "| c | B на строку | Верх E[V] | Низ мощности | Перенос |",
        "|---:|---:|---:|---:|---|",
    ]
    for item in summary["pairs"]:
        tag = "да" if item["passed"] else "не подтверждён"
        out.append(f"| {item['c']:g} | {item['B']} | {item['EV_high']:.6f} | {item['power_low']:.6f} | {tag} |")
    out += [
        "",
        "Мощность относится к U, уровень охватывает каждую собственную однородную матрицу R.",
        "Для остальных опор требуются условные ограничения из протокола. B считает переходы по каждой строке.",
        "Неподтверждённая строка не означает невозможности. Более узкая полоса наследует результат более широкой.",
        f"При первой опоре из 720 единиц мощность E251 не выше {summary['one_arbitrary_high']:.8f}.",
        "",
        "Использованы те же два сида, что и в E251. Нового независимого подтверждения нет.",
        "Верхов для собственного адреса и низов мощности в сумме меньше 100 000.",
        "Покрытие не менее 99% относится только к границам E256 и не суммируется с покрытием прежних таблиц.",
    ]
    return ("\n".join(out) + "\n").encode()


def save(name, value, verify):
    path = HERE / name
    data = value if isinstance(value, bytes) else (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()
    if verify or path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"{name} differs")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot-only", action="store_true")
    args = parser.parse_args()
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("<!-- RESULT -->")[0].strip().encode() + b"\n"
    save("results/protocol.md", protocol, args.verify)
    checks = {"tiny": tiny(), "pilot": pilot()}
    save("results/checks.json", checks, args.verify)
    print(checks, flush=True)
    if args.pilot_only:
        return
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(analyze, seed) for seed in SEEDS]
        series = []
        for seed, job in zip(SEEDS, jobs, strict=True):
            result = job.result()
            save(f"results/{seed}.json", result, args.verify)
            series.append(result)
    pairs = []
    for i, (c, b) in enumerate(SETTINGS):
        cases = [data["settings"][i] for data in series]
        pairs.append(
            {
                "c": c,
                "B": b,
                "EV_high": max(case["EV_high"] for case in cases),
                "power_low": min(case["power_low"] for case in cases),
                "passed": all(case["passed"] for case in cases),
            }
        )
    count = 2 * (len(bank.TH) * 33**2 + len(pairs))
    assert count <= 100_000
    summary = {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "bounds": count,
        "failure_per_bound": TAIL,
        "pairs": pairs,
        "one_arbitrary_high": all_ones(),
        "series": series,
    }
    save("report/summary.json", summary, args.verify)
    save("report/REPORT.md", render(summary), args.verify)
    print(render(summary).decode())


if __name__ == "__main__":
    main()
