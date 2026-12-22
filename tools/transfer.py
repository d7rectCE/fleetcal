"""Print E223 and E224 from local checksummed artifacts, without downloading anything.

From code: python -X utf8 tools/transfer.py [--json | --flags SOURCE]
The --flags output is JSONL from the PH+24 arm, including non-releases.
"""

import argparse
import hashlib
import json
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
OUT = CODE / "experiments/E224-refresh/results"
SOURCES = {
    "tcpd": (
        "TCPD",
        "https://arxiv.org/abs/2003.06222",
        "Consensus of at least three human reviewers, five forward samples.",
    ),
    "has": (
        "HAS private",
        "https://ecml-aaltd.github.io/aaltd2023/papers/has_challenge_ecml.pdf",
        "Activity transitions, 5 s. Related recordings can occur in both splits.",
    ),
    "pronto": (
        "PRONTO",
        "https://doi.org/10.5281/zenodo.1341583",
        "Logged rig interventions and returns. First two minutes after the reported minute.",
    ),
    "damadics": (
        "DAMADICS",
        "https://iair.mchtr.pw.edu.pl/Damadics",
        "Factory actuator tests, 10 min at most, clipped at event end.",
    ),
    "wells": (
        "3W 1-3",
        "https://doi.org/10.1038/s41597-026-07225-z",
        "Expert class changes on real well data, 10 min.",
    ),
    "insects": (
        "INSECTS",
        "https://arxiv.org/pdf/2005.00113",
        "Table 2 temperature regimes, 1000 examples. Observed data arranged by the authors. Includes an incremental stream with no point markers.",
    ),
    "has_public": (
        "HAS public",
        "https://ecml-aaltd.github.io/aaltd2023/papers/has_challenge_ecml.pdf",
        "Previously unused HAS split. Same source, 5 s.",
    ),
    "wells_extra": (
        "3W 4-6",
        "https://github.com/petrobras/3W/releases/tag/v.1.70.0",
        "28 additional files, 30 address slots, 10 min. Four files share 11963 observations with 3W 1-3. One new transition is inside the overlap, with no simultaneous label in 1-3.",
    ),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(key):
    path = OUT / f"{key}.json"
    document = json.loads(path.read_bytes())
    original = CODE / "experiments/E223-transfer/results" / f"{key.split('_')[0]}.json"
    first = json.loads(original.read_bytes())
    for name, value in {**document["input_hashes"], **first["sources"]}.items():
        if digest(CODE / name) != value:
            raise ValueError(f"{name} changed, reproduce before interpreting")
    if document["source"] != key:
        raise ValueError("unexpected source")
    return document, first, digest(path)


def selected(stats):
    return {
        name: {
            k: s[k]
            for k in (
                "streams",
                "marks",
                "hits",
                "flags",
                "releases",
                "unmatched",
                "rotation_hits",
                "blocked_at_mark",
                "no_opportunity",
                "screen_pass",
                "median_hit_lag_samples",
                "by_kind",
            )
        }
        for name, s in stats.items()
    }


def build():
    out = {
        "status": "research",
        "error_rate_on_real_data_known": False,
        "field_ready": False,
        "scope": "Nominal alpha=0.05 per fixed source and policy. Labels represent external events, not tests of the statistical null. Missing matches do not establish false alarms.",
        "acceptance": "At least five marks, match >=50% of marks and >=50% of releases, exceed mean hit count under all circular shifts. One release per forward window. No pipeline selection across sources.",
        "arms": {
            "original_standalone": "frozen predictor",
            "standalone": "shadow promoted after alert, no budget reset",
            "original_PH24": "frozen, flags +24",
            "PH24": "promotion, flags +24",
        },
        "sources": {},
    }
    for key, (title, url, meaning) in SOURCES.items():
        doc, earlier, sha = read(key)
        entry = {
            "name": title,
            "source": url,
            "annotations": meaning,
            "slots": doc["address_budget_count"],
            "missing_slots": doc["missing_slots"],
            "artifact_sha256": sha,
            "stats": selected(doc["stats"]),
        }
        if key == "wells_extra":
            entry["excluding_all_overlapping_files"] = selected(doc["no_timestamp_overlap"])
        if key == "insects":
            baseline = {r["name"]: r for r in earlier["streams"]}
            entry["classification"] = {}
            for row in doc["streams"]:
                name = row["name"]
                old = baseline[name]
                new = row["standalone"]
                entry["classification"][name] = {
                    "score_count": row["scored"],
                    "initial_half_brier": old["mean_losses"][0],
                    "promotion_half_brier": new["mean_losses"][0],
                    "adaptive_half_brier": new["mean_losses"][1],
                    "releases": new["releases"],
                    "delays": [w["delay"] for w in new["windows"]],
                }
        out["sources"][key] = entry
    return out


def flags(key, original):
    doc, earlier, _ = read(key)
    if original and doc["previously_evaluated"]:
        rows = earlier["streams"]
        mode = "PH24"
    else:
        rows = doc["streams"]
        mode = "original_PH24" if original else "PH24"
    for row in rows:
        for event in row[mode]["events"]:
            if event["flags"] or event["alert"]:
                yield {"source": key, "promote": not original, **event}


def table(result):
    print("Срез            Метки   Попадания     Заявки    Сдвиг    PH+24    Прошёл")
    print("                       до -> после  до -> после   после    после")
    for row in result["sources"].values():
        stats = row["stats"]
        a, b, ph = stats["original_standalone"], stats["standalone"], stats["PH24"]
        print(
            f"{row['name']:<15}{b['marks']:>5} {a['hits']:>4} -> {b['hits']:<4}{a['releases']:>4} -> {b['releases']:<4}{b['rotation_hits']:>7.2f}{ph['hits']:>8}      {'да' if b['screen_pass'] else 'нет'}"
        )
    print("После каждой заявки основную модель заменяет адаптивная. Бюджет сохраняется.")
    print("Сдвиг показывает среднее число совпадений при круговых сдвигах заявок.")
    print("PH+24 показывает попадания по флагам Page-Hinkley с ожиданием до 24 наблюдений.")
    print("3W 4-6 содержит 28 записей. У четырёх есть общие измерения с первым срезом.")
    print("Полевое число ложных тревог неизвестно.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--flags", choices=SOURCES)
    output.add_argument("--save", action="store_true")
    parser.add_argument("--original", action="store_true", help="with --flags use the frozen predictor")
    args = parser.parse_args()
    if args.original and not args.flags:
        parser.error("--original requires --flags")
    if args.flags:
        for item in flags(args.flags, args.original):
            print(json.dumps(item, allow_nan=False))
        return
    report = build()
    if args.json or args.save:
        raw = json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)
        if args.save:
            path = OUT / "summary.json"
            payload = (raw + "\n").encode()
            if path.exists():
                if path.read_bytes() != payload:
                    raise ValueError("saved summary changed")
            else:
                with path.open("xb") as f:
                    f.write(payload)
            print(json.dumps({"file": path.name, "sha256": digest(path)}))
        else:
            print(raw)
    else:
        table(report)


if __name__ == "__main__":
    main()
