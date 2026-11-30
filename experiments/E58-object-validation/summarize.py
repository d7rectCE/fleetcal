"""Build the validation report, plot, and a reusable real-data CLI example."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def ci(bounds):
    return "не определён" if bounds is None else "…".join(f"{100 * x:.1f}" for x in bounds)


def main():
    a = json.loads((OUT / "audit.json").read_text())
    previous = pd.read_csv(ROOT.parent / "E57-candidate-calibration/results/field.csv")
    prior = previous.loc[previous.method == "corridor"].sum(numeric_only=True)
    lines = [
        "# E58. Проверка подключения другого объекта и детектора",
        "",
        "Для Kelmarsh WT02 применили тот же коридор: на исходном флаге берётся положительная часть превышения ошибки фиксированного прогноза над q90 обычной работы. Параметры оценены только по ранней истории WT02. Новый модуль проверяет численную поддержку, нагрузку при хронологическом переносе и полезность относительно настроенного детектора. Подгонки по 2023–24 не было.",
        "",
        f"**Смена объекта при штатном Page–Hinkley.** На WT01 коридор E57 сохранил {int(prior.detected)} из {int(prior.possible)} исходных возможностей, при {int(prior.proxy_hits)}/{int(prior.proxy)} условно штатных суток с уведомлением. На WT02 его параметры — q90 ошибки {a['q90']:.2f} п.п., граница высокой шестичасовой MAE {a['episode_cutoff']:.2f} п.п. У турбин разные собственные опоры и разные эпизоды. Цифры WT01 и WT02 описывают перенос процедуры и не являются парным сравнением двух турбин.",
        "",
        "| Детектор WT02, сид | Год | Оценено флагов | Дни с выпуском: все / всего | Обычные сутки: коридор / настройка / всего | 95% ДИ частоты коридора, % | Эпизоды: коридор / настройка / есть исходный кандидат / всего | Медиана задержки коридора, ч |",
        "|---|---:|---:|---:|---:|---|---:|---:|",
    ]
    details = []
    supports = []
    retention = []
    plot = []
    for run in a["runs"]:
        tag = f"{run['detector']}-{run['seed']}"
        days = json.loads((OUT / f"{tag}-days.json").read_text())
        for s in run["summary"]:
            y = s["year"]
            part = [d for d in days if d["day"].startswith(str(y))]
            delay = [v for d in part for v in d["delays"]]
            med = f"{np.median(delay):.1f}" if delay else "—"
            iv = s["intervals"][0]
            lines.append(
                f"| {tag} | {y} | {s['scored']}/{s['native_flags']} | {s['any_alert']}/{s['calendar']} | {s['normal_alerts']} / {s['baseline_normal_alerts']} / {s['normal']} | {ci(iv['rate95'])} | {s['hits']} / {s['baseline_hits']} / {s['possible']} / {s['episodes']} | {med} |"
            )
            original = sum(d["native_first_hits"] for d in part)
            same = sum(d["retained_first_hits"] for d in part)
            baseline_delays = [v for d in part for v in d["baseline_delays"]]
            baseline_lag = f"{np.median(baseline_delays):.1f}" if baseline_delays else "—"
            retention.append(f"| {tag} | {y} | {same}/{original} | {s['hits'] - same} | {baseline_lag} |")
            details.append(
                f"| {tag} | {y} | {ci(iv['diff90'])} | {ci(iv['gain95'])} | {'да' if all(v['equivalent'] for v in s['intervals']) else 'нет'} |"
            )
            plot.append(
                (f"{tag}\n{y}", 100 * s["normal_alerts"] / s["normal"], 100 * s["baseline_normal_alerts"] / s["normal"])
            )
        p = run["support"]["native"][0]
        cap = "не задан" if p["score_ceiling"] is None else f"{p['score_ceiling']:.4f}"
        ties = "—" if p["flags_at_ceiling"] is None else f"{p['flags_at_ceiling']}/{p['scored_flags']}"
        tuning = run["tuning"]
        supports.append(
            f"| {tag} | {p['reference_periods']} | {p['matching_periods']} | {cap} | {ties} | {p['candidate_floor']:.4f} | {tuning['chosen']} | {tuning['target']} / {tuning['counts'][str(tuning['chosen'])]} / {tuning['days']} |"
        )
        if run["detector"] == "PH":
            flagrows = pd.read_csv(OUT / f"{tag}-flags.csv", converters={"corridor": float})
            lookup = {
                str(d): dict(zip(g.slot.astype(str), g.corridor, strict=True)) for d, g in flagrows.groupby("day")
            }
            bank = json.loads((OUT / f"{tag}-reference.json").read_text())["corridor"]
            holdout = []
            for d in days:
                if d["day"].startswith("2023"):
                    holdout.append(
                        {
                            "day": d["day"],
                            "normal_proxy": d["normal_proxy"],
                            "slots": ["missing" if i in d["missing_slots"] else "observed" for i in range(24)],
                            "flags": lookup.get(d["day"], {}),
                            "baseline_flags": d["baseline_slots"],
                            "episodes": d["episode_windows"],
                        }
                    )
            (OUT / "example-WT02-PH-2023.json").write_text(
                json.dumps({"reference": bank, "holdout": holdout, "score_ceiling": 125 - a["q90"]}, allow_nan=False),
                encoding="utf8",
            )
    lines.extend(
        [
            "",
            "## Сохранение конкретных эпизодов",
            "",
            "| Поток | Год | Те же эпизоды с ранним уведомлением / отмеченные первым штатным уведомлением | Дополнительно отмечено фильтром | Медиана задержки настроенного детектора, ч |",
            "|---|---:|---:|---:|---:|",
            *retention,
            "",
            "Сравнение ведётся по каждому окну эпизода. Если коридор подавил первый штатный флаг суток, более поздний эпизод может получить первое опубликованное предупреждение. При нулевом знаменателе доля сохранения не определена.",
            "",
            "## Достаточность опоры и выбор обычного порога",
            "",
            "| Поток | Обычные дни в банке | Дни с первым флагом | Известный потолок нативного скора | Нативные флаги на потолке | Минимальный ранг первого флага | Настроенный порог | На разработке: дни коридора / настройки / всего |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
            *supports,
            "",
            "У всех трёх реализаций нижняя граница сетки суточного ранга 1/148. На данном банке 0,05 достижимо, а 0,0005 недостижимо. Когда физический потолок неизвестен, пакет показывает разрешение сетки; оно не даёт эмпирической гарантии встретить нужный скор. Внутреннее p KS использовалось только как исходный скор. Количество совпадений на потолке и число сопоставимых флагов доступны отдельно для каждого порядкового номера. [Полная диагностика](../results/audit.json)",
            "",
            "В 2023 и 2024 отсутствовали соответственно 36 и 31 из 8760 и 8784 часовых пар. Число часов с недоступной оценкой из-за режима равно нулю. Замороженный глобальный коридор допускает все измеренные режимы, а в ранних ветровых полосах с менее чем 80 наблюдениями оказалось "
            + str(a["rare_band_hours"]["2023"])
            + " и "
            + str(a["rare_band_hours"]["2024"])
            + " поздних наблюдаемых часов. Журнальная маска используется для отбора опоры и для оценки нагрузки после закрытия суток. Исходные флаги формируются из доступной ошибки без фильтрации по будущему журналу.",
            "",
            "## Перенос при сопоставимой нагрузке",
            "",
            "| Поток | Год | 90% ДИ разности нагрузки, п.п. | 95% ДИ разности обнаружения, п.п. | Нагрузка эквивалентна в ±1 п.п. |",
            "|---|---:|---:|---:|---|",
            *details,
            "",
            "Разности рассчитаны как коридор минус настроенный детектор. Показан первый сид парного ресемплинга блоков по 14 суток; второй сохранён в JSON. Нулевая вариация или недостаточная экспозиция дают неопределённый интервал. Доля срабатываний на сутках без событий по журналу является показателем инженерной нагрузки. Здесь нет удостоверенной разметки всех ложных тревог.",
            "",
            "**Вывод.** На WT02 смена объекта сохранила практическую чувствительность коридора при PH, однако поздняя частота выросла выше ориентира. После замены только детектора KSWIN почти не предлагал кандидатов в первые шесть часов высокой ошибки. На каждом новом потоке измерение нагрузки и исходной возможности обнаружения влияет на решение о подключении. В заданном допуске эквивалентность нагрузок не установлена. Улучшение обнаружения при равной нагрузке и подтверждённый полевой p остаются открытыми. Процедура и экспериментальный интерфейс работают на двух детекторах; автоматический выбор оптимального детектора этим опытом не проверялся.",
            "",
            "![Нагрузка после смены детектора](burden.png)",
            "",
            "[Протокол и команда запуска](../README.md) · [Вход для проверки нового объекта через пакет](../results/example-WT02-PH-2023.json)",
        ]
    )
    (ROOT / "report/REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    names, raw, base = zip(*plot, strict=True)
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    pos = np.arange(len(names))
    ax.bar(pos - 0.18, raw, 0.36, label="Коридор")
    ax.bar(pos + 0.18, base, 0.36, label="Настроенный детектор")
    ax.axhline(5, color="grey", linestyle=":", label="Ориентир 5%")
    ax.set_xticks(pos, names)
    ax.set_ylabel("Обычные сутки с предупреждением, %")
    ax.set_title("Kelmarsh WT02, ретроспективная нагрузка")
    ax.legend()
    fig.savefig(ROOT / "report/burden.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
