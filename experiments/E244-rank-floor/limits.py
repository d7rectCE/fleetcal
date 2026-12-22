"""E244: only the frozen E243 data, one window per branch, no score selection for deployment."""

import gzip
import json
from datetime import datetime, timedelta
from decimal import ROUND_CEILING, Context, Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import islice

from rank_floor import check, corrected, counts, describe, fourth, maximum_k, minima, reference, support

MANIFEST = "11baf0273195e1587b5dea3ae2aad763961f8d584a06db2c0756c6ffde9e4d70"
EPISODES = "78f2965fbbe34fb271a2251b30ad5a4ab2ae1444dcac1fd52b0b0380fd765e81"
PROTOCOL = "32dad13b046eef8b1f950e181d757f0b923c1eca506f864d0e807c82010aa33d"
DATES = ("2022-08-29", "2022-12-25", "2023-08-28", "2023-12-25", "2024-08-26", "2024-12-25", "2025-08-25", "2025-12-25")
ARMS = ("current", "switched")
FAMILIES = ("atom", "convex", "up", "E243")
LEVEL = F(1, 2000)
T, H, C = 336, 720, 145
D = T - C + 1
END = H + T


def digest(blob):
    return sha256(blob).hexdigest()


def inputs(root):
    pins = {}

    def pin(name, expected):
        file = root / name
        raw = file.read_bytes()
        check(digest(raw) == expected, f"changed E243 artifact {name}")
        pins[file.relative_to(root.parents[1]).as_posix()] = expected
        return raw

    m = json.loads(pin("results/manifest.json", MANIFEST))
    expected = m["outputs_relative_to_experiment"]
    check(expected["results/protocol.md"] == PROTOCOL and expected["results/episodes.json"] == EPISODES, "E243 pins")
    for name in ("results/clock.jsonl.gz", "results/protocol.md", "report/summary.json"):
        pin(name, expected[name])
    episodes = json.loads(pin("results/episodes.json", EPISODES))
    check(tuple(e["calendar"]["day"] for e in episodes) == DATES, "fixed dates")
    for day in DATES:
        for arm in ARMS:
            name = f"results/{day}-{arm}.jsonl.gz"
            pin(name, expected[name])
    return pins, episodes


def windows(root, episodes):
    # Read only positions 0..1055 in each prefix. Skip the remaining lines
    # without parsing any post-deadline bits, forecasts or outcomes.
    with gzip.open(root / "results/clock.jsonl.gz", "rb") as stream:
        for e in episodes:
            c = e["calendar"]
            check(c["prefix"] >= END and c["through_T"] == T and c["available"], "T unavailable")
            rows = list(map(json.loads, islice(stream, END)))
            check(len(rows) == END and rows[864]["start"] == c["anchor"], "split alignment")
            start = datetime.fromisoformat(c["grid_start"])
            ready = None
            for i, row in enumerate(rows):
                stamp = start + timedelta(minutes=30 * i)
                check((row["day"], row["i"], datetime.fromisoformat(row["start"])) == (c["day"], i, stamp), "clock gap")
                published = datetime.fromisoformat(row["published"])
                check(published >= stamp + timedelta(minutes=30), "early observation")
                ready = published if ready is None else max(published, ready)
                check(ready == datetime.fromisoformat(row["ready"]), "publication prefix")
            check(rows[-1]["ready"] == c["available_T"], "T time")
            bits = {name: tuple(r[name] for r in rows) for name in ARMS}
            check(bits["current"][:864] == bits["switched"][:864], "different earlier bits")
            yield e, rows, bits
            for _ in range(c["prefix"] - END):
                check(next(stream, None) is not None, "truncated clock")
        check(next(stream, None) is None, "trailing clock records")


def ratio(value):
    top, bottom = f"{Decimal(value.numerator):f}", f"{Decimal(value.denominator):f}"
    return {
        "num": top,
        "den": bottom,
        "sha256": digest(f"{top}/{bottom}".encode("ascii")),
        "upper": str(Context(prec=12, rounding=ROUND_CEILING).divide(Decimal(top), Decimal(bottom))),
    }


def bound(numerator, size):
    raw = F(numerator, size)
    adjusted = corrected(raw)
    check(0 < raw <= adjusted <= 1, "G ordering")
    out = {"L": str(numerator)}
    for name, x in (("raw", raw), ("G", adjusted)):
        cap = maximum_k(x)
        check((x <= LEVEL) == (cap >= 100), "inclusive budget")
        out[name] = {**ratio(x), "at_100": x <= LEVEL, "K_max": cap}
    return out


def baseline(root, episode, arm, rows, word, weights, size, o):
    """The original test and its gate are recomputed without using any floor."""
    day = episode["calendar"]["day"]
    from_file = episode["arms"][arm]
    expected = from_file["at_T"]
    top, ties = reference(weights, o, word[-1], D)
    check(
        (size, top, ties) == tuple(int(expected[k]) for k in ("rank_size", "rank_upper", "tied")),
        "E243 M, rank or ties",
    )
    result = bound(top, size)
    for k, target in (("raw", "raw_p_fixed"), ("G", "p_fixed")):
        check(all(result[k][f] == expected[target][f] for f in ("sha256", "upper")), "E243 rank or G")
    check(expected["errors"] == sum(word[864:]) and expected["target"] == rows[-1]["start"], "window or errors")
    flags = {name: [] for name in ("cusum", "zmax", "ph", "ddm", "adwin")}
    with gzip.open(root / f"results/{day}-{arm}.jsonl.gz", "rb") as journal:
        for t in range(1, T + 1):
            event = json.loads(next(journal))
            check(
                (event["tick"], event["fact_id"], event["error"]) == (t, rows[H + t - 1]["start"], word[H + t - 1]),
                "journal key",
            )
            check(not event["alert"] and not event["duplicate"] and not event["assume_bound"], "not shadow replay")
            if t < T:
                check(not event["would_alert"] and event["p_fixed"] is None, "early issue")
            if t >= C:
                for k in event["flags"]:
                    flags[k].append(t)
    check(flags == expected["window_flags"], "actual OR flags")
    gate = any(flags.values())
    original = gate and result["G"]["at_100"]
    check(
        gate == expected["gate"] == event["eligible"] and original == expected["would_alert"] == event["would_alert"],
        "E243 decision",
    )
    check(event["p_fixed"] == result["G"]["upper"] and event["raw_p_fixed"] == result["raw"]["upper"], "dump rank")
    return result, {
        "ties": str(ties),
        "gate": gate,
        "flag_counts": {k: len(v) for k, v in flags.items()},
        "would_alert": original,
        "errors": expected["errors"],
    }


def measure(root, episode, arm, rows, word):
    table, o = describe(word, D)
    weights, size = support(word[0], word[-1], table, D)
    original, source = baseline(root, episode, arm, rows, word, weights, size, o)
    lower, witness = minima(weights, o, D)
    check(lower["up"] <= int(original["L"]), "E243 not included in up family")
    bounds = {name: bound(v, size) for name, v in lower.items()}
    bounds["E243"] = original
    table_hash = sha256()
    for x, w in sorted(weights.items()):
        table_hash.update(f"{x.r},{x.z},{x.b},{w}\n".encode("ascii"))
    for law in ("raw", "G"):
        caps = [bounds[k][law]["K_max"] for k in FAMILIES]
        check(caps == sorted(caps, reverse=True), "ceiling order")
    return {
        "bits_sha256": digest(bytes(word)),
        "first": word[0],
        "last": word[-1],
        "total": table,
        "suffix": counts(word[-193:]),
        "observed_r_z_b": list(o),
        "M": str(size),
        "points": len(weights),
        "weighted_support_sha256": table_hash.hexdigest(),
        "mass_by_b": [str(sum(w for x, w in weights.items() if x.b == b)) for b in (0, 1)],
        "source": source,
        "bounds": bounds,
        "witness_only": witness,
    }


def aggregate(pairs, arm):
    result = {}
    for family in FAMILIES:
        branches = [p[arm]["bounds"][family] for p in pairs if p["growth"]]
        result[family] = {}
        for law in ("raw", "G"):
            limits = [b[law]["K_max"] for b in branches]
            k_max = fourth(limits)
            u = sum(b[law]["at_100"] for b in branches)
            check((u < 4) == (k_max < 100), "fourth largest vs U")
            result[family][law] = {
                "U": u,
                "K_upper": k_max,
                "excluded_at_100": u < 4,
                "all_8_at_100": sum(p[arm]["bounds"][family][law]["at_100"] for p in pairs),
            }
    return result


def calculate(root, stop):
    pins, episodes = inputs(root)
    pairs = []
    for e, rows, bits in windows(root, episodes):
        stop()
        day = e["calendar"]["day"]
        pair = {"day": day, "available_at_T": rows[-1]["ready"]}
        for arm in ARMS:
            stop()
            pair[arm] = measure(root, e, arm, rows, bits[arm])
        current, switched = [pair[a]["source"] for a in ARMS]
        pair["growth"] = switched["errors"] > current["errors"]
        pair["E243_success"] = pair["growth"] and switched["would_alert"] and not current["would_alert"]
        check(pair["growth"] == e["growth"] and pair["E243_success"] == e["success"], "E243 paired outcome")
        pairs.append(pair)
        print(day, "points", *(pair[a]["points"] for a in ARMS), flush=True)
    old = json.loads((root / "report/summary.json").read_bytes())
    summary = {
        "days": len(pairs),
        "growth": sum(p["growth"] for p in pairs),
        "E243_success": sum(p["E243_success"] for p in pairs),
        "gate_counts": {a: sum(p[a]["source"]["gate"] for p in pairs) for a in ARMS},
        "quota": "1/2000",
        "target": 4,
        "fleet": 100,
        "alpha": "1/20",
        "m": 1055,
        "h": "1/500",
        **{a: aggregate(pairs, a) for a in ARMS},
    }
    check(
        summary["days"] == old["available"] == 8
        and summary["growth"] == old["growth"]
        and summary["E243_success"] == old["success"],
        "archived baseline",
    )
    for a in ARMS:
        check(summary["gate_counts"][a] == old["arms"][a]["gate"], "gate totals")
    return (
        {
            "format": "The original shared denominator M and each inclusive numerator L are decimal integers. Raw and G store reduced num/den, SHA-256 of ASCII num/den and upper display values. Support hash uses sorted r,z,b,w CSV rows ending in LF. Counts in 00,01,10,11 order. Witnesses certify separate minima only, never p-values for a decision.",
            "inputs": {"first_index": 0, "last_index": 1055, "first_suffix_edge": [863, 864], "d": 192, "T": 336},
            "pairs": pairs,
        },
        summary,
        render(summary, pairs),
        pins,
    )


def render(s, pairs):
    names = {"atom": "Любые функции таблиц", "convex": "Выпуклые баллы", "up": "Рост обеих строк", "E243": "Баллы E243"}
    out = [
        "# E244. Предел планового ранга на восьми парах",
        "",
        (
            f"В {s['growth']}/8 парах стало больше промахов. Исходный план дал {s['E243_success']}/8 при цели 4/8. "
            "Для верхней границы сохранён строгий рост, сняты требования флага и отсутствия заявки на текущей версии."
        ),
        "",
        "| Семья | U без G | Верх K без G | U с G | Верх K с G | Вывод с G при K=100 |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for key in FAMILIES:
        raw, adj = (s["switched"][key][j] for j in ("raw", "G"))
        verdict = "4/8 исключены" if adj["excluded_at_100"] else "вопрос открыт"
        out.append(f"| {names[key]} | {raw['U']} | {raw['K_upper']} | {adj['U']} | {adj['K_upper']} | {verdict} |")
    out.extend(
        [
            "",
            (
                "U ограничивает число новых успехов сверху при квоте 1/2000. Верх K — четвёртая по убыванию целая вместимость среди пар с ростом. При равенстве квоте пересечение включено. "
                "Если верх K равен нулю, цель исключена даже для одного адреса при общем бюджете 0,05."
            ),
            "",
            "## Переключённая ветвь",
            "",
            (
                "Числа ниже — исправленные G доли при полном знаменателе M, округлены вверх. В столбце промахов сначала указана текущая версия. "
                "В обеих ветвях известны дата перехода и единственное решение после 192 переходов со смены."
            ),
            "",
            "| Дата | Промахи | Атом | Выпуклые | Рост строк | E243 |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    ctx = Context(prec=5, rounding=ROUND_CEILING)
    for p in pairs:
        fractions = [str(ctx.create_decimal(p["switched"]["bounds"][name]["G"]["upper"])) for name in FAMILIES]
        out.append(
            f"| {p['day']} | {p['current']['source']['errors']} / {p['switched']['source']['errors']} | {' | '.join(fractions)} |"
        )
    out.extend(
        [
            "",
            "## Ограничения",
            "",
            "Каждый минимум достигается отдельно для своего слова и не является калиброванным p. В классе из 0010 и 0100 при d=1 каждое слово имеет минимум 1/2 во всех трёх семействах. Вероятность пересечь 1/2 по такому минимуму равна 1.",
            "",
            (
                f"Сверены 16 исходных рангов, связок и решений. Флаги к сроку были на {s['gate_counts']['current']}/8 текущих и {s['gate_counts']['switched']}/8 переключённых ветвей. "
                "Счёт текущих ветвей дан отдельно в JSON и не вычитается из U. Возможность пересечения по отдельности не устанавливает достижимость четырёх успехов одним правилом."
            ),
            "",
            (
                "Границы относятся к включительным детерминированным условным рангам по двум таблицам при одном заданном разрезе. Выпуклая семья включает GLR при тех же условиях. "
                "Порядок битов внутри частей, другой разрез, рандомизация и иная калибровка выходят за эту постановку. Уровень E[V] и мощность по этим путям не оценивались."
            ),
            "",
            "[Сводка](summary.json) · [Массы и свидетельства](../results/masses.json) · [Протокол](../results/protocol.md) · [Хеши](../results/manifest.json)",
            "",
            "Contains BMRS data © Elexon Limited copyright and database right 2026. Переключение смоделировано. Время доставки оператору неизвестно. [Преобразования и условия](../../E240-elexon-schedule/README.md).",
            "",
        ]
    )
    return "\n".join(out)
