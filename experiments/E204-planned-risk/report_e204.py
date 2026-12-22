"""Summaries and simultaneous confidence statements for the frozen E204 design."""

import numpy as np
from scipy.stats import beta

TAIL = 0.05 / 276
MODERATE = ("p25-t145", "p25-t212")
STRONG = "p45-t145"


def binomial(k, n):
    lo = float(beta.ppf(TAIL, k, n - k + 1)) if k else 0.0
    hi = float(beta.isf(TAIL, k + 1, n - k)) if k < n else 1.0
    return lo, hi


def summarize(times, onset, horizon, methods, modes):
    n = len(times)
    rows = {}
    for name, first in zip(methods, times.T, strict=True):
        issued = int((first > 0).sum())
        row = {"n": n, "issued": issued}
        if onset:
            hit = first >= onset
            timely = hit & (first < onset + 192)
            row.update(
                early=int(((first > 0) & (first < onset)).sum()),
                by192=int(timely.sum()),
                by_end=int(hit.sum()),
                penalized192=float(np.where(timely, first - onset + 1, 192).mean()),
                penalized_end=float(np.where(hit, first - onset + 1, horizon - onset + 1).mean()),
            )
        else:
            row["local_ci"] = binomial(issued, n)
        rows[name] = row
    pairs = {}
    if onset:
        timely = (times >= onset) & (times < onset + 192)
        for offset, quota in ((0, "0.0005"), (6, "0.05")):
            for index, mode in enumerate(modes):
                old = timely[:, offset + index]
                new = timely[:, offset + index + 3]
                old_only = int((old & ~new).sum())
                new_only = int((new & ~old).sum())
                pairs[f"{mode} {quota}"] = {
                    "both": int((old & new).sum()),
                    "e200_only": old_only,
                    "e204_only": new_only,
                    "neither": int((~old & ~new).sum()),
                    "difference": (new_only - old_only) / n,
                }
    return {"methods": rows, "paired_by192": pairs}


def acceptance(summary, seeds, cases, modes, quota):
    result = {}
    for mode in modes:
        name = f"E204 {mode} {quota:g}"
        levels, strong, moderate, gains = [], [], [], []
        for seed in seeds:
            series = summary[str(seed)]
            for case, onset, _ in cases:
                if not onset:
                    row = series[case]["methods"][name]
                    levels.append((seed, case, row["local_ci"]))
            for case in (*MODERATE, STRONG):
                row = series[case]["methods"][name]
                power = binomial(row["by192"], row["n"])
                if case == STRONG:
                    strong.append((seed, case, power))
                    continue
                moderate.append((seed, case, power))
                counts = series[case]["paired_by192"][f"{mode} {quota:g}"]
                only_old = binomial(counts["e200_only"], row["n"])
                only_new = binomial(counts["e204_only"], row["n"])
                difference = (max(-1.0, only_new[0] - only_old[1]), min(1.0, only_new[1] - only_old[0]))
                gains.append((seed, case, difference))
        checks = (
            (all(ci[1] <= quota for _, _, ci in levels), any(ci[0] > quota for _, _, ci in levels)),
            (all(ci[0] >= 0.80 for _, _, ci in strong), any(ci[1] < 0.80 for _, _, ci in strong)),
            (all(ci[0] >= 0.02 for _, _, ci in gains), any(ci[1] < 0.02 for _, _, ci in gains)),
        )
        result[mode] = {
            "verdict": decision(all(p for p, _ in checks), any(r for _, r in checks)),
            "moderate80": decision(
                all(ci[0] >= 0.80 for _, _, ci in moderate),
                any(ci[1] < 0.80 for _, _, ci in moderate),
            ),
            "levels": levels,
            "strong": strong,
            "moderate": moderate,
            "gains": gains,
        }
    return result


def decision(passed, rejected):
    if passed:
        return "подтверждена"
    if rejected:
        return "опровергнута"
    return "не определена"


def make_report(output, summary, seeds, cases, methods, modes, quota):
    results = acceptance(summary, seeds, cases, modes, quota)
    scan = results["scan"]
    gain = [ci[0] for _, _, ci in scan["gains"]]
    strong = [ci[0] for _, _, ci in scan["strong"]]
    level = [ci[1] for _, _, ci in scan["levels"]]
    output.mkdir(exist_ok=True)
    lines = [
        "# E204. Плановые ставки для роста среднего условного риска",
        "",
        "[Протокол и команды](../README.md) · [Манифест](../results/status.json) · [Сводка](../results/summary.json)",
        "",
        (
            f"**Основная гипотеза для scan {scan['verdict']}.** Верхняя граница E[V] по трём нулям и двум сидам"
            f" достигает {100 * max(level):.5f} при бюджете 0,05. Минимальная одновременная нижняя граница"
            f" парного выигрыша к 192 на 0,25 равна {100 * min(gain):+.2f} п.п. при требовании +2 п.п."
            f" Нижняя граница для скачка до 0,45 не менее {min(strong):.2%} при требовании 80%."
        ),
        "",
        (
            "У E204 та же проверка среднего условного риска на объявленном отрезке относительно опоры,"
            " та же цена 30 начал и одна первая заявка на адрес. Проектные вероятности фиксируют шесть пар ставок."
            " Имитация охватывает случайность опоры и проверки. Верхняя граница E[V] получается умножением"
            " локальной границы на 100 при одинаковых маргинальных законах адресов."
            " [Доказательство E200](../../../docs/risk.md)"
        ),
        "",
        "![Полезные первые заявки E200 и E204 к 192 тактам на пяти сценариях](power.png)",
        "",
        "## Приёмка при q=0,0005",
        "",
        (
            "Использованы 276 односторонних границ Клоппера–Пирсона с поправкой Бонферрони."
            " Для различия долей вычитаются противоположные границы двух вероятностей несогласия"
            " на одних и тех же путях. Совместное покрытие не менее 95%."
        ),
        "",
        "| Режим | Максимальная верхняя E[V] | Минимальная нижняя на 0,45 | Минимальная нижняя разности на 0,25, п.п. | Составная гипотеза | 80% на 0,25 |",
        "|---|---:|---:|---:|---|---|",
    ]
    for mode, verdict in results.items():
        hi = max(ci[1] for _, _, ci in verdict["levels"])
        lo = min(ci[0] for _, _, ci in verdict["strong"])
        diff = 100 * min(ci[0] for _, _, ci in verdict["gains"])
        lines.append(
            f"| {mode} | {100 * hi:.5f} | {lo:.2%} | {diff:+.2f} | {verdict['verdict']} | {verdict['moderate80']} |"
        )
    lines += [
        "",
        "| Режим | Сид | Сценарий | Только E200 | Только E204 | Разность, п.п. | Интервал разности, п.п. | E204 к 192, интервал |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for mode, result in results.items():
        name = f"E204 {mode} {quota:g}"
        for (seed, case, ci), (_, _, power) in zip(result["gains"], result["moderate"], strict=True):
            row = summary[str(seed)][case]
            paired = row["paired_by192"][f"{mode} {quota:g}"]
            n = row["methods"][name]["n"]
            lines.append(
                f"| {mode} | {seed} | {case} | {paired['e200_only']} | {paired['e204_only']} |"
                f" {100 * paired['difference']:+.2f} | [{100 * ci[0]:+.2f}, {100 * ci[1]:+.2f}] |"
                f" {row['methods'][name]['by192']}/{n} [{power[0]:.2%}, {power[1]:.2%}] |"
            )
    lines += [
        "",
        "| Режим | Сид | E204 к 192 на 0,45 | Одновременный интервал |",
        "|---|---:|---:|---:|",
    ]
    for mode, result in results.items():
        for seed, case, ci in result["strong"]:
            row = summary[str(seed)][case]["methods"][f"E204 {mode} {quota:g}"]
            lines.append(f"| {mode} | {seed} | {row['by192']}/{row['n']} | [{ci[0]:.2%}, {ci[1]:.2%}] |")
    lines += [
        "",
        "## Достигнутый уровень и обнаружение",
        "",
        (
            "Для нулей приведены первые заявки из 40 000. Шесть основных правил, шесть правил при q=0,05"
            " и четыре ориентира испытаны на одних битах. На альтернативах приведены полезные первые заявки"
            " за 192 такта из 4000. Преимущество при равных фактических уровнях не установлено."
            " Интервалы в первичной сводке используют один семейный уровень, как указано выше."
        ),
        "",
        (
            "PH raw — частота нативного флага. mean проверяет рост на полном префиксе при поправке за просмотры."
            " fixed требует известного поточечного ограничения 0,15, отсутствующего при iid 0,35."
            " split отдельно оплачивает неопределённость опоры и префикса, используя q=0,0005, как и mean и fixed."
            " Для этих ориентиров таблица показывает наблюдаемую частоту выпусков. [Определения в E200](../../E200-immediate-risk/README.md)"
        ),
        "",
        "| Сид | Правило | iid 0,15 | iid 0,35 | Зависимый | 0,20 с 145 | 0,25 с 145 | 0,30 с 145 | 0,45 с 145 | 0,25 с 212 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for seed in seeds:
        series = summary[str(seed)]
        for name in methods:
            values = [str(series[case]["methods"][name]["by192" if onset else "issued"]) for case, onset, _ in cases]
            lines.append(f"| {seed} | {name} | " + " | ".join(values) + " |")
    lines += [
        "",
        "## Ранние заявки и задержки при q=0,0005",
        "",
        (
            "По 4000 путей в каждой строке. Ранняя заявка блокирует полезное обнаружение."
            " Пропуски и ранние выпуски дают штраф 192 или число тактов от начала изменения до 720 включительно."
            " Задержка считается по всем путям. Все метрики для диагностической квоты и ориентиров приведены"
            " в сводке. [Сводка](../results/summary.json)"
        ),
        "",
        "| Сид | Сценарий | Правило | Раньше | К 192 | К 720 | Средняя со штрафом к 192, ч | Средняя со штрафом к 720, ч |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for seed in seeds:
        for case, onset, _ in cases:
            if not onset:
                continue
            for name in methods[:6]:
                row = summary[str(seed)][case]["methods"][name]
                lines.append(
                    f"| {seed} | {case} | {name} | {row['early']} | {row['by192']} | {row['by_end']} |"
                    f" {row['penalized192']:.2f} | {row['penalized_end']:.2f} |"
                )
    lines += [
        "",
        "## Первичные данные",
        "",
        (
            "Массивы содержат первые времена заявок по каждому пути и правилу. Ноль означает пропуск."
            " Порядок столбцов, хеши массивов, последовательностей битов, исходников и отчёта сохранены"
            " в манифесте. Команда --verify регенерирует входные биты и пересобирает числовую сводку из массивов."
            " Полная команда дополнительно пересчитывает сами решения и проверяет равенство с архивом."
            " [Протокол и команды](../README.md) · [Манифест](../results/status.json)"
        ),
        "",
        "| Условие | Сид 204016 | Сид 204116 |",
        "|---|---|---|",
    ]
    for case, _, _ in cases:
        lines.append(
            f"| {case} | [{seeds[0]}](../results/{seeds[0]}-{case}.npy) | [{seeds[1]}](../results/{seeds[1]}-{case}.npy) |"
        )
    lines += ["", "Отклонений от протокола нет.", ""]
    report_bytes = "\n".join(lines).encode()
    report_path = output / "REPORT.md"
    if report_path.exists() and report_path.read_bytes().replace(b"\r\n", b"\n") != report_bytes:
        raise ValueError("the regenerated report differs from the stored report")
    if not report_path.exists():
        report_path.write_bytes(report_bytes)
    plot(output / "power.png", summary, seeds, cases, modes, quota)


def plot(path, summary, seeds, cases, modes, quota):
    import io

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = [f"{rate:.0%} с такта {onset}" for _, onset, rate in cases if onset]
    alt = [case for case, onset, _ in cases if onset]
    pos = np.arange(len(alt))
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.65), sharey=True, layout="constrained")
    for ax, mode in zip(axes, modes, strict=True):
        for j, (family, color) in enumerate((("E200", "#51647d"), ("E204", "#008477"))):
            name = f"{family} {mode} {quota:g}"
            values = np.array(
                [[summary[str(seed)][case]["methods"][name]["by192"] / 40 for case in alt] for seed in seeds]
            )
            coords = pos + (j - 0.5) * 0.27
            ax.barh(coords, values.mean(axis=0), height=0.25, color=color, label=family)
            for series in values:
                ax.scatter(series, coords, color="#212529", s=10, zorder=3)
        ax.axvline(80, ls="--", color="#a94422", lw=1)
        ax.set_title(mode)
        ax.set_xlim(0, 105)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.spines[["top", "right", "left"]].set_visible(False)
    axes[0].set_yticks(pos, labels)
    axes[0].invert_yaxis()
    axes[-1].legend(loc="lower right", frameon=False)
    fig.suptitle("Полезная первая заявка к 192 тактам, % всех путей · q = 0,0005", fontsize=13)
    fig.supxlabel("Точки показывают результаты двух сидов, полосы — их среднее", fontsize=9)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=160)
    plt.close(fig)
    data = buffer.getvalue()
    if path.exists() and path.read_bytes() != data:
        raise ValueError("the regenerated plot differs from the stored plot")
    if not path.exists():
        path.write_bytes(data)
