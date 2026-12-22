"""Консольная проверка E225–226, без сети. --events SOURCE выводит JSONL."""

import argparse
import hashlib
import json
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
PARENT = CODE / "experiments/E224-refresh/results"
LOCAL = CODE / "experiments/E225-local/results"
OUT = CODE / "experiments/E226-innovations/results"
KEYS = ("tcpd", "has", "has_public", "pronto", "damadics", "wells", "wells_extra", "insects")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, field):
    d = json.loads(path.read_bytes())
    for item, digest in d[field].items():
        if sha(CODE / item) != digest:
            raise ValueError(f"{item} changed")
    return d


def archives(key):
    old = read(LOCAL / (key + ".json"), "inputs")
    new = read(OUT / (key + ".json"), "inputs")
    if old["family"] != key or new["family"] != key:
        raise ValueError("unexpected archive")
    if [r["name"] for r in old["streams"]] != [r["name"] for r in new["streams"]]:
        raise ValueError("changed population")
    return old, new


def simulation():
    before = read(LOCAL / "nulls/summary.json", "sources")
    after = read(OUT / "simulation/summary.json", "sources")
    for r in before["cells"]:
        if sha(LOCAL / "nulls" / r["output_file"]) != r["output_sha256"]:
            raise ValueError("changed E225 null counts")
    artefacts = [r["counts"] for r in after["nulls"]]
    artefacts += [d["release_times"] for r in after["power"] for d in r["policies"].values()]
    for a in artefacts:
        if sha(OUT / "simulation" / a["file"]) != a["sha256"]:
            raise ValueError("changed E226 raw output")
    return before, after


def diagnostics(rows, mode):
    no_grid = early = test_before = on_loss = matched_loss = 0
    for row in rows:
        scheduled = range(32, row["horizon"] + 1, 4)
        origin, block = row["first_block_end"], row["block"]
        decisions = {e["index"]: e for e in row[mode]["events"] if e["alert"]}
        losses = {
            t
            for t, e in decisions.items()
            if e["channel"] < len(row["columns"]) and row["columns"][e["channel"]] == "fixed_half_brier"
        }
        on_loss += len(losses)
        for w in row[mode]["windows"]:
            a, b = w["index"], w["end_exclusive"]
            no_grid += not any(a <= origin + (t - 1) * block < b for t in scheduled)
            if w["hits"]:
                ev = decisions[a + w["delay"]]
                early += ev["split_index"] < a
                test_before += origin + (ev["end"] - 1) * block < a
                matched_loss += ev["index"] in losses
    return {
        "no_scheduled_endpoint_even_before_missingness": no_grid,
        "matched_with_split_before_marker": early,
        "matched_with_test_before_marker": test_before,
        "fixed_loss_as_winning_channel": {"releases": on_loss, "hits": matched_loss},
    }


def build():
    parent = json.loads((PARENT / "summary.json").read_bytes())
    before, after = simulation()
    result = {
        "research_only": True,
        "field_false_count_known": False,
        "field_ready": False,
        "interpretation": "E225 and E226 use the same previously examined sources, different statistics. No fresh holdout. Only the E226 primary is tested on all four formal nulls. A label match uses time of release, not estimated split. An unmatched alert is not necessarily false. No data-based adjustment of thresholds or preferred rule by source.",
        "target": "At least five marks, match >=50% of marks and >=50% of releases, beat mean cyclic overlap. Screen each source separately. Nominal E[V]<=.05 per predeclared fleet plan under the corresponding local assumptions. No comparison at equal actual levels.",
        "schedule": "Adjacent completed post-warmup windows using block medians. Time runs through missing measurements. The shortest width of 16 puts the split at least 15 ticks before release. PH24 can use a test up to 24 ticks old. Column indices start at zero. Movement adds ranges after the original channels.",
        "sources": {},
        "e225_nulls": before,
        "e226_simulation": after,
    }
    for key in KEYS:
        old, new = archives(key)
        info = parent["sources"][key]
        item = {
            "name": info["name"],
            "source": info["source"],
            "annotations": info["annotations"],
            "slots": new["slots"],
            "missing": new["missing"],
            "e224": info["stats"]["standalone"],
            "e225": old["stats"],
            "e226": new["stats"],
            "e225_diagnostics": diagnostics(old["streams"], "joint"),
            "e226_diagnostics": diagnostics(new["streams"], "robust"),
            "e226_sha256": sha(OUT / (key + ".json")),
        }
        if key == "wells_extra":
            item["e226_no_timestamp_overlap"] = new["no_timestamp_overlap"]
        result["sources"][key] = item
    return result


def events(key, mode):
    _, d = archives(key)
    if mode not in d["stats"]:
        raise ValueError("No within-block range for single-sample blocks")
    for r in d["streams"]:
        for ev in r[mode]["events"]:
            j = ev["channel"]
            fields = r["columns"]
            yield {
                "source": key,
                "address": r["name"],
                "policy": mode,
                "column": None if j is None else fields[j % len(fields)],
                "within_block_range": j is not None and j >= len(fields),
                **ev,
            }


def table(result):
    print("Срез            Меток   E224      E225      E226      Сдвиг  Внутри   PH+24    +Размах")
    print("                       Попадания/заявки по времени выпуска")

    def pair(d):
        return f"{d['hits']}/{d['releases']}"

    for item in result["sources"].values():
        old, data = item["e225"]["joint"], item["e226"]
        row = data["robust"]
        extra = pair(data["movement_robust"]) if "movement_robust" in data else "—"
        print(
            f"{item['name']:<15}{row['marks']:>5} {pair(item['e224']):>9} {pair(old):>9} {pair(row):>9} "
            f"{row['rotation_hits']:>7.2f} {row['split_inside']:>6} {pair(data['PH24']):>8} {extra:>10}"
        )
    print("Сдвиг — среднее число попаданий при круговом сдвиге заявок.")
    print("Внутри — попадания E226 с оценкой границы в размеченном окне.")
    print("PH+24 и +Размах — отдельные проверки. Полевой уровень ошибок неизвестен.")
    print("В четырёх записях 3W 4–6 есть 11 963 общих наблюдения с 3W 1–3. Срез без них есть в JSON.")
    sim = result["e226_simulation"]
    print("\nМодельные нули E226, 100 адресов × 720 тактов. Два запуска по 40 000 путей.")
    for name in dict.fromkeys(r["scenario"] for r in sim["nulls"]):
        rows = [r for r in sim["nulls"] if r["scenario"] == name]
        bound = max(r["fleet_expected_releases_bounds"]["conditional_restart_upper"] for r in rows)
        print(f"{name:<20} заявок {sum(r['releases'] for r in rows):>4}   верхняя граница E[V] ≈ {bound:.6f}")
    print("\nОба перехода за 192 такта каждый, по 2 000 путей на запуск E226")
    for name in dict.fromkeys(r["scenario"] for r in sim["power"]):
        hits = [r["policies"]["e226"]["timely_pairs"] for r in sim["power"] if r["scenario"] == name]
        print(f"{name:<20} {hits[0]:>4}/2000   {hits[1]:>4}/2000")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    kind = parser.add_mutually_exclusive_group()
    kind.add_argument("--json", action="store_true")
    kind.add_argument("--save", action="store_true")
    kind.add_argument("--verify", action="store_true")
    kind.add_argument("--events", choices=KEYS)
    parser.add_argument("--mode", choices=("robust", "PH24", "movement_robust", "movement_PH24"))
    args = parser.parse_args()
    if args.mode and not args.events:
        parser.error("--mode requires --events")
    if args.events:
        for record in events(args.events, args.mode or "robust"):
            print(json.dumps(record, ensure_ascii=False, allow_nan=False))
        return
    result = build()
    if not (args.json or args.save or args.verify):
        table(result)
        return
    text = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    if args.json:
        print(text)
        return
    path = OUT / "summary.json"
    payload = (text + "\n").encode()
    if args.verify or path.exists():
        if path.read_bytes() != payload:
            raise ValueError("changed summary")
    else:
        with path.open("xb") as f:
            f.write(payload)
    print(json.dumps({"verified": args.verify, "sha256": sha(path)}))


if __name__ == "__main__":
    main()
