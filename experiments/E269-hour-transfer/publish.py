"""Audit first events from disk, publish selection and paired outcomes."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
REPORT = HERE / "report"
HOURS = ("00", "06", "12", "18")
SETS = ("sdwpf", "bdg2", "dwd")
SEEDS = (26811, 26812)


def check(key):
    return json.loads((OUT / (key + ".json")).read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stats(p):
    original = np.array(p["first"])
    assert int(np.sum(original > 0)) == p["r"]
    events = p["events"]
    for k, item in events.items():
        t, s = np.array(item["first"]), np.array(item["s"])
        timely = (t >= s) & (t < s + 192)
        observed = (original >= s) & (original < s + 192)
        gained = timely & ~observed if k != "U" else timely
        assert np.all((0 <= t) & (t <= 720))
        assert np.sum(timely) == item["hit"] and np.sum(gained) == item["new"]
        assert gained.reshape(12, 100).sum(1).tolist() == item["by_cut"]
        assert np.sum(t == 0) == item["none"]
        assert np.sum((t > 0) & (t < s)) == item["early"]
        assert np.sum(t >= s + 192) == item["late"]
        if "gates" in item:
            gates = np.array(item["gates_per_row"])
            assert np.all(gates[timely] == 4)
            assert [(gates >= i).reshape(12, 100).sum(1).tolist() for i in range(1, 5)] == item["gates"]
    calendar = np.array([events[h]["by_cut"] for h in HOURS])
    return {
        "r": p["r"],
        "flip": events["s145"]["new"],
        "u": events["U"]["new"],
        "phase_hits": calendar.sum(axis=1).tolist(),
        "sum": int(calendar.sum()),
        "phase_range_pp": float(np.ptp(calendar.mean(axis=1))),
        "period_range_pp": float(np.ptp(calendar.mean(axis=0))),
        "gates": {k: np.sum(events[k]["gates"], axis=1).tolist() for k in ["s145", "U"]},
    }


def compile_results():
    manifest = check("manifest")
    for f, h in manifest["outputs"].items():
        assert digest(OUT / f) == h
    rows = {}
    for dataset in SETS:
        info = check(dataset)
        assert info["last_audit"] < info["first_ref"] < info["actual_start"]
        mapping = {}
        for h in info["selection"]:
            accepted = []
            for key, score in h["tests"].items():
                wins = score["wins"]
                losses = score["losses"]
                ok = (
                    h["days"] >= 45
                    and 3**wins >= 5760 * 2 ** (wins + losses)
                    and h["scores"][key] < h["scores"]["full"]
                )
                assert ok == score["pass"]
                if ok:
                    accepted.append(key)
            selected = min(accepted, key=h["scores"].get) if accepted else "full"
            assert selected == h["selected"]
            if selected != "full":
                mapping[h["hour"]] = selected
        series = {str(s): {k: stats(p) for k, p in check(f"{dataset}-{s}").items()} for s in SEEDS}
        improves = info["brier"]["adaptive"] < info["brier"]["full"]
        gain = all(
            v["adaptive"]["sum"] > v["full"]["sum"] and v["adaptive"]["r"] <= v["full"]["r"] for v in series.values()
        )
        transfer = all(min(v["full"]["flip"], v["full"]["u"]) >= 960 for v in series.values())
        rows[dataset] = {
            "selected": mapping,
            "brier": info["brier"],
            "eligible": info["eligible"],
            "complete": info["complete"],
            "series": series,
            "hour_criterion": ("pass" if improves and gain else "fail") if mapping else "open",
            "transfer_full": ("pass" if transfer else "fail") if dataset != "sdwpf" else "development",
        }
    return rows


def main(verify):
    rows = compile_results()
    table = [
        "| Архив | Сид | История | R | Инверсия | U | 00 | 06 | 12 | 18 | Всего по часам |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ds, r in rows.items():
        for seed, values in r["series"].items():
            for method, m in values.items():
                table.append(
                    f"| {ds} | {seed} | {method} | {m['r']} | {m['flip']} | {m['u']} | "
                    + " | ".join(map(str, m["phase_hits"]))
                    + f" | {m['sum']} |"
                )
    assert [r["hour_criterion"] for r in rows.values()] == ["open", "fail", "pass"]
    assert all(rows[k]["transfer_full"] == "fail" for k in ["dwd", "bdg2"])
    neighbor = check("neighbor_check")
    lines = []
    for seed in SEEDS:
        c = neighbor[str(seed)]["counts"]
        for key in ["real", "model"]:
            lines.append(f"{seed} {key:5} " + " ".join(f"{n:3}" for n in c[key]))
    report = f"""# E269. В какой час полезна сезонная история

[Протокол](../README.md) · [Сводка и выбранные часы](summary.json) · [Разбор соседей](../diagnosis/README.md) · [Входы и выходы](../results/manifest.json)

**Правило выбора контекста прошло на DWD.** На BDG2 стало проще прогнозировать ошибку, но обнаружение не улучшилось. На SDWPF тест оставил исходную историю во всех часах. Критерий переноса неизменённого full на оба внешних источника не пройден.

## Выбор данных до старта

Вместо выбора часа выдачи заявки проверяем, какую историю использовать для текущего часа. Монитор остаётся активным на всех доступных фактах. Один день на каждую фазу даёт максимум один голос по среднему Brier на общих наблюдениях 100 адресов. Это учитывает общие события внутри дня. При условном нуле из протокола риск хотя бы одного ложного отбора не выше 0,05 по 288 проверкам. Отбор не гарантирует сохранения преимущества на будущем сезоне. Базовые часы берутся по метке архива, для DWD в UTC.

| Источник | Выбранные часы | Brier full → с отбором | Brier при принудительном выборе того же часа |
|---|---|---:|---:|
| [SDWPF](../results/sdwpf.json) | нет | 0,06186 → 0,06186 | 0,06627 |
| [BDG2](../results/bdg2.json) | ±3 ч для 02, 03, 07, 10. ±1 ч для 04, 08, 09 | 0,10821 → 0,10422 | 0,11557 |
| [DWD](../results/dwd.json) | сезон и ±1 ч для 06, 07, 12, 13, 18, 19, 20. Сезон для 10, 15. Пять лет целиком для 11, 14 | 0,09854 → 0,09798 | 0,10108 |

В DWD пять лет целиком дали 0,09808, сезон без часа 0,09803, сезон и ±1 час 0,09754. Это описательные значения на отложенном контроле. Результат отбора объединяет эффект длины истории и совпадения фазы. Из него нельзя вывести самостоятельный причинный эффект сезона. Для SDWPF и BDG2 многолетнего сезонного профиля нет. BDG2 содержит местные календарные ряды разных площадок, одновременность физического получения не предполагается доказанной.

В таблице Brier рассчитан по всем доступным фактам, в том числе по адресам без полной группы опор. В [дополнительной проверке](coverage.json) на допущенных группах SDWPF результат тот же, на BDG2 из 775 839 наблюдений доступны 506 497 и Brier меняется с 0,10598 до 0,10049. На DWD из 864 000 доступны 849 600 и Brier меняется с 0,09841 до 0,09787. Раздельные знаменатели не меняют вывода.

[Инструкция и формула теста](../../../docs/hour-match.md) · [Пример входа DWD](dwd-scores.json)

## Что увидел E260

{chr(10).join(table)}

Инверсия начинается на 145-м доступном такте. В четырёх следующих столбцах стартуем по часам сетки, срок — 192 доступных факта. В обоих случаях считаем только новые первые попадания относительно исходного пути той же ветви. Для U цель полностью модельная со скрытой датой, реальны только 19 соседних опор. Знаменатель каждого столбца 1200, последнего 4800. Два повтора и четыре времени используют те же данные. R — наблюдаемое число первых заявок на исходных рядах, их ложность не размечена. Равенство фактических уровней и полевой E[V] не установлены.

Для SDWPF доступны все 1200 полных путей. На DWD есть 1180 из 1200. На BDG2 полные группы опор получены только для 720 адресо-периодов, из них 406 имеют 720 контрольных фактов и 718 — полное первичное окно. Потери покрытия входят в критерий переноса. Даже среди 720 пригодных опор full дал только 159 и 151 новое попадание при s=145. Здесь часовые показания и лаг шесть часов вместо ветра на десятиминутной сетке. Параметры алгоритма и число тактов сохранены, физический срок другой. На обоих внешних источниках параметры таблиц вероятностей обучены заново по прежней процедуре. Это перенос алгоритма, без подбора порогов.

## Почему проваливаются первые периоды

На SDWPF среднее по 12 периодам менялось между часами начала на 2,67 и 4,25 процентного пункта в двух сериях. Среднее по четырём часам между периодами менялось на 94,75 и 81,00 пункта. Почасовой выбор не устраняет провал. Все 1200 целей с инверсией на такте 145 получили флаг и прошли область переходов. Ограничение M/mix пропустило 967 и 1033 пути, порог балла — 961 и 1019. После вычета совпадений осталось 960 и 1019 новых попаданий.

[Дополнительная замена соседей](../results/neighbor_check.json) оставляет биты цели и все её флаги без изменений. Ниже — новые попадания из 100 по каждой дате. Модельный банк представляет независимые истории A.

```text
сид   банк   01  02  03  04  05  06  07  08  09  10  11  12
{chr(10).join(lines)}
```

В первые два периода это 43 → 192 и 75 → 193 из 200. Замена банка меняет решение на тех же траекториях. Она не доказывает физическую причину расхождения и не обосновывает замену реальных данных искусственными при эксплуатации. Снимать ограничение M/mix без нового доказательства уровня нельзя.

## Проверка и отклонения

На BDG2 исправлено обращение к границе года в pandas до получения его результатов. В дополнительном расчёте для Ruff явно связана переменная замыкания, первичная версия сохранена в diagnosis/check.py.orig и результаты совпали. При повторе исходный SDWPF воспроизвёл выпуски E268 streams на неизменённых данных, при инверсии и U. Даты и исходы SDWPF были известны, BDG2 ранее использован в E193. DWD — новая сеть измерения ветра, не второй парк турбин. Список станций ограничен наличием опубликованных файлов, маски будущей доставки неизвестны. Для голоса требуется покрытие 90%, критерий относится к дням сравнения с учётом пропусков. Факт прохождения критерия по архиву не устанавливает полевую мощность.

Источник измерений ветра — [Deutscher Wetterdienst, Climate Data Center, 10-minute station observations of wind for Germany](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/wind/historical/). Преобразования и сравнения выполнены в fleetcal. Для повторения из code при наличии исходных архивов выполнить run.py --verify, diagnosis/check.py --verify и publish.py --verify в каталоге эксперимента. Для загрузки DWD служит fetch.py. Верификация требует того же снимка каталога и ZIP.
"""
    REPORT.mkdir(exist_ok=True)
    for name, val in [("summary.json", json.dumps(rows, indent=2)), ("REPORT.md", report)]:
        path = REPORT / name
        if verify:
            assert path.read_bytes() == val.encode()
        else:
            path.write_bytes(val.encode())
    files = [
        HERE / f
        for f in [
            "publish.py",
            "diagnosis/README.md",
            "diagnosis/check.py",
            "diagnosis/check.py.orig",
            "diagnosis/scores.py",
            "report/coverage.json",
            "report/bdg2-scores.json",
            "report/dwd-scores.json",
            "report/sdwpf-scores.json",
            "results/manifest.json",
            "results/neighbor_check.json",
            "report/summary.json",
            "report/REPORT.md",
        ]
    ]
    spec = json.dumps({f.relative_to(HERE).as_posix(): digest(f) for f in files}, indent=2).encode()
    if verify:
        assert (REPORT / "sha256.json").read_bytes() == spec
    else:
        (REPORT / "sha256.json").write_bytes(spec)
    print("\n".join(table))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    main(p.parse_args().verify)
