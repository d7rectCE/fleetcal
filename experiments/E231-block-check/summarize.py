"""E231. Validate all matrix inputs and summarize both independent series."""

import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta

DIR = Path(__file__).resolve().parent
DATA = DIR / "results"
REPORT = DIR / "report"
NAMES = ("adwin", "ddm", "ph", "or")
METHODS = [f"{d}_{rule}" for d in NAMES for rule in ("strict", "confirm")] + ["mean"]
NULLS = ("iid", "repeat", "repeat24", "markov", "season")
SHIFTS = ("step45", "step25", "ramp")
TAIL = 0.05 / (2 * 2 * 9 * 8)
SEEDS = (23101, 23102)


def cp(x, n):
    low = 0.0 if x == 0 else float(beta.ppf(TAIL, x, n - x + 1))
    high = 1.0 if x == n else float(beta.isf(TAIL, x + 1, n - x))
    return low, high


def display(s):
    return (
        s.replace("adwin", "ADWIN")
        .replace("ddm", "DDM")
        .replace("ph_", "PH_")
        .replace("or_", "OR_")
        .replace("_strict", " на флаге")
        .replace("_confirm", " +24")
    )


def summarize():
    state = json.loads((DATA / "status.json").read_text(encoding="utf-8"))
    assert state["state"] == "complete"
    for key, value in state["outputs"].items():
        assert hashlib.sha256((DATA / key).read_bytes()).hexdigest() == value
    rows = []
    for cell in (*NULLS, *SHIFTS):
        for seed in SEEDS:
            mat = np.load(DATA / f"{seed}-{cell}.npy", allow_pickle=False)
            a = dict(zip(state["columns"], mat.T, strict=True))
            n = len(mat)
            null = cell in NULLS
            assert n == (40000 if null else 4000)
            for d in NAMES:
                x, y = a[d + "_strict"], a[d + "_confirm"]
                assert np.all((x == 0) | ((y > 0) & (y <= x)))
                assert np.all((y == 0) | ((a[d + "_raw"] > 0) & (a[d + "_raw"] <= y)))
            for policy in ("strict", "confirm", "raw", "post"):
                union = np.min([np.where(a[f"{d}_{policy}"] == 0, 721, a[f"{d}_{policy}"]) for d in NAMES[:-1]], axis=0)
                assert np.array_equal(a[f"or_{policy}"], np.where(union == 721, 0, union))
            for method in METHODS:
                t = a[method]
                d = method.split("_")[0]
                hit = (t > 0) if null else ((t >= 241) & (t <= 432))
                count = int(hit.sum())
                factor = 100 if null else 1
                lo, hi = (z * factor for z in cp(count, n))
                raw = a.get(d + "_raw")
                post = a.get(d + "_post")
                row = {
                    "cell": cell,
                    "seed": seed,
                    "method": method,
                    "n": n,
                    "statistic": "EV" if null else "timely_probability",
                    "count": count,
                    "point": factor * count / n,
                    "lower": lo,
                    "upper": hi,
                    "issued": int((t > 0).sum()),
                    "raw_issues": int((raw > 0).sum()) if raw is not None else None,
                    "raw_flags": int(a[d + "_count"].sum()) if raw is not None else None,
                }
                if null:
                    row["status"] = "pass" if hi <= 0.05 else "fail" if lo > 0.05 else "uncertain"
                else:
                    row.update(
                        early=int(((t > 0) & (t <= 240)).sum()),
                        late=int((t > 432).sum()),
                        missing=int((t == 0).sum()),
                        penalized_delay=float(np.where(hit, t - 241, 192).mean()),
                        gate_by_deadline=int(((raw > 0) & (raw <= 432)).sum()) if raw is not None else None,
                        raw_first_timely=int(((raw >= 241) & (raw <= 432)).sum()) if raw is not None else None,
                        post_flag_by_deadline=int(((post > 0) & (post <= 432)).sum()) if raw is not None else None,
                    )
                    assert sum(row[k] for k in ("early", "count", "late", "missing")) == n
                    row["status"] = "pass" if lo >= 0.8 else "fail" if hi < 0.8 else "uncertain"
                rows.append(row)

    def combine(labels):
        return "fail" if "fail" in labels else "pass" if set(labels) == {"pass"} else "uncertain"

    results = {}
    for method in METHODS:
        scores = {
            c: combine([r["status"] for r in rows if r["cell"] == c and r["method"] == method])
            for c in (*NULLS, *SHIFTS)
        }
        scores["primary"] = combine([scores["iid"], scores["step45"]])
        results[method] = scores
    return {
        "tail": TAIL,
        "manifest_sha256": hashlib.sha256((DATA / "status.json").read_bytes()).hexdigest(),
        "verdicts": results,
        "rows": rows,
    }


def report(summary):
    def records(c, method):
        return [r for r in summary["rows"] if r["cell"] == c and r["method"] == method]

    def pair(values):
        return " / ".join(map(str, values))

    text = [
        "# E231. Что добавляет подтверждение после сигнала River",
        "",
        "[Протокол](../README.md) · [Все ячейки](metrics.csv) · [Интервалы и решения](summary.json) · [Манифест](../results/status.json)",
        "",
        "Каждая пара чисел дана в порядке сидов 23101 / 23102. На нуле в каждой серии 40 000 отдельных опор и проверок. Для каждой альтернативы — 4000. Независимые битовые ошибки имеют исходную вероятность 0,15, изменение начинается с такта 241. Успех требует первую заявку с 241-го по 432-й такт. Ранний флаг позволяет позднее подтверждение. До 432 включительно учитываются и флаги до скачка. Режим +24 разрешает проверку в кратные 24 такты до конца периода, а не только в течение 24 часов.",
        "",
        "## Сильный скачок до 45%",
        "",
        "| Правило | Любой флаг к сроку | Флаг в окне | Первая заявка в окне | Нижняя граница мощности, худшая из двух | Штрафная задержка, такты | Размер и мощность |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for method in METHODS:
        rs = records("step45", method)

        def fmt(key, rows):
            return pair(r[key] for r in rows) if rows[0][key] is not None else "—"

        text.append(
            f"| {display(method)} | {fmt('gate_by_deadline', rs)} | {fmt('post_flag_by_deadline', rs)} | {fmt('count', rs)} | {min(r['lower'] for r in rs):.3%} | {pair(round(r['penalized_delay'], 2) for r in rs)} | {summary['verdicts'][method]['primary']} |"
        )
    text += [
        "",
        "## Проверка размера",
        "",
        "В ячейках указаны числа заявок по двум сидам. Для OR +24 приведены крайние границы E[V] по обоим повторам. При расчёте для парка из 100 моделей адресная вероятность умножается на 100. На N2 сравниваются те же биты при двух единицах перестановки.",
        "",
        "| Сценарий | ADWIN +24 | DDM +24 | PH +24 | OR строго | OR +24 | Средняя | E[V] OR +24, диапазон границ | Вердикт OR +24 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    titles = [
        "Независимые биты",
        "Повтор 24 раза, L=1",
        "Те же повторы, L=24",
        "Марковская зависимость 0,6",
        "Профиль 12+12",
    ]
    for c, title in zip(NULLS, titles, strict=True):
        counts = " | ".join(
            pair(r["count"] for r in records(c, m))
            for m in ("adwin_confirm", "ddm_confirm", "ph_confirm", "or_strict", "or_confirm", "mean")
        )
        rr = records(c, "or_confirm")
        text.append(
            f"| {title} | {counts} | {min(r['lower'] for r in rr):.6f}–{max(r['upper'] for r in rr):.6f} | {summary['verdicts']['or_confirm'][c]} |"
        )
    text += [
        "",
        "## Когда сигнал остаётся слабым",
        "",
        "| Правило | Скачок до 25%, в срок | Тренд, в срок | Скачок до 25%, до конца | Тренд, до конца |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in METHODS:
        text.append(
            "| "
            + display(m)
            + " | "
            + " | ".join(pair(r[key] for r in records(c, m)) for key in ("count", "issued") for c in ("step25", "ramp"))
            + " |"
        )
    text += [
        "",
        "Столбцы до конца считают любые первые заявки, в том числе ранние. При тренде к концу срока риск достиг только 39%. Проверка средней на закрытии не способна уложиться в этот срок по расписанию.",
        "",
        "## Вывод",
        "",
        "При сильном скачке и независимых битах все четыре режима с подтверждением прошли составной критерий. Для DDM и PH строгая выдача не прошла мощность. В синтетике со слабым скачком или трендом цель в 80% за этот срок опровергнута. При сильной зависимости нуль L=1 непригоден. В N2 использование настоящих границ независимых блоков восстанавливает контроль. Для общей цепи Маркова такого вывода нет. Нулевые заявки в отдельной сезонной модели не обосновывают произвольную сезонность.",
        "",
        "Все интервалы в JSON получены инверсией биномиального распределения с хвостом 0,05/288. pass означает выполнение обоих заданных повторов, fail — опровержение хотя бы в одном, uncertain — оставшуюся неопределённость. Результаты отдельных политик не складываются в один бюджет. Уровни не выравнивались, превосходство детекторов не устанавливалось. Эти числа не являются оценками ложных заявок на промышленных данных.",
    ]
    assert all(summary["verdicts"][d + "_confirm"]["primary"] == "pass" for d in NAMES)
    assert all(summary["verdicts"][m][c] == "fail" for m in METHODS for c in ("step25", "ramp"))
    return "\n".join(text) + "\n"


def main():
    summary = summarize()
    REPORT.mkdir(exist_ok=True)
    table = io.StringIO()
    writer = csv.DictWriter(
        table, fieldnames=list(dict.fromkeys(k for row in summary["rows"] for k in row)), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(summary["rows"])
    for name, body in {
        "metrics.csv": table.getvalue(),
        "summary.json": json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        "REPORT.md": report(summary),
    }.items():
        path = REPORT / name
        if path.exists() and path.read_bytes() != body.encode():
            raise ValueError(f"{name} changed")
        if not path.exists():
            path.write_bytes(body.encode())
    print(json.dumps(summary["verdicts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
