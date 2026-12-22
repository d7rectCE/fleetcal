"""Aggregate immutable E264–E266 data for the console and project index."""

import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODE = ROOT.parents[1]
F = ROOT.parent / "E265-block-sdwpf"
L = ROOT.parent / "E266-odds-ceiling"


def emit(path, s, verify):
    raw = (s.rstrip() + "\n").encode()
    if verify:
        assert path.read_bytes() == raw
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)


def main(verify):
    a, b, c = [json.loads((d / "results/summary.json").read_bytes()) for d in (ROOT, F, L)]
    lines = [
        "# E264 · Защита уровня",
        "",
        "У каждой серии 80 000 путей на закон. Интервалы в процентах для мощности и в числе заявок для E[V], округлены до ближайшего. Все верхние границы E[V] меньше 0,05, все верхние границы мощности ниже 80%. Общий расход риска меньше 0,05. Уровни не выравнивались.",
        "",
        "| Правило и фон | Сид | В срок | Мощность, % | E[V] | Рано / поздно / нет | Задержка со штрафом |",
        "|---|---:|---:|---|---|---|---:|",
    ]
    for i, series in enumerate(a["series"]):
        for k, r in series.items():
            p, l, h = r["power"]
            v, u, w = r["EV"]
            assert h < 0.8 and w < 0.05
            lines.append(
                f"| {k} | {26411 + i} | {r['timely']} | {100 * p:.3f} [{100 * l:.3f}, {100 * h:.3f}] | {v:.5f} [{u:.5f}, {w:.5f}] | {r['early']} / {r['late']} / {r['none']} | {r['penalized']:.2f} |"
            )
    lines += [
        "",
        "Для local изменение общих инноваций на 10%, 50% и 100% оставляет решения равными при фиксированной цели. Для blocks четыре копии внутри блока дают один источник. В twoQ исключены два уже изменившихся адреса на группу, десять на парк. В расчёте E[V] остаются 90 адресов. На H/L проверяются обе штатные половины. Для мощности в H/L один H заменён на U.",
        "",
        "Проверка крайних слов дополнительно выявила пропуск непрерывной серии из 720 единиц в local и blocks на периодической истории теста test_constant_failure_counterexample. Альтернативы Q и I могут плохо описывать такую серию. [Доказательство](../../../docs/research/hidden-onset/blocks.md).",
    ]
    field = [
        "# E265 · SDWPF",
        "",
        "Основной режим local. Для protected нет подтверждения независимости, его цифры диагностические. Время в доступных фактах. Ранний выпуск считается пропуском.",
        "",
        "| Режим | Ветвь | Заявки | Рано | В срок | Новые | В срок на сильных | Макс. за период |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    details = []
    for mode, data in b["policies"].items():
        for k, r in data["archive"].items():
            field.append(
                f"| {mode} | {k} | {r['alerts']} | {r['early']} | {r['timely']} | {r['new']} | {r['strong_hits']}/{r['strong']} | {max(r['period_counts'])} |"
            )
        details.append(
            f"Для {mode} совпадений с внешними метками {data['natural']['timely']}/701. Целевых сильных естественных эпизодов нет."
        )
        for seed, z in data["swap"].items():
            details.append(
                f"На U при {seed} для {mode} с модельными соседями {z['model']['timely']}/2300, после замены {z['real']['timely']}/2300."
            )
    field += [
        "",
        "На raw показан условный отсчёт с такта 145. В day внесено отставание до суток, в flip — независимая инверсия прогнозов. Ветви используют одни и те же 2300 срезов. Фактическая частота ложных заявок и полевая мощность неизвестны. Критерий на U не выполнен.",
        "",
        *details,
    ]
    limit = [
        "# E266 · Верх для любых правил с локальной квотой",
        "",
        "Цель может быть единственным адресом с отличной матрицей. При нуле и альтернативе независимые соседи имеют одинаковый закон, поэтому не предоставляют информации для различения этих двух гипотез. [Обоснование](../README.md). Одновременное покрытие ≥97,5%. Верх округлён вверх.",
        "",
        "| R × 400 | Минимальный Γ | Верх 26611 | Верх 26612 |",
        "|---|---|---:|---:|",
    ]
    for x, y in zip(c[1]["bounds"], c[2]["bounds"], strict=True):
        limit.append(
            f"| {x['R']} | {x['gamma']} | {math.ceil(x['best'] * 10000) / 100:.2f}% | {math.ceil(y['best'] * 10000) / 100:.2f}% |"
        )
    limit += [
        "",
        "При Γ≥611/561 верх на обоих сидах ниже 80%. При Γ=1,25 допускается точка 119/99, дающая верх 69,18%. Это достаточные точки, точный порог неизвестен. Верх не гарантирует достижимости. Ограничение относится к квоте 1/2000 на каждом адресе и не переносится автоматически на адаптивное распределение общего бюджета.",
    ]
    for root, rows in [(ROOT, lines), (F, field), (L, limit)]:
        report = root / "report/REPORT.md"
        emit(report, "\n".join(rows) + "\n\n[Числа](../results/summary.json) · [Протокол](../README.md)", verify)
        files = [
            *root.glob("*.py"),
            *root.glob("results/*"),
            report,
            root / "README.md",
            Path(__file__),
            CODE / "docs/research/hidden-onset/blocks.md",
        ]
        if root != L:
            files.extend(
                [
                    *ROOT.glob("*.py"),
                    CODE / "fleetcal/block_evidence.py",
                    CODE / "fleetcal/annotate_blocks.py",
                    CODE / "tests/test_block_evidence.py",
                    ROOT.parent / "E262-small-stress/stress.py",
                ]
            )
            files.extend(
                CODE / key
                for key in json.loads((ROOT.parent / "E260-small-deadline/report/manifest.json").read_bytes())["sha256"]
                if key.endswith(".py")
            )
        if root == F:
            files.extend(
                [
                    ROOT.parent / "E263-small-sdwpf/field.py",
                    ROOT.parent / "E253-sdwpf/run.py",
                    ROOT.parent / "E253-sdwpf/extract.py",
                    ROOT.parent / "E253-sdwpf/tmp/sdwpf.parquet",
                ]
            )
            for name in ("E263-small-sdwpf", "E253-sdwpf"):
                files.extend((ROOT.parent / name / "results").glob("*.json"))
        if root == L:
            files.extend(
                [ROOT.parent / "E250-stopping-bound/bound.py", ROOT.parent / "E250-stopping-bound/test_bound.py"]
            )
        hashes = {}
        for path in sorted(set(files)):
            with path.open("rb") as f:
                hashes[path.relative_to(CODE).as_posix()] = hashlib.file_digest(f, "sha256").hexdigest()
        emit(root / "report/manifest.json", json.dumps({"state": "complete", "sha256": hashes}, indent=2), verify)
        print(root.name, len(hashes))
    emit(
        CODE / "docs/research/hidden-onset/blocks.json",
        json.dumps({"production_ready": False, "E264": a, "E265": b, "E266": c}, indent=2),
        verify,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    main(p.parse_args().verify)
