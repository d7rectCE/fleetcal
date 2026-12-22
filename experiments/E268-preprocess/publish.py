"""Audit E268 from the saved first decisions and produce a text table."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
REPORT = HERE / "report"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def read(f):
    return json.loads((OUT / f).read_bytes())


def check(row):
    rec = read(f"{row['tag']}-{row['seed']}.json")
    assert row == rec["result"]
    log = rec["log"]
    assert sum(log["window"]) == row["window_count"]

    def hit(t, start=145):
        return (t >= start) & (t < start + 192)

    u = hit(np.array(log["u_first"]), np.array(log["u_date"]))
    assert int(u.sum()) == row["substitution"]["timely"]
    clean = hit(np.array(log["original"]["first"]))

    def blocks(v):
        return v.reshape(12, 100).sum(1).tolist()

    by = {"U": blocks(u)}
    for k, events in row["archive"].items():
        t = np.array(log[k]["first"])
        h = hit(t)
        new = h & ~clean
        assert np.all((0 <= t) & (t <= 720))
        assert np.all((t == 0) == (np.array(log[k]["first_retained"]) == 0))
        assert [int(r.sum()) for r in (t > 0, h, new, clean & ~h, (t > 0) & (t < 145), t >= 337, t == 0)] == [
            events[q] for q in ["alerts", "timely", "new", "lost", "early", "late", "none"]
        ]
        assert events["input_rate"] == sum(log[k]["before"]) / (1200 * 192)
        assert events["output_rate"] == sum(log[k]["after"]) / sum(log["window"])
        by[k] = {
            "new": blocks(new),
            "alerts": blocks(t > 0),
            "input_errors": blocks(np.array(log[k]["before"])),
            "output_errors": blocks(np.array(log[k]["after"])),
            "retained": blocks(np.array(log["window"])),
        }
    return by


def main(verify):
    m = read("manifest.json")
    assert m["status"] == "complete"
    for base, key in [(HERE.parents[1], "inputs"), (OUT, "outputs")]:
        for f, h in m[key].items():
            assert digest(base / f) == h, f
    summary = read("summary.json")
    streams = read("streams.json")
    for path, expected in streams["sha256"].items():
        assert digest(HERE.parents[1] / path) == expected
    replay = []
    for item in streams["series"]:
        data = read(f"stream-{item['seed']}.json")
        assert data["result"] == item
        replay.append(
            f"| {item['seed']} | {item['archive']['original']['alerts']} | {item['substitution']['timely']} | "
            f"{item['archive']['flip']['new']} | {item['archive']['day']['new']} |"
        )
    blocks = {f"{s['tag']}-{s['seed']}": check(s) for s in summary}
    assert len(blocks) == 16
    lines = [
        "| Вход | Сид | Связь | Лаг | Пары | R | U | Инверсия | Сутки |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in summary:
        a = s["audit"]
        r = s["archive"]
        lines.append(
            f"| {s['tag']} | {s['seed']} | {a['abs_corr']:.4f} | {a['lag']} | {a['pairs']} | {r['original']['alerts']} | {s['substitution']['timely']} | {r['flip']['new']} | {r['day']['new']} |"
        )
        assert a["incomplete"] == [51] and a["groups"] == 0 and s["decision"] == "fail"
    assert all(
        x["archive"]["flip"]["new"] >= 960 and x["substitution"]["timely"] < 960 for x in summary if x["tag"] == "full"
    )
    plot = "\n".join(
        f"{key:7} {seed} " + " ".join(f"{n:3}" for n in blocks[f"{key}-{seed}"]["flip"]["new"])
        for key in ["raw", "full"]
        for seed in [26811, 26812]
    )
    text = f"""# E268. Что сохраняется после обработки входа E260

[Протокол](../README.md) · [Результаты](../results/summary.json) · [По периодам](periods.json) · [Хеши](../results/manifest.json) · [Условия преобразования](../../../docs/error-transform.md)

**Общий критерий full опровергнут.** На внесённой инверсии достигнут ориентир 960 новых своевременных заявок из 1200 в обеих сериях. При подстановке реальных обработанных опор к модельной цели U ориентир не достигнут. Остаются парные отказы и недостаточное покрытие адреса 52. Штатный полевой уровень неизвестен.

{chr(10).join(lines)}

Связь — средний модуль скалярного произведения центрированных нормированных рядов внутри групп, с нулями на пропусках после центрирования. Лаг — число предупреждений о шестом лаге из 100, пары — о нарушении совместных условий из 4950. Для проверки общей матрицы отдельных отвержений нет. Нумерация адресов в поле incomplete начинается с нуля. Для disjoint используется сжатая сетка. Тесты не удостоверяют независимость или отсутствие памяти. R — наблюдаемые заявки на исходных данных. Называть их ложными без разметки нельзя.

U — первые заявки в срок на модельном ухудшении с неизвестной датой, замена затрагивает только 19 соседей. Последние два столбца — новые своевременные первые заявки относительно того же исходного потока для данного варианта. Изменение вносится с такта 145 до обработки. Все три знаменателя равны 1200. Непосредственное сравнение мощностей при одинаковом фактическом уровне здесь невозможно.

### Доля новых попаданий на инверсии по периодам, процентов

```text
режим   сид   01  02  03  04  05  06  07  08  09  10  11  12
{plot}
```

В каждом столбце 100 адресов одной отсечки. В первые два периода full крайне нестабилен. Оба сида используют те же архивные отрезки. Вывод ограничен проверенными вмешательствами, 1200 срезов не являются независимыми испытаниями. Вариант factor дал 973 против 962 у full в первой серии и 988 против 996 во второй. Порядок меняется. Основное правило сохранено. Сокращение числа диагностических отказов при прореживании сопровождается потерей наблюдений, а часовой лаг меняет смысл.

В основной серии V получены из одного генератора последовательными отрезками, длина которых зависит от маски доступности каждого адреса. При внешней маске это не меняет закон независимых чисел. Для точного онлайн-повтора без знания будущих пропусков нужны отдельные потоки. См. [дополнительную проверку](../streams.md). После сверки исправлено описание порядка factor и full, исходные числа не менялись.

На full за 192 факта средняя исходная частота ошибок около 9,72% становится долей единиц 14,96% и 15,05%. При инверсии из 44,29% и 44,22% получаем 50,12% и 49,95%. Поэтому достижение порога на вмешательстве не равносильно доказанной мощности 80% на переходе 15% → 45%. Внешние турбины неизменны, совместный сбой с ними не проверялся. Шумовой контроль хорошо проходит подстановку U, но полностью теряет внесённый сигнал.

### Дополнительный повтор с отдельными генераторами

| Сид серии | R | U | Инверсия | Сутки |
|---|---:|---:|---:|---:|
{chr(10).join(replay)}

Для [повтора](../results/streams.json) публичный интерфейс сформировал {streams["api_rows_matched"]} исходных траекторий по 1440 бит с полным побайтовым совпадением. Команда из code — `python -B -X utf8 experiments/E268-preprocess/streams.py --verify`. Первая серия на инверсии ровно на пороге. Вывод о непрохождении совокупного критерия сохраняется.

### Воспроизведение

Исходный поток, инверсия и суточный стресс raw совпали с E263 по первым решениям и ошибкам, а подстановка raw с E267. Для первой группы каждой обработки проверены флаги и решения публичного API. Анализ первых решений по периодам добавлен после расчётов, без смены критерия. При первом запуске одинаковые имена скриптов привели к ошибке импорта до записи первой ячейки. Исправлен путь к E267. Изменений протокола не было. Из code выполнить `python -B -X utf8 experiments/E268-preprocess/run.py --verify` и `python -B -X utf8 experiments/E268-preprocess/publish.py --verify`.
"""
    REPORT.mkdir(exist_ok=True)
    for name, value in [("REPORT.md", text), ("periods.json", json.dumps(blocks, indent=2))]:
        if verify:
            assert (REPORT / name).read_bytes() == value.encode()
        else:
            (REPORT / name).write_bytes(value.encode())
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    main(parser.parse_args().verify)
