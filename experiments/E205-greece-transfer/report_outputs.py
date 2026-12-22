"""Render E205 tables and figure from the replay summary."""

import io

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

matplotlib.use("Agg")

LABEL = {"flags0": "PH+0", "flags96": "PH+96", "standalone": "Самостоятельно", "raw": "Сырой PH", "mean": "Среднее"}
SCENARIO = {"plus010": "+0,10", "plus030": "+0,30"}
MONITORS = ("flags0", "flags96", "standalone")


def number(value, digits=2):
    return "—" if value is None else f"{value:.{digits}f}".replace(".", ",")


def report(summary):
    field, sensitivity, effects = (summary[key] for key in ("field", "sensitivity", "effective_increment"))
    paths = summary["paths"]
    models = summary["models"]
    qualified = [info for info in models.values() if not info.get("unavailable")]
    wins = sum(m["validation_mae_w"] < m["validation_persistence_mae_w"] for m in qualified)
    lines = [
        "# E205. Проверка переноса на греческом ветропарке",
        "",
        "[Протокол до прогона](../README.md) · [Численная сводка](../results/summary.json) · [SHA-256](../results/status.json)",
        "",
        (
            f"На {paths} путях за три 720-часовых блока выполнены оба парных сравнения с замороженной мартовской опорой. "
            f"Доступно {summary['actual_hours']} из {paths * 720} часовых потерь. "
            f"В исходном потоке получено {summary['original_flags']} нативных флагов."
        ),
        "",
        "## Чувствительность на одних и тех же путях",
        "",
        (
            "Знаменатель каждого числа попаданий — все 30 путей. «Новые» — первое своевременное решение "
            "на изменённой траектории при отсутствии такого решения на исходной к тому же сроку. "
            "Ранние решения одинаковы в паре. «Задержка» усреднена по всем путям, часы, "
            "с ценой 193 или 577 за ранний выпуск либо пропуск срока."
        ),
        "",
        "| Прибавка | Срок, ч | Метод | Исходные | После прибавки | Новые | Потерянные | Ранние | Максимум новых | Задержка исходная → изменённая | ≥24 новых |",
        "|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for key, scenarios in sensitivity.items():
        for deadline, methods in scenarios.items():
            for name, info in methods.items():
                verdict = ("да" if info["criterion_met"] else "нет") if name in MONITORS else "—"
                lines.append(
                    f"| {SCENARIO[key]} | {deadline} | {LABEL[name]} | "
                    f"{info['original_hit']} | {info['stressed_hit']} | {info['new']} | {info['lost']} | {info['early']} | "
                    f"{info['maximum_new_given_original']} | "
                    f"{number(info['mean_penalized_original_h'])} → {number(info['mean_penalized_stressed_h'])} | {verdict} |"
                )
    lines.extend(["", "![Новые первые попадания по амплитуде и сроку](sensitivity.png)", ""])
    for key, item in effects.items():
        full = sensitivity[key]
        at_192 = [LABEL[name] for name in MONITORS if full["192"][name]["criterion_met"]]
        at_576 = [LABEL[name] for name in MONITORS if full["576"][name]["criterion_met"]]
        lines.append(
            f"- При {SCENARIO[key]} критерий к 192 ч прошли "
            f"{', '.join(at_192) if at_192 else 'ноль из трёх режимов'}, к 576 ч — "
            f"{', '.join(at_576) if at_576 else 'ноль из трёх режимов'}. "
            f"Средняя по путям достигнутая прибавка {number(item['mean_across_paths'], 4)} "
            f"(диапазон {number(item['min_path'], 4)}–{number(item['max_path'], 4)}, "
            f"{item['paths_with_post_facts']}/{paths} путей с фактами). "
            f"Отсечены {item['clipped_n']} из {item['post_facts']} прибавок на наблюдённых часах.",
        )
    lines.extend(
        [
            "",
            (
                "Прибавка меняет вход монитора после отсечения. Полученная доля характеризует реакцию на этих "
                "траекториях при сохранённых пропусках, общей зависимости и общей мартовской опоре. "
                "Максимум новых равен 30 минус исходные своевременные и неизменные ранние выпуски. "
                "У PH+96 и самостоятельного режима он ниже 24 уже на исходных путях для обоих сроков. "
                "Это ограничение выбранного парного критерия. "
                "Доли не интерпретируются как точность для независимой выборки или обнаружение физического отказа."
            ),
            "",
            "## Проверка по эксплуатационному журналу",
            "",
            (
                f"Найдено {field['unique_events']} технических эпизодов с пересечением теста "
                f"({field['event_block_pairs']} пар эпизод–блок). Пригодные факты есть в "
                f"{field['unique_events_observed']} эпизодах по пересечению интервалов. Закрытие пригодного часа "
                f"пришлось на время до восстановления в {field['unique_events_eligible']} эпизодах, "
                f"из них к 24 ч в {field['unique_events_eligible_24h']}, к 192 ч в {field['unique_events_eligible_192h']}. "
                f"Внутри эпизодов доступны {field['facts_inside']}/{field['hours_inside']} часовых потерь со средним "
                f"{number(field['mean_loss_inside'], 4)}, вне эпизодов {field['facts_outside']}/{field['hours_outside']} "
                f"со средним {number(field['mean_loss_outside'], 4)}."
            ),
            "",
            "| Метод | Заявки внутри эпизодов | Заявки вне эпизодов | Попадания за 24 ч | За 192 ч | До конца эпизода | Медиана задержки, ч | Медиана пригодных часов до заявки |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for key, row in field["by_method"].items():
        release = field["first_releases"][key]
        lines.append(
            f"| {LABEL[key]} | {release['inside']} | {release['outside']} | {row['by24']} | {row['by192']} | "
            f"{row['during']} | {number(row['median_delay_h'])} | {number(row['median_observations'])} |"
        )
    unresolved = sum(record.get("unresolved", 0) for record in summary["log_metadata"].values())
    fallbacks = sum(record.get("duration_fallback", 0) for record in summary["log_metadata"].values())
    alarm_total = sum(record.get("alarm_rows", 0) for record in summary["log_metadata"].values())
    selected = sum(record.get("selected", 0) for record in summary["log_metadata"].values())
    reset_short = sum(record.get("reset_minute_precision", 0) for record in summary["log_metadata"].values())
    lines.extend(
        [
            "",
            (
                f"Из {alarm_total} записей типа A выбранным кодам соответствуют {selected}. "
                f"Неразрешимые выбранные записи — {unresolved}. Восстановлены по полю Duration — {fallbacks}. "
                "В [таблице эпизодов](../results/episodes.json) сохранены цензурирование, покрытие, календарная задержка "
                "и число доступных фактов. [Реестр строк](../results/technical_log.csv.gz) связывает "
                "исходные листы и номера строк с разобранными границами и результатом обработки. "
                "Средние потери и заявки вне выбранных кодов описывают архивную нагрузку. "
                "Физический журнал не задаёт истинность нуля среднего условного риска, поэтому полевой E[V] остаётся неизвестным. "
                "Фактические уровни методов здесь не выровнены."
            ),
            "",
            (
                "В XLSX тип A подписан Alarm log (A), а Reset/Run встречается в формате месяц/день/год с AM/PM. "
                f"Для {reset_short} отметок возвращения секунды отсутствуют, использована указанная минута. "
                "Формат нормализован после первого replay, правила отбора кодов, прогноз, опора и заявки сохранены."
            ),
            "",
            "## Качество прогноза до опоры и перенос",
            "",
            (
                f"Модель превзошла прогноз постоянства по MAE на отложенной части февраля на {wins}/{len(qualified)} адресах. "
                "Параметры адресов и Q95 были сохранены независимо от исхода этой диагностики. "
                "Единицы мощности здесь соответствуют подписи [W] в выгрузке. Независимой сверки физического масштаба нет."
            ),
            "",
            "| Адрес | Обучение, ч | Отложенный февраль, ч | Q95 | MAE модели | MAE постоянства | Отсечено в феврале | Март, ч |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for name, info in models.items():
        lines.append(
            f"| {name} | {info['fit_n']} | {info['validation_n']} | {number(info.get('q95_w'))} | "
            f"{number(info.get('validation_mae_w'))} | {number(info.get('validation_persistence_mae_w'))} | "
            f"{info.get('validation_clipped', '—')} | {info['reference_n']} |"
        )
    lines.extend(
        [
            "",
            (
                "Критерии в таблице относятся к переносу реакции монитора на заранее заданное вмешательство. "
                "Слабость прогноза на отложенных данных, неизвестная истинность нуля и наблюдательный характер журнала "
                "ограничивают практическую приемку. Вывод о выигрышах при равном уровне и эффекте переобучения остаётся открытым."
            ),
            "",
            "## Источник и повтор",
            "",
            (
                "Исходный набор Ntafalias, Visvardi и Weißenfeld, [SMD10TOWFGR v1](https://doi.org/10.5281/zenodo.14546480), "
                "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Выполнены почасовая агрегация, "
                "прогнозирование, ограничение потерь и выбор технических интервалов. "
                "Ось сохранена в исходных отметках без назначения часового пояса."
            ),
            "",
            (
                "В [часах](../results/hours.csv.gz) сохранены март и тест, исходная мощность, прогноз, лаги и "
                "ограниченная потеря. В [траекториях](../results/trace.csv.gz) сохранены решения, флаги, p и отрезки "
                "для доступных фактов каждой траектории. Команда --verify пересоздаёт результаты из компактных срезов. "
                "Команда --verify --from-xlsx повторяет также извлечение из оригинала. Параметры программы, "
                "исходный файл и результаты закреплены контрольными суммами."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def draw(summary):
    figure, axes = plt.subplots(1, 2, figsize=(10.4, 4.1), sharey=True, layout="constrained")
    colors = ("#007A78", "#5A46A3")
    positions = np.arange(len(LABEL))
    for axis, deadline in zip(axes, (192, 576), strict=True):
        for offset, (scenario, label) in enumerate(SCENARIO.items()):
            counts = [summary["sensitivity"][scenario][str(deadline)][method]["new"] for method in LABEL]
            bars = axis.bar(positions + (offset - 0.5) * 0.36, counts, 0.34, label=label, color=colors[offset])
            axis.bar_label(bars, padding=2, fontsize=9)
        axis.axhline(24, color="#555555", linestyle="--", linewidth=1.1, label="Критерий 24/30")
        axis.set_title(f"За {deadline} ч после начала")
        axis.set_ylim(0, 33)
        axis.set_xticks(positions, LABEL.values(), rotation=23, ha="right")
        axis.set_yticks(np.arange(0, 31, 5))
        axis.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Новые первые попадания из 30")
    handles, labels = axes[1].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside upper center", ncol=3, frameon=False)
    stream = io.BytesIO()
    figure.savefig(stream, format="png", dpi=155)
    plt.close(figure)
    return stream.getvalue()
