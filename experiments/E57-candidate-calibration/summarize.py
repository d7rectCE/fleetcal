"""Generate the experiment report and figure from saved rows."""

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from paths import ROOT

from fleetcal import CandidateCalibration

LABELS = {
    "stock": "Штатный PH",
    "ar_t_75700": "Модель AR(1)-t, сид 75700",
    "ar_t_75701": "Модель AR(1)-t, сид 75701",
    "native_days": "Исходный скор за сутки",
    "native_selected": "Скор выбранного флага",
    "preprocessed": "Ветровая обработка до PH",
    "quality_wind": "Проверка ошибки с ветром",
    "mean6": "Среднее шести ошибок",
    "corridor": "Превышение коридора ошибки",
    "tuned_stock": "PH с настроенным порогом",
}


def main():
    out = ROOT / "results"
    report = ROOT / "report"
    field = pd.read_csv(out / "field.csv")
    known = pd.read_csv(out / "known.csv", keep_default_na=False)
    rare = pd.read_csv(out / "rare.csv")
    fleet = pd.read_csv(out / "fleet.csv")
    audit = json.loads((out / "audit.json").read_text())
    bank = json.loads((out / "reference.json").read_text())["periods"]
    # Exact finite random-role check on measured paths. No future calendar assumption.
    released = selected = selected_hits = 0
    for i, path in enumerate(bank):
        cal = CandidateCalibration(bank[:i] + bank[i + 1 :], basis="exchangeable_periods")
        flags = [cal.score_candidate(j, score) for j, score in enumerate(path, 1)]
        released += any(r.period_pvalue <= 0.05 for r in flags)
        if flags:
            selected += 1
            selected_hits += flags[0].candidate_pvalue <= 0.05
    records = pd.read_csv(out / "candidates.csv")
    daily = pd.read_csv(out / "daily.csv")
    paired = pd.read_csv(out / "paired.csv")
    for method, rows in records.groupby("method"):
        assert not rows.loc[rows.published].day.duplicated().any()
        np.testing.assert_array_equal(
            daily.loc[daily[method], "day"].to_numpy(), rows.loc[rows.published, "day"].to_numpy()
        )
    lines = [
        "# E57. Оценка каждого флага и проверка пригодности предупреждений",
        "",
        "Для поставки выбран адаптер с двумя оценками каждого числового флага. При обменных полных периодах первая оценка относится к флагу данного порядкового номера при его наличии и оценимости. Вторая ограничивает вероятность первого предупреждения за период при просмотре всех его флагов. Поддерживаются связи, пустые наблюдавшиеся дни и флаги без дополнительной оценки. На хронологической полевой истории обе оценки имеют статус эмпирических.",
        "",
        "## Один фиксированный прогноз на реальных данных",
        "",
        f"Опора {len(bank)} обычных по журналу суток, в {selected} был исходный флаг. Порог высокой шестичасовой MAE = {audit['cutoff_mae']:.2f} п.п. установленной мощности. В двух поздних годах 731 календарный день. Полевая колонка обычных суток — доступная ретроспективная метка с достаточной телеметрией. Наличие ложного сигнала или экономический ущерб из неё однозначно не следуют.",
        "",
        "| Вариант | Флаги с оценкой / всего | Дни с уведомлением 2023 / 2024 среди обычных (168 / 146) | Все сутки с уведомлением | Эпизоды с ранним предупреждением 2023 / 2024 (23 / 24) |",
        "|---|---:|---:|---:|---:|",
    ]
    groups = field.groupby("method")
    for method, label in LABELS.items():
        m = groups.get_group(method).sort_values("year")
        a, b = m.itertuples(index=False)
        lines.append(
            f"| {label} | {m.scored.sum()}/{m['flags'].sum()} | {a.proxy_hits} / {b.proxy_hits} | {m.published_days.sum()} | {a.detected} / {b.detected} |"
        )
    lines.extend(
        [
            "",
            "Нативный PH по модулю ошибки допускает оба направления и сбрасывается при исходном флаге. min_instances=30 при 24 почасовых тактах не позволяет получить два флага в одни сутки. Поэтому в E57 порядковая оценка на реальных данных относится к первому флагу суток. Разные позиции проверены программным тестом. Среди 47 размеченных эпизодов у исходного потока только 9 имели флаг в первом блоке. Это предел обнаружения для любого строгого фильтра по данному определению своевременности.",
            "",
            "Простой положительный выход за q90 исходной ошибки сохранил 4 из 9 исходных попаданий. На этих четырёх случаях высокая ошибка сохранялась и в следующем шестичасовом блоке. Второй блок входит в определение эпизода, поэтому это описательная величина. По двум годам средняя последующая ошибка у найденных эпизодов и задержки доступны в field.csv. Ветровая поправка после флага сохранила один эпизод, исходный скор — ноль. Ветка с обработкой до PH дала отдельный поток: "
            + str(audit["candidate_changes"]["preprocessed"]["added"])
            + " новых времён и "
            + str(audit["candidate_changes"]["preprocessed"]["removed"])
            + " потерянных из исходных. Штатный порог PH, выбранный на 2021, равен "
            + str(audit["chosen_threshold"])
            + ".",
            "",
            "Парные разности нагрузки рассчитаны на общих календарных блоках по каждому году. Для коридора против исходного суточного ранга 90%-е интервалы первого сида равны "
            + ", ".join(
                f"{int(r.year)}: [{100 * r.lo:.1f}, {100 * r.hi:.1f}] п.п."
                for r in paired.loc[(paired.method == "corridor") & (paired.seed == 75700)].itertuples()
            )
            + " Требование эквивалентности ±1 п.п. не пройдено. По текущим данным нельзя выбрать победителя по обнаружению при одинаковой нагрузке. Замороженный коридор остаётся содержательным кандидатом для проверки на другом активе. Ранговый нативный скор измеряет силу реакции PH, которая может быть велика при изменении в любом направлении.",
            "",
            "![Предупреждения на обычных сутках и эпизоды высокой ошибки](comparison.png)",
            "",
            "## В каких условиях это p-значения",
            "",
            f"Если тестовую роль равновероятно назначить одним из {len(bank)} измеренных суток 2022, а остальные использовать как опору, точный перебор всех ролей дал {released}/{len(bank)} предупреждений за сутки и {selected_hits}/{selected} среди дней с первым флагом. Это конечная рандомизация на реальных измерениях. Роль следующих по времени суток не назначается случайно.",
            "",
            "Независимые пути известного процесса, два отдельных банка. Интервалы точные биномиальные 95% при соответствующем фиксированном банке. При росте масштаба частота означает обнаружение.",
            "",
            "| Сид | Режим | Единица | Срабатывания / знаменатель | 95% ДИ |",
            "|---:|---|---|---:|---:|",
        ]
    )
    for r in known.itertuples():
        lines.append(f"| {r.seed} | {r.scenario} | {r.unit} | {r.hits}/{r.n} | {100 * r.lo:.2f}–{100 * r.hi:.2f}% |")
    lines.extend(
        [
            "",
            "## Бюджет роудмапа на 720 ч",
            "",
            "На каждую из двух опор 4096 часов, 65 535 нулевых максимумов и 40 000 независимых тестовых путей. Каждый ряд проходит тот же PH. Таблица показывает точную одностороннюю верхнюю границу риска в данном банке. Общее требование верхней границы 0,0005 не выполнено.",
            "",
            "| Сид | Модель нуля | Ложные / 40 000 | Верхний 95% предел |",
            "|---:|---|---:|---:|",
        ]
    )
    for r in rare.itertuples():
        lines.append(f"| {r.seed} | {r.method} | {r.false} | {r.upper:.6f} |")
    lines.extend(
        [
            "",
            "В каждом сиде 400 парков по 100 независимых путей, общий фиксированный банк. BH вычисляется один раз на закрытии периода. Реальная межмодельная зависимость и онлайн-FDR остаются для отдельной проверки.",
            "",
            "| Подогнанный AR(1)-t | Изменено из 100 | Правило | E[V] | FDR | Доля найденных среди изменённых |",
            "|---|---:|---|---:|---:|---:|",
        ]
    )
    for r in fleet.loc[fleet.method == "fitted_ar1_t"].itertuples():
        power = "—" if np.isnan(r.power) else f"{100 * r.power:.2f}%"
        lines.append(f"| {r.seed} | {r.affected} | {r.rule} | {r.ev:.4f} | {r.fdr:.4f} | {power} |")
    lines.extend(
        [
            "",
            "## Решение и воспроизводимость",
            "",
            "Программный критерий достигнут: нативные оценки есть для всех 445 флагов на двух поздних годах. На известном обменном нуле ранг имеет математическое основание; на наблюдаемой хронологии это проверяемая редкость по опоре. Формальной полевой или редкой парковой приёмки нет. Оба сида модельной суточной ветви превышают целевой ориентир по обычным суткам. Основной пакетный вариант — индивидуальный ранг плюс периодический риск; для практической пользы в предупреждении о качестве перспективен простой коридор с проверенным по времени фактом. Статистическое превосходство на сопоставимой нагрузке остаётся открытым.",
            "",
            f"Python {audit['python']}, River {audit['river']}. В основном прогоне загрузка и восстановление источников заняли {audit['timing_s']['ingest']:.1f} с, воспроизведение флагов и порогов {audit['timing_s']['native_and_tuning']:.2f} с. Это пакетные измерения. Калибровочные скоры сортируются один раз, на каждом флаге выполняются два бинарных поиска. Полевая часть использует номинальные времена факта. Журнальные режимы и предшествующие годы уже изучались. Подмена оценки модельного генератора статусом проверенного p запрещена контрактом.",
            "",
            "[Протокол и пять вариантов](../README.md) · [Дополнение до редкого прогона](../rare-protocol.md) · [Все решения](../results/candidates.csv) · [Времена и версии](../results/audit.json) · [Сравнение нагрузки](../results/paired.csv) · [Эпизоды](../results/episodes.csv) · [Парки](../results/fleet.csv)",
        ]
    )
    (report / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    chosen = [
        "stock",
        "ar_t_75700",
        "native_days",
        "native_selected",
        "preprocessed",
        "quality_wind",
        "mean6",
        "corridor",
        "tuned_stock",
    ]
    agg = field.groupby("method").sum(numeric_only=True).loc[chosen]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True, layout="constrained")
    pos = np.arange(len(agg))
    axes[0].barh(pos, 100 * agg.proxy_hits / agg.proxy, color="#4477aa")
    axes[1].barh(pos, agg.detected, color="#228833")
    axes[0].set_yticks(pos, labels=[LABELS[m] for m in agg.index])
    axes[0].invert_yaxis()
    axes[0].axvline(5, color="#555555", linestyle=":")
    axes[0].set_xlabel("Обычные сутки с уведомлением, % из 314")
    axes[1].set_xlabel("Своевременные обнаружения из 47 эпизодов")
    fig.suptitle("Kelmarsh WT01, хронологическая проверка 2023–2024")
    fig.savefig(report / "comparison.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()
