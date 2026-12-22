"""Build the two compact reports and their SHA256 manifests from saved records."""

import argparse
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
TEN = HERE.parent / "E261-ten-deadline"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def emit(path, content, verify):
    blob = content.encode("utf-8")
    if verify:
        if path.read_bytes() != blob:
            raise ValueError(f"mismatch: {path}")
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(blob)


def build(root, verify):
    group = 20 if root == HERE else 10
    data = json.loads((root / "results/summary.json").read_bytes())
    raw_ev = 100 * data["factor"] * data["mean_upper"][0]
    passed = data["verdict"] == "pass"
    assert passed == (group == 20)
    lines = [
        f"# {root.name[:4]} · Группа из {group} моделей",
        "",
        "Цель подтверждена на U."
        if passed
        else "Цель для зафиксированного правила опровергнута на U. Другие правила остаются возможными.",
        "",
        "В каждой серии 400 000 путей U, отдельно 800 000 для калибровки и по 40 000 для A и B. Парк из 100 моделей, срок 192 факта. На обеих таблицах проходят все 16 ступеней.",
        "",
        "| Сид | В срок | Доля | Рано | Поздно | Нет | Средняя задержка в срок | Со штрафом 192 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    limits, nulls = [], []
    for r in data["series"]:
        u = r["U"]
        n, k = u["n"], u["timely"]
        assert k == u["raw"] and max(r["p"]) <= 0.0005
        assert k + u["early"] + u["late"] + u["none"] == n
        lo, hi = u["raw_interval"]
        lower = r["unconditional_lower"]
        up = r["optimal_upper"]
        seed = r["seed"]
        lines.append(
            f"| {seed} | {k} | {100 * k / n:.5f}% | {u['early']} | {u['late']} | {u['none']} | {u['mean_delay_inclusive']:.2f} | {u['penalized']:.2f} |"
        )
        limits.append(
            f"| {seed} | {math.floor(lo * 1e5) / 1000:.3f}% | {math.ceil(hi * 1e5) / 1000:.3f}% | {math.floor(lower * 1e5) / 1000:.3f}% | {math.ceil(up * 1e5) / 1000:.3f}% |"
        )
        for law in ("A", "B"):
            z = r[law]
            a, b = z["interval"]
            nulls.append(
                f"| {seed} | {law} | {z['count']} | {z['EV']:.4f} | [{math.floor(a * 1e5) / 1e5:.5f}, {math.ceil(b * 1e5) / 1e5:.5f}] |"
            )
    lines += [
        "",
        "Задержка включает первый изменённый факт. Ранний выпуск, опоздание и пропуск получают одинаковый штраф.",
        "",
        "| Сид | Низ до калибровки | Верх до калибровки | Низ со свежей таблицей | Верх класса E250 |",
        "|---|---:|---:|---:|---:|",
        *limits,
        "",
        "Верх до калибровки применим и после возможного отказа. Последний столбец относится к одному локальному решению при квоте 0,0005 для каждой общей матрицы и доступе к опорам группы. Достижимость этого верха неизвестна.",
        "",
        "| Сид | Нуль | Заявки | Оценка E[V] | Интервал при данной таблице |",
        "|---|---|---:|---:|---:|",
        *nulls,
        "",
        "Для фиксированной таблицы на A интервалы захватывают 0,05. Уровень E[V]≤0,05 следует из взвешенного ранга при независимой новой калибровке в среднем по её случайности и случайным историям. Перенос на зависимые или неоднородные внутри группы данные не установлен.",
        "",
        f"Дополнительная оценка по моментам до последнего фильтра даёт E[V]≤{math.ceil(raw_ev * 1e5) / 1e5:.5f} с покрытием ≥99,5% в модели опыта. Применяется и к фиксированной таблице, которая может только отклонять первую кандидатуру.",
        "",
        "Покрытие всех интервалов этого опыта ≥95,7%. Фактические уровни не уравнивались. [Доказательство и совместное покрытие](../../../docs/research/hidden-onset/small.md) · [Машинные результаты](../results/summary.json) · [Протокол](../README.md)",
    ]
    report = root / "report/REPORT.md"
    emit(report, "\n".join(lines) + "\n", verify)
    files = set(HERE.glob("*.py")) | set(root.glob("*.py")) | set((root / "results").glob("*"))
    files |= {root / "README.md", root / "locked.md", HERE / "README.md", HERE / "locked.md", report}
    files.update(
        CODE / name
        for name in [
            "fleetcal/small_deadline.py",
            "fleetcal/annotate_small.py",
            "fleetcal/annotate_markov.py",
            "tests/test_small_deadline.py",
            "fleetcal/deadline.py",
            "fleetcal/robust_markov.py",
            "fleetcal/_markov_exact.py",
            "fleetcal/_markov_transfer.py",
            "fleetcal/markov.py",
            "tools/markov_charts.py",
            "experiments/E234-flag-ceiling/engine.py",
            "experiments/E236-markov-stream/stream_core.py",
            "experiments/E249-deadline-mixture/core.py",
            "experiments/E250-stopping-bound/bound.py",
            "experiments/E250-stopping-bound/test_bound.py",
            "docs/research/hidden-onset/small.md",
        ]
    )
    record = {
        "experiment": root.name,
        "status": "complete",
        "sha256": {p.relative_to(CODE).as_posix(): digest(p) for p in sorted(files)},
    }
    emit(root / "report/manifest.json", json.dumps(record, indent=2) + "\n", verify)
    print(root.name, data["verdict"], len(record["sha256"]))
    return {
        "group": group,
        "other_histories": group - 1,
        "study": root.name,
        "verdict": data["verdict"],
        "raw_ev_upper": raw_ev,
        "fresh_power_lower_by_seed": [r["unconditional_lower"] for r in data["series"]],
        "raw_power_upper_by_seed": [r["U"]["raw_interval"][1] for r in data["series"]],
        "class_upper_by_seed": [r["optimal_upper"] for r in data["series"]],
        "observed_timely": [r["U"]["timely"] for r in data["series"]],
        "summary_sha256": digest(root / "results/summary.json"),
        "manifest_sha256": digest(root / "report/manifest.json"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    findings = {
        "K": 100,
        "q": 0.0005,
        "history": 720,
        "horizon": 720,
        "deadline": 192,
        "first_only": True,
        "gate": "ADWIN | DDM | PH | CUSUM | Zmax",
        "alternative": "U: A to Q, uniform onset 1..529",
        "U_per_seed": 400000,
        "calibration_per_seed": 800000,
        "field_validation": False,
        "joint_coverage_min": 0.96,
        "joint_scope": [
            "both raw_ev_upper",
            "E260 fresh_power_lower_by_seed",
            "E261 raw_power_upper_by_seed",
            "both class_upper_by_seed",
        ],
        "studies": [build(study, args.verify) for study in (HERE, TEN)],
    }
    emit(CODE / "docs/research/hidden-onset/small.json", json.dumps(findings, indent=2) + "\n", args.verify)
