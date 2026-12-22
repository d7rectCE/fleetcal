"""E238 machine-readable summaries and short tables for the report."""

from field_monitor import FILTERS, RULES, check
from losses import STEPS
from windows import CAUSES, SOURCES, summarize


def summary(loaded, logs, joined):
    total = {}
    files = {}
    for source in SOURCES:
        ids = [j for j, v in enumerate(loaded) if v["source"] == source]
        total[source] = summarize([(logs[j], joined[j]) for j in ids])
        for j in ids:
            files[loaded[j]["name"]] = summarize([(logs[j], joined[j])])
    for source, n, m, f in zip(SOURCES, (387, 1062), (10, 244), (5, 2), strict=True):
        check((total[source]["blocks"], total[source]["markers"], total[source]["files"]) == (n, m, f), "field totals")
    return {
        "by_source": total,
        "by_file": files,
        "primary_pass": all(r["criterion"]["or"] for r in total.values()),
        "threshold": "1/2000",
        "window": 192,
        "tick_order": ["index", "G", "A", "F", "M", "arg_G", "arg_A", "arg_F", "pass_G", "pass_A", "pass_F", "pass_M"],
        "event_order": ["tick", "index", "flags", "p_now_ceiling"],
        "flag_order": list(FILTERS),
        "rules": list(RULES),
        "cause_order": list(CAUSES),
    }


def ratio(row, name):
    return f"{row['alerts'][name]['hits']}/{row['markers']}" if row["markers"] else "—"


def med(row):
    return "—" if row is None else f"{row['median']:.4g}"


def pack(values):
    return "/".join(map(str, values))


def render(summary, manifest):
    total = summary["by_source"]
    records = list(total.items()) + list(summary["by_file"].items())
    verdict = (
        "Оба источника прошли порог охвата. Нужна проверка на новой хронологии."
        if summary["primary_pass"]
        else "Общий критерий не выполнен. Перенос правила на заданную разметку не подтверждён."
    )
    lines = [
        "# E238. Марковский монитор на ранее открытых записях",
        "",
        f"**{verdict}**",
        "",
        (
            "В каждом источнике требуется не менее пяти меток и попадание первой заявки с одновременным "
            "флагом любого из пяти детекторов минимум в половину окон. Неполные и недоступные окна входят "
            "в знаменатель. Каждое правило имеет собственный единственный выпуск на блок при p ≤ 1/2000. "
            "Один и тот же тест получает предыдущие 720 ошибок как опору и следующие 720 как контроль."
        ),
        "",
        "## Поток без доступа к меткам",
        "",
        (
            "Окно начинается на метке и заканчивается перед следующей меткой, концом файла или после "
            "192 фактов. Покрытие дано числом полных, частичных и недоступных окон с учётом этого обрезания. "
            "В таблице приведены все выпуски OR, в том числе вне окон. Медианы относятся к первой заявке OR "
            "в каждом найденном окне. Секунды UCI взяты из времён измерения, время доставки неизвестно."
        ),
        "",
        "| Ряд | Блоки | Покрытие | Такты в окнах | Флаги OR | Выпуски OR | Вне | OR по меткам | Без фильтра | Лаг, факты | Лаг, с |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, r in records:
        a = r["alerts"]["or"]
        lines.append(
            f"| {name} | {r['blocks']} | {pack(r['availability'].values())} | {r['available_ticks']}/{r['window_ticks']} | "
            f"{r['raw']['or']['count']} | {a['count']} | {a['outside']} | {ratio(r, 'or')} | {ratio(r, 'standalone')} | "
            f"{med(a['lag'])} | {med(a['measurement_seconds'])} |"
        )
    lines += [
        "",
        "## Нагрузка и попадания по правилам",
        "",
        (
            "Числа для сырых флагов и их первого появления в каждом блоке даны как количество / окна с попаданием. "
            "OR объединяет совпавшие имена в один такт. В графе совпадений указаны окна с одновременным "
            "прохождением порога и фильтра до учёта слота. Без фильтра достаточно пересечения порога."
        ),
        "",
        "| Источник | Правило | Сырые | Первые | Совпадения | Заявки | Вне окон | Повтор в окне | Окна с заявкой |",
        "|---|---|---|---|---:|---:|---:|---:|---|",
    ]
    for source, r in total.items():
        for rule, a in r["alerts"].items():
            counts = [
                "—" if rule == "standalone" else pack([r[g][rule]["count"], r[g][rule]["hits"]])
                for g in ("raw", "raw_first")
            ]
            lines.append(
                f"| {source} | {rule} | {counts[0]} | {counts[1]} | {a['synchronous_windows']} | {a['count']} | "
                f"{a['outside']} | {a['duplicates_in_windows']} | {ratio(r, rule)} |"
            )
    lines += [
        "",
        "## Где теряются окна",
        "",
        (
            "Каждая ступень показывает окна, где её максимум на доступных тактах достиг log(2000). "
            "G допускает две любые матрицы и изменения любого знака. A закрепляет новую Q, F закрепляет "
            "также старую P, M усредняет вместо выбора даты. Первые три ступени служат только диагностике. "
            "После M для OR разделены отсутствие флага, несовпадение тактов и ранее занятый слот."
        ),
        "",
        "| Ряд | Доступно | G | A | F | M | Нет флага | Разные такты | Слот занят | Попадания OR |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, r in records:
        c = r["alerts"]["or"]["causes"]
        cells = [
            name,
            r["markers"] - c["unavailable"],
            *(r["stage_hits"][k] for k in STEPS),
            *(c[k] for k in CAUSES[-4:]),
        ]
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    lines += [
        "",
        "## Ретроспективный план",
        "",
        (
            "Разрез выбран по архивной метке a. Решение проверено на a+191 по точному p_fixed, "
            "фильтр учитывает флаги контроля с 145 по 336 включительно. Указаны исключения при короткой "
            "истории, коротком хвосте и следующей метке до конца окна. Причины могут пересекаться. "
            "Рост на 0,30 получен по долям ошибок за 864 и 192 факта без отбора по результату."
        ),
        "",
        "| Ряд | Допущено | Исключения | Рост ≥0,30 | Без фильтра | OR | ADWIN | DDM | PH | CUSUM | Zmax |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, r in records:
        p = r["planned"]
        cells = [
            name,
            f"{p['eligible']}/{r['markers']}" if r["markers"] else "—",
            pack(p["reasons"].values()),
            p["plus_030"],
            *(p["alerts"][n] for n in RULES),
        ]
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    t = manifest["seconds"]
    lines += [
        "",
        "## Проверка и границы вывода",
        "",
        (
            "Метки INSECTS описывают температурные переходы, UCI Gas — изменение индикатора положительного "
            "задания третьего столбца. Они не подтверждают ухудшение качества. У записей общие данные в соседних "
            "проверках, опоры могут содержать прошлые изменения. Однородность марковского нуля не проверена. "
            "Нагрузка и попадания не оценивают E[V], FDR или мощность. Выбор разреза по метке недоступен онлайн "
            "и не даёт контроля ошибки. Семь файлов не представляют парк из ста адресов. Политики не складываются."
        ),
        "",
        (
            f"Пилот по трём строкам занял {manifest['pilot_seconds']:.2f} с. Чтение и проверка данных {t['load']:.2f} с, "
            f"поток и фиксация решений {t['continuous']:.2f} с, соединение и план {t['join']:.2f} с. "
            "Все такты прошли через MarkovMonitor, флаги вычислены прямым вызовом River и Chart. "
            "Первые блоки и первые подходящие планы дополнительно сверены с OR через API. "
            f"На доступных тактах максимум ошибки log p равен {max(v['max_log_p_error'] for v in total.values()):.3g}. "
            f"Точных перепроверок G, A, F в полосе 10⁻⁷ потребовалось {sum(v['threshold_fallbacks'] for v in total.values())}. "
            "Отклонений от протокола нет."
        ),
        "",
        (
            "[Сводка и порядок полей](summary.json) · [Манифест](../results/manifest.json) · [Протокол](../results/protocol.md). "
            "В JSON.GZ индексы файла с нуля, такты блока и разрезы с единицы. В flags перечислены все имена на такте. "
            "Значения p_now показаны с округлением вверх, решения приняты по точным дробям. "
            "В crossings у плана учитывается только p_fixed. В windows для каждого окна приведены задержки, "
            "профиль переходов при наличии полных данных и все четыре логарифма. Проверка из каталога code"
        ),
        "",
        "~~~powershell",
        r".\.venv\Scripts\python.exe -B -X utf8 experiments/E238-markov-field/reproduce.py --verify",
        "~~~",
        "",
    ]
    return "\n".join(lines)
