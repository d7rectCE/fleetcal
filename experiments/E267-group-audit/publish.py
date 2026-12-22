"""Rebuild E267 console tables and verify all inputs and outputs."""

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
REPORT = HERE / "report"


def read(name):
    return json.loads((OUT / name).read_bytes())


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def publish(verify):
    m = read("manifest.json")
    for root, kind in [(HERE.parents[1], "inputs"), (OUT, "outputs")]:
        for f, d in m[kind].items():
            assert sha(root / f) == d, f
    a = read("audit.json")
    s = read("summary.json")
    d = read("diagnostic.json")
    rows = read("rows.json")
    assert len(rows) == s["n"] == 1200
    table = [
        "| Разбиение | Разброс ↓ | Зависимость ↓ | Группы с отказом | R | U₁ | U₂ |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for k, p in a["plans"].items():
        assert sum(r[k] > 0 for r in rows) == s["raw"][k]
        values = []
        for seed, block in s["paired"].items():
            nt = sum(r[seed]["s"] <= r[seed][k] < r[seed]["s"] + 192 for r in rows)
            assert nt == block[k]["timely"]
            values.append(nt)
        t, u = p["audit"]
        table.append(
            f"| {k} | {t:.8f} | {u:.5f} | {len(p['rejected_groups'])}/5 | {s['raw'][k]} | {values[0]} | {values[1]} |"
        )
    assert a["status"] == "insufficient" and not a["both_improved"] and not s["transfer_pass"]
    assert a["insufficient"] == ["52"] and d["lag6_rejections"] == 100
    assert all(v["pairs"] == v["rejected"] for v in [d["all"], d["eligible_only"]])
    assert all(
        all(not t["heterogeneity"]["reject"] and t["lag6"]["reject"] and t["synchronous"]["reject"] for t in p["tests"])
        for p in a["plans"].values()
    )
    packed = read("packed.json")
    text = f"""# E267. Подбор соседей на SDWPF

[Протокол](../README.md) · [Диагностика](../results/audit.json) · [Перенос](../results/summary.json) · [Журнал](../results/rows.json) · [Проверка пар](../results/diagnostic.json)

**Первичный вердикт — недостаточно данных для допуска.** У № 52 в диагностике 6614 из 8640 наблюдений при минимуме 90%. Совместное правило также не улучшило обе метрики и все пять групп получили отказы. Вторичный ориентир переноса 80% опровергнут на этих срезах. Автоматический запуск исключён.

{chr(10).join(table)}

Разброс — среднее попарное квадратичное расстояние в координатах arcsin √p переходов. Зависимость — средний модуль скалярного произведения нормированных рядов на общей сетке. Рисунок в консольном формате показывает её величину, один блок примерно 0,02.

```text
{chr(10).join(f"{k:<13} {'█' * round(p['audit'][1] * 50)} {p['audit'][1]:.5f}" for k, p in a["plans"].items())}
нижняя грань  {"█" * round(a["dependence_floor"] * 50)} {a["dependence_floor"]:.5f}
```

R — число первых заявок на 1200 реальных срезах при исследовательском проигрывании даже после отказа. Ложность неизвестна. U₁ и U₂ — первые заявки в срок из 1200 при замене 19 модельных историй на реальные. С полностью модельными соседями получено 978 и 976. Совместное правило относительно ID приобрело 50 и 37, потеряло 57 и 68. Обе серии используют одни архивные опоры. Эти доли не оценивают полевую мощность. Об уровне E[V] и преимуществе при равном уровне вывода нет.

## Почему перестановки недостаточны

На календарной диагностике логарифм отношения правдоподобий по лагу 6 превысил порог на всех 100 адресах. Парная проверка отвергла совместную гипотезу независимости и однородного первого порядка хотя бы в одном направлении у всех {d["all"]["pairs"]} пар. Это не изолирует причину. Проверка разных матриц при общей марковской модели отдельно ни в одной группе не дала отвержения. Равенство матриц отсюда не следует.

Адреса 1–6 попарно конфликтуют. Любое разбиение на пять групп кладёт минимум два из них вместе. Кроме того, для единичных нормированных рядов z и групповых сумм S сумма квадратов норм S не меньше квадрата нормы суммы всех z, делённого на пять. Вычитая диагональ и деля на 1900 упорядоченных пар внутри групп, получаем нижнюю границу {a["dependence_floor"]:.6f} для средней абсолютной связи с точностью вывода. Это геометрия конкретной матрицы наблюдений, не нижняя граница генеральной корреляции или E[V].

## Ограничения и воспроизведение

Раздельные отрезки времени защищают от прямого подсматривания. Для группового теста после отбора нужен нуль условно на обучении и внешней маске наблюдений. Один только порядок дат этого не гарантирует. Парная проверка охватывает все 9900 направлений независимо от выбора соседей. Значение 0,05 в диагностике ограничивает вероятность хотя бы одного ошибочного отвержения при этих условиях. Это отдельная величина от бюджета заявок E260.

В [дополнительном расчёте](../packed.md) по [сжатым историям](../results/packed.json) без заполнения пропусков тест шестого предыдущего факта выдал {packed["rejected"]} предупреждений из {packed["tested"]} для {packed["addresses"]} адресов в {packed["periods"]} периодах из 12. Остальные истории могут содержать нарушения, которые этот тест не выявляет. Календарная и сжатая проверки используют разные длины, индексы и поправки. Сравнение их долей не выделяет эффект пропусков.

Диагностика закончилась {s["last_screen"]}, самая ранняя поздняя опора началась {s["first_history"]}. Шаг архива — десять минут, дедлайн — 192 доступных факта. В E253 бинарная ошибка сравнивает индикаторы ветра в моменты t и t−6. Ошибка в t−6 использует тот же индикатор t−6. Общий вход может давать память, причинный вклад не установлен. Здесь проверяется модель на календарной сетке с внешней маской. Отвержение не доказывает нарушение бюджета в сжатом потоке E260.

После расчёта дополнительный разбор прямыми таблицами и log Γ подтвердил {d["eligible_only"]["rejected"]} из {d["eligible_only"]["pairs"]} конфликтов среди оставшихся 99 адресов. CLI воспроизвёл весь JSON диагностики. Первичная процедура не менялась. В дополнительном скрипте тип NumPy приведён к Python для записи JSON. Запуски из code — run.py --verify, diagnose.py --verify и publish.py --verify из каталога эксперимента. [Математика и CLI](../../../docs/group-audit.md).
"""
    REPORT.mkdir(exist_ok=True)
    file = REPORT / "REPORT.md"
    if verify:
        assert file.read_bytes() == text.encode()
    else:
        file.write_bytes(text.encode())
    files = [
        HERE / "packed.md",
        HERE / "packed.py",
        HERE / "check_plan.py",
        OUT / "packed.json",
        file,
        HERE / "diagnose.py",
        HERE / "publish.py",
        OUT / "manifest.json",
        OUT / "diagnostic.json",
        OUT / "pairs.json",
    ]
    manifest = json.dumps({f.relative_to(HERE).as_posix(): sha(f) for f in files}, indent=2).encode()
    if verify:
        assert (REPORT / "sha256.json").read_bytes() == manifest
    else:
        (REPORT / "sha256.json").write_bytes(manifest)
    print("\n".join(table))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    publish(p.parse_args().verify)
