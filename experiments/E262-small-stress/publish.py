"""Compact tables for E262 and E263. No simulations or model selection."""

import argparse
import hashlib
import json
from pathlib import Path

STRESS = Path(__file__).resolve().parent
FIELD = STRESS.parent / "E263-small-sdwpf"
CODE = STRESS.parents[1]
BASE = STRESS.parent / "E260-small-deadline"
OLD = STRESS.parent / "E253-sdwpf"
DOC = CODE / "docs/research/hidden-onset/stress.json"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def emit(path, text, verify):
    raw = (text.rstrip() + "\n").encode("utf-8")
    if verify:
        if path.read_bytes() != raw:
            raise ValueError(path)
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)


def interval(a, scale):
    v, l, h = a
    return f"{scale * v:.5f} [{scale * l:.5f}, {scale * h:.5f}]"


def stress(d):
    lines = [
        "# E262 · Что выдерживает E260",
        "",
        "Каждая строка описывает один адрес с 19 соседними историями. Число ложных заявок за парк получено суммированием маргинальных вероятностей. Доверительное покрытие ≥95% для двух серий вместе, условно на их таблицах. Интервалы в таблице округлены до ближайшего числа, решения принимаются по полным значениям.",
        "",
        "| Фон | Сид | В срок, % | E[V] | Рано / поздно / нет | Средняя задержка в срок | Итог двух серий |",
        "|---|---:|---|---|---|---:|---|",
    ]
    for k, outcome in d["verdict"].items():
        for i, series in enumerate(d["series"]):
            r = series[k]
            assert sum(r[z] for z in ("early", "late", "none", "timely")) == 120000
            lines.append(
                f"| {k} | {26211 + i} | {interval(r['power'], 100)} | {interval(r['EV'], 1)} | {r['early']} / {r['late']} / {r['none']} | {r['mean_inclusive']:.2f} | {outcome} |"
            )
    lines += [
        "",
        "open означает недостаточную точность для решения, fail — нарушение хотя бы одного критерия в обеих сериях. Доли измерены для заранее заданного U. Задержка включает первый изменённый факт. Уровни не выравнивались, превосходство по задержке не проверялось.",
        "",
        "В исходном A оба низа мощности выше цели. Первый верх E[V] едва превышает бюджет, поэтому эта проверка отдельно оставляет A открытым. Доказательство E260 сохраняется при его предпосылках. В shared10 и shared50 общая инновация используется в 10% и 50% тактов. В copies все опоры совпадают. В oneQ и twoQ учитываются только 95 и 90 полностью штатных адресов. Во всех пяти случаях провален критерий чувствительности.",
        "",
        "В halfHL и HL для мощности один H заменён на U со штатной опорой A. Для уровня парк содержит по 50 штатных H и L. Половинная неоднородность оставляет уровень открытым, полная нарушает его.",
    ]
    for i, series in enumerate(d["series"]):
        null = series["HL"]["null_HL"]
        lines.append(
            f"На сиде {26211 + i} в HL у H было {null[0][0]} заявок против {null[1][0]} у L при 160 000 проверок на тип."
        )
    lines += [
        "",
        "Для первых шести фонов меняется только закон контроля цели. Условно на всех историях контроль под U имеет плотность mix относительно контроля A на первом остановленном префиксе. Для оценки нуля используем 1/mix на выпущенной заявке и ноль иначе. M≥1, так как A допустима при максимизации, поэтому вклад ограничен 0,08. Это позволяет применить эмпирическую границу Бернштейна. На HL и halfHL используются прямые нули и два отдельных интервала Клоппера–Пирсона. Корреляция внутри группы не даёт информации о хвосте числа одновременных тревог из этих маргинальных расчётов.",
        "",
        "[Протокол](../README.md) · [Числа](../results/summary.json) · [Архив](../../E263-small-sdwpf/report/REPORT.md)",
    ]
    return "\n".join(lines)


def archive(d, z):
    a = d["natural"]
    lines = [
        "# E263 · Перенос E260 на SDWPF",
        "",
        f"В {d['n']} срезах из {d['groups']} групповых опор доступны {d['full']} полных контролей. В исходной хронологии {d['archive']['raw']['alerts']} первых заявок. В срок попали {a['success']} из {a['labels']} внешних меток, сильных меток {a['strong']}. Метки выделены на 34 других турбинах и не удостоверяют деградацию. Естественный перенос остаётся открытым. Число ложных заявок неизвестно.",
        "",
        f"Средняя корреляция внутри групп {d['mean_corr']:.3f}. Диапазон средних по группам {z['corr_range'][0]:.3f}–{z['corr_range'][2]:.3f}. Медианный межквартильный размах частот 01 и 11 равен {z['median_group_iqr'][0]:.4f} и {z['median_group_iqr'][1]:.4f}. Корреляция битов и вероятность общей инновации E262 измеряют разные величины.",
        "",
        "## Вмешательства с такта 145",
        "",
        "| Ветвь | Ошибок в окне, % | В срок | Новых | Поздно | Нет | В срок на сильных | Ступени в окне |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for k, r in d["archive"].items():
        assert r["timely"] + r["late"] + r["none"] == d["n"]
        lines.append(
            f"| {k} | {100 * r['errors'] / d['window_ticks']:.2f} | {r['timely']} | {r['new']} | {r['late']} | {r['none']} | {r['strong_hits']}/{r['strong']} | {r['funnel']} |"
        )
    lines += [
        "",
        f"raw — исходный прогноз с условным отсчётом от 145, day — замена на суточную инерцию, flip1 и flip2 — искусственное инвертирование. В day исходный прогноз сохранён на {d['missing_lags']} из {d['window_ticks']} доступных тактов окна из-за неполных лагов. Полных окон {d['full_window']}. Ветви имеют один и тот же префикс. Новым считается попадание без попадания в raw. Показатели для внесённых изменений и отобранных сильных окон описательные.",
        "",
        "## Замена только 19 соседних опор",
        "",
        "| Сид | В срок с A | В срок с SDWPF | Потеряно | Приобретено | Ступени с SDWPF | Отказы в исходный такт по долям / весу / баллу |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for seed, entry in d["swap"].items():
        loss = z[seed]["failure_at_matched_tick"]
        assert sum(loss.values()) == entry["lost"]
        assert entry["model"]["timely"] - entry["lost"] + entry["gained"] == entry["real"]["timely"]
        lines.append(
            f"| {seed} | {entry['model']['timely']} | {entry['real']['timely']} | {entry['lost']} | {entry['gained']} | {entry['real']['funnel']} | {loss['rates']} / {loss['weight']} / {loss['score']} |"
        )
    lines += [
        "",
        "В каждой строке 2300 одинаковых для пары синтетических целевых путей U. Критерий 80% на реальных опорах провален в обеих сериях. Ступени показывают число путей, где в срок был флаг, затем прошли также ограничения долей, M/mix и силы. Это вложенные условия на одном такте. Последний столбец проверяет только потерянные пары и фиксирует момент заявки с A.",
        "",
        "В E260 M показывает, во сколько раз максимальное правдоподобие всех наблюдавшихся переходов больше правдоподобия при A. При замене соседей mix и текущий флаг сохраняются. Только M в ограничении M/mix≤0,08 меняется. На потерянных парах медианный рост log₁₀ M составил "
        + " и ".join(f"{z[k]['log10_profile_ratio_quartiles'][1]:.2f}" for k in d["swap"])
        + ". Это описание отобранных потерь. Замена опор одновременно меняет зависимость, различия матриц и расстояние до A. Выделить долю каждой причины по этой подстановке нельзя. Удаление ограничения потребует заново обосновать собственный вес ранга и контроль уровня.",
        "",
        "[Протокол](../README.md) · [Числа](../results/summary.json) · [Диагностика](../results/explanation.json)",
    ]
    lines += [
        "",
        "## Нагрузка по периодам исходного архива",
        "",
        "Указаны только периоды с заявками. Такты считаются по фактам конкретной турбины. Попадание заявок в один период не означает одновременного выпуска или ложности.",
        "",
        "| Начало периода | Заявки | Первый такт | Последний такт |",
        "|---|---:|---:|---:|",
    ]
    for row in d["active_periods"]:
        lines.append(f"| {row['cut']} | {row['alerts']} | {row['first']} | {row['last']} |")
    return "\n".join(lines)


def main(verify):
    d = read(STRESS / "results/summary.json")
    f = read(FIELD / "results/summary.json")
    rows = read(FIELD / "results/rows.json")
    f["active_periods"] = []
    for i, period in enumerate(read(OLD / "results/periods.json")):
        ticks = [r["raw"][0] for r in rows if r["period"] == i and r["raw"][0]]
        if ticks:
            f["active_periods"].append(
                {"cut": period["cut"], "alerts": len(ticks), "first": min(ticks), "last": max(ticks)}
            )
    assert sum(r["alerts"] for r in f["active_periods"]) == f["archive"]["raw"]["alerts"]
    z = read(FIELD / "results/explanation.json")
    result = {"E262": d, "E263": f, "diagnostic": z, "production_ready": False}
    for path, text in [(STRESS, stress(d)), (FIELD, archive(f, z))]:
        emit(path / "report/REPORT.md", text, verify)
        files = [
            *path.glob("*.py"),
            *path.glob("results/*"),
            path / "README.md",
            path / "report/REPORT.md",
            Path(__file__),
            BASE / "calibration.py",
            BASE / "locked.py",
            BASE / "kernel.py",
            CODE / "fleetcal/small_deadline.py",
        ]
        files.extend(CODE / key for key in read(BASE / "report/manifest.json")["sha256"] if key.endswith(".py"))
        if path == FIELD:
            files.extend(
                [
                    OLD / "run.py",
                    OLD / "extract.py",
                    OLD / "results/periods.json",
                    OLD / "results/labels.json",
                    src_file(),
                    STRESS / "results/cal-0.json",
                ]
            )
        hashes = {v.relative_to(CODE).as_posix(): sha(v) for v in sorted(set(files))}
        emit(path / "report/manifest.json", json.dumps({"state": "complete", "sha256": hashes}, indent=2), verify)
        print(path.name, len(hashes))
    emit(DOC, json.dumps(result, indent=2), verify)


def src_file():
    return OLD / "tmp/sdwpf.parquet"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    main(parser.parse_args().verify)
