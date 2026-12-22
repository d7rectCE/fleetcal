"""Build the E211 report from computed cell summaries."""

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt

SEEDS = (211016, 211116)
SIZES = (10, 100)
NAMES = {
    "ph": "PH с r-LOND",
    "scan": "Скан с r-LOND",
    "fixed": "Скан, q/T",
    "period": "Скан, q",
    "raw_ph": "Штатный PH",
    "mean": "Средняя с r-LOND",
    "oracle": "Известный риск с r-LOND",
    "split": "Раздельная опора с r-LOND",
}


def key(seed, k, case):
    return f"{seed}-k{k}-{case}"


def triples(values, precision=5):
    return " / ".join(f"{value:.{precision}g}" for value in values)


def percentages(values):
    return " / ".join(f"{100 * value:.2f}%" for value in values)


def plot(summary, path: Path):
    colors = {"ph": "#ad4e27", "scan": "#186a83", "fixed": "#686b76"}
    fig, axes = plt.subplots(2, 2, figsize=(9.4, 6.1), sharex=True, constrained_layout=True)
    periods = [1, 2, 3]
    for column, k in enumerate(SIZES):
        axes[0, column].set_title(f"{k} адресов")
        for name, color in colors.items():
            rows = [summary[key(seed, k, "park-mixed")][name] for seed in SEEDS]
            powers = np.asarray([row["onset_rate_end"] for row in rows]) * 100
            levels = np.asarray([row.get("level_mean", [0.05 / (k * 3)] * 3) for row in rows]) / (0.05 / k)
            for ax, values in ((axes[0, column], levels), (axes[1, column], powers)):
                ax.plot(periods, values.mean(axis=0), marker="o", color=color, label=NAMES[name])
                ax.fill_between(periods, values.min(axis=0), values.max(axis=0), color=color, alpha=0.2)
        axes[0, column].set_ylim(0, 1.08)
        axes[1, column].set_ylim(0, 106)
        axes[1, column].set_xticks(periods)
        axes[1, column].set_xlabel("Период начала сдвига")
        for ax in axes[:, column]:
            ax.grid(axis="y", alpha=0.24)
    axes[0, 0].set_ylabel("Средний порог / квота q")
    axes[1, 0].set_ylabel("Адреса с заявкой к закрытию, %")
    axes[1, 0].legend(loc="lower right", fontsize=8)
    fig.savefig(path, dpi=145)
    plt.close(fig)


def report(summary, status, output: Path):
    output.mkdir(exist_ok=True)
    local_ok = True
    local_refuted = False
    sup_ok = True
    power_ok = True
    power_refuted = False
    adapt_ok = True
    local_rows = []
    parked_rows = []
    power_rows = []
    adapt_rows = []
    baseline_rows = []
    for k in SIZES:
        for seed in SEEDS:
            for case, label in (("iid", "IID"), ("local-dependent", "Зависимый")):
                row = summary[key(seed, k, case)]
                low, high = row["bounds"]
                local_ok &= high <= 0.05 / k
                local_refuted |= low > 0.05 / k
                local_rows.append(
                    f"| {k} | {seed} | {label} | {row['hits']}/{row['n']} | {low:.6f} | {high:.6f} | {k * high:.5f} |"
                )
            for case, label in (("park-null", "Нуль"), ("park-mixed", "Смешанный")):
                rows = summary[key(seed, k, case)]
                for name in ("ph", "scan"):
                    row = rows[name]
                    _, upper = row["any_false_bounds"]
                    sup_ok &= upper <= 0.05
                    parked_rows.append(
                        f"| {k} | {seed} | {label} | {NAMES[name]} | {triples(row['false_releases'])} | "
                        f"{triples(row['ev'])} | {triples(row['fdr_close'])} | {row['supfdr']:.6g} | "
                        f"{row['any_false']}/{row['n']} | {upper:.5f} |"
                    )
                    if case == "park-mixed":
                        adapt_ok &= max(row["level_increased"]) > 0
                        adapt_rows.append(
                            f"| {k} | {seed} | {NAMES[name]} | {triples(row['level_mean'])} | "
                            f"{triples(row['level_increased'])} | {triples(row['true_releases'])} |"
                        )
                if case == "park-mixed":
                    row = rows["scan"]
                    bounds = np.array(row["sentinel_bounds"])
                    power_ok &= bool(np.all(bounds[:, 0] >= 0.8))
                    power_refuted |= bool(np.any(bounds[:, 1] < 0.8))
                    power_rows.append(
                        f"| {k} | {seed} | {triples(row['sentinel_hits'])} из {row['n']} на период | "
                        f"{percentages(bounds[:, 0])} | {percentages(row['onset_rate_192'])} | "
                        f"{percentages(row['onset_rate_end'])} |"
                    )
            nulls = summary[key(seed, k, "park-null")]
            mixed = summary[key(seed, k, "park-mixed")]
            for name, row in mixed.items():
                baseline_rows.append(
                    f"| {k} | {seed} | {NAMES[name]} | {triples(nulls[name]['ev'])} | "
                    f"{triples(row['ev'])} | {row['supfdr']:.6g} | {percentages(row['onset_rate_end'])} |"
                )
    ev_result = "принят" if local_ok else ("опровергнут" if local_refuted else "не определён")
    sup_result = "принят" if sup_ok else "не принят по консервативной границе"
    power_result = "принята" if power_ok else ("опровергнута" if power_refuted else "не определена")
    adapt_result = "совпала с протоколом" if adapt_ok else "не достигла критерия протокола"
    verdict = (
        "Гипотеза подтверждена в зарегистрированных условиях."
        if local_ok and sup_ok and power_ok and adapt_ok
        else "Совместный критерий гипотезы не выполнен."
    )
    public = [
        f"| {k} | {row['updates']} | {row['flags']['adwin']} / {row['flags']['ddm']} / {row['flags']['ph']} | "
        f"{row['alerts']} |"
        for k, row in status["public"].items()
    ]
    report_text = f"""# E211. Потоковый бюджет при повторных периодах

[Протокол](../README.md) · [Численная сводка](../results/summary.json) · [Манифест](../results/status.json) · [Пилот](../results/pilot.json)

**{verdict}** Контроль E[V] {ev_result}. Контроль SupFDR {sup_result}. Чувствительность самостоятельного режима {power_result}. Адаптация порога {adapt_result}.

## Максимальная квота на одном адресе

Границы Клоппера–Пирсона применены отдельно к каждому из восьми условий с зарегистрированной поправкой семейства. Последний столбец ограничивает E[V] для любого из трёх периодов зависимого нулевого или смешанного парка в силу маргинального вложения. Фактические парковые оценки приведены ниже.

| K | Сид | Нуль | Выпуски / пути | Нижняя | Верхняя | K × верхняя |
|---:|---:|---|---:|---:|---:|---:|
{chr(10).join(local_rows)}

## Ошибки в полных парках

Колонки с тремя значениями соответствуют периодам 1–3. SupFDR усредняет максимум накопленной FDP по всем префиксам с заявками. Точный верхний предел вероятности хотя бы одной ошибки служит консервативной границей SupFDR. Средние FDP на закрытии полезны отдельно от этого максимума.

| K | Сид | Парк | Режим | Ложные заявки | E[V] | FDR на закрытии | SupFDR | Парки с ошибкой / все | Верхняя P(ошибка) |
|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(parked_rows)}

## Уровни после находок и обнаружение

| K | Сид | Режим | Средние локальные пороги | Парки с порогом выше начального | Истинные заявки |
|---:|---:|---|---:|---:|---:|
{chr(10).join(adapt_rows)}

Для точной оценки чувствительности заранее выбран первый адрес новой группы каждого периода. По всем новым адресам приводятся описательные частоты. Более ранняя ложная заявка блокирует успех этого адреса в данном периоде.

| K | Сид | Успехи на выбранном адресе | Нижняя граница | Все новые адреса к 192 ч | Все новые адреса к закрытию |
|---:|---:|---:|---:|---:|---:|
{chr(10).join(power_rows)}

![Средние пороги и обнаружение в смешанном парке. Полосы показывают диапазон двух сидов.](budget.png)

## Базовые линии

Скан с q/T и три последовательных ориентира с r-LOND проверяются с теми же номиналами 0,05, каждый со своим журналом выдач. Скан с q использует весь периодный бюджет без разделения по трём периодам. Штатный PH не калибруется. Вся таблица описывает заданные правила и их фактические уровни. Равный фактический уровень в этом опыте не настраивался.

| K | Сид | Режим | E[V] на нуле | E[V] в смеси | SupFDR в смеси | Доля новых адресов к закрытию |
|---:|---:|---|---:|---:|---:|---:|
{chr(10).join(baseline_rows)}

## Проверки интеграции

На малых путях сверили все такты PH со штатным River и каждое пересечение с публичным RiskMonitor. Сверка публичного LiveFleet со свежими экземплярами RiskMonitor и River проверила состав флагов, p, отрезок, уровень, допустимость и первую заявку. Проверка охватывает общий переход между периодами, отказ в преждевременном переходе и завершение конечного плана. Ниже отдельные полные парки с тремя детекторами. Они служат проверкой интеграции. Массовые оценки по флагам относятся к PH.

| K | Вызовы LiveFleet | Флаги ADWIN / DDM / PH | Заявки |
|---:|---:|---:|---:|
{chr(10).join(public)}

Для ложной заявки с C предшествующими выпусками её вклад в FDP любого последующего префикса не превышает 1/(C+1). При p в полосе (b(j−1),b(j)] вклад не превышает 1/j, где b(0)=0 и b(j)=min(q, 0,05j/(KT H_J)). Маргинальная суперравномерность для пересечения на истинном отрезке ограничивает ожидаемый вклад суммой Σⱼ(b(j)−b(j−1))/j. Это следует из суммирования по частям для убывающих весов полос. Каждое приращение ≤0,05/(KT H_J), поэтому сумма по KT парам не выше 0,05. Повторное использование опоры и общий фактор допускают зависимость. Уровень в любой паре ограничен q, откуда следует ограничение E[V] суммированием по адресам.

Опорные контрасты усредняются до 0,15 в каждой паре. Текущий общий знак интегрируется до совместного раскрытия вектора. После изменения риск равен 0,45, поэтому истина окна следует из количества изменённых тактов в нём. Маргинальная гарантия усредняет по новой опоре и потоку. На этих результатах решаем вопрос интеграции для полностью наблюдаемых синтетических парков с фиксированным планом. Для производственного допуска нужна отдельная проверка условий на реальных потоках.

## Воспроизводимость

Отклонений от протокола нет. Сырые массивы хранят первый такт и начало выбранного окна для каждого правила, периода, адреса и парка, а для локальных путей только первый такт. Ноль означает отсутствие заявки. Верификация сверяет хеши, пересчитывает сводку из всех сырых массивов и повторяет принудительную сверку трёх детекторов. Внешнее рецензирование не проводилось.
"""
    (output / "REPORT.md").write_text(report_text, encoding="utf-8")
    plot(summary, output / "budget.png")
