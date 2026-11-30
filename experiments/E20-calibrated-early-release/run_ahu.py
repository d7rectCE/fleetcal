"""Test early release on three independently labelled AHU buildings."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from schedule import evaluate, paths

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E19-ahu-innovation"))
from replay import composition, transforms
from replay_weights import AHU, BANK_START, BUILDINGS, LATE, LEVELS, RANK_END, H, ahu, first_fault, weeks_interval


def score(frame, normal):
    signals, _, _ = transforms(frame, ahu.normalized_errors(frame, by_hour=True))
    for profile in ("uniform", "innovation"):
        for detector, raw in ahu.rtu.score_paths(signals[profile], H).items():
            if detector == "mean_1h":
                continue
            for i, channel in enumerate(ahu.CHANNELS):
                yield profile, detector, channel, raw[:, :, i]
            yield profile, detector, "group", composition(raw, normal[ahu.FIT_DAYS : BANK_START])


def run_unit(building, unit, frame, days):
    truth, onset = ahu.classification(frame)
    active = first_fault(frame, onset)[LATE:]
    normal = truth == "normal"
    start = perf_counter()
    scored = list(score(frame, normal))
    scoring = perf_counter() - start
    start = perf_counter()
    rows = []
    for profile, detector, channel, raw in scored:
        scales = raw[ahu.FIT_DAYS : BANK_START][normal[ahu.FIT_DAYS : BANK_START]]
        transformed, _ = paths(raw, scales, 5, 18, 0.75)
        for policy, sequence in transformed.items():
            bank = sequence[BANK_START:RANK_END][normal[BANK_START:RANK_END]]
            for q in LEVELS if channel != "group" else (0.05,):
                available, hour, cutoff, usable = evaluate(bank, sequence[LATE:], q)
                alarm = hour > 0
                event = truth[LATE:] == "onset"
                timely = alarm & event & active[np.arange(len(hour)), np.maximum(0, hour - 1)]
                delay = hour - onset[LATE:]
                rows.append(
                    pd.DataFrame(
                        {
                            "building": building,
                            "unit": unit,
                            "day": days[LATE:],
                            "test_day": np.arange(len(hour)),
                            "truth": truth[LATE:],
                            "onset": onset[LATE:],
                            "profile": profile,
                            "detector": detector,
                            "channel": channel,
                            "policy": policy,
                            "q": q,
                            "bank_slots": len(bank),
                            "bank_usable": usable,
                            "cutoff": cutoff,
                            "available": available,
                            "flag": alarm,
                            "hour": hour,
                            "timely": timely,
                            "early": alarm & event & (hour <= onset[LATE:]),
                            "delay": np.where(timely, delay, np.nan),
                            "penalized_delay": np.where(event, np.where(timely, delay, H - onset[LATE:]), np.nan),
                        }
                    )
                )
    return rows, scoring, perf_counter() - start


def summarize(data):
    keys = ["building", "profile", "detector", "channel", "q"]
    rows = []
    for key, group in data.groupby(keys):
        baseline = group[group.policy.eq("full")].set_index(["unit", "day"])
        columns = ["available", "flag", "timely", "delay", "penalized_delay"]
        for policy, branch in group.groupby("policy"):
            paired = branch.set_index(["unit", "day"]).merge(
                baseline[columns], left_index=True, right_index=True, validate="one_to_one", suffixes=("", "_full")
            )
            common = paired.available & paired.available_full
            normal = paired[paired.truth.eq("normal")]
            common_null = normal.loc[common.loc[normal.index]]
            faults = paired[paired.truth.eq("onset")]
            events = faults.loc[common.loc[faults.index]]
            retained = events[events.timely & events.timely_full]
            rows.append(
                {
                    **dict(zip(keys, key, strict=True)),
                    "policy": policy,
                    "normal_total": len(normal),
                    "normal_available": int(normal.available.sum()),
                    "full_available": int(normal.available_full.sum()),
                    "false": int(normal.flag.sum()),
                    "common_null": len(common_null),
                    "common_false": int(common_null.flag.sum()),
                    "common_false_full": int(common_null.flag_full.sum()),
                    "common_faults": len(events),
                    "common_hits": int(events.timely.sum()),
                    "common_hits_full": int(events.timely_full.sum()),
                    "retained": len(retained),
                    "first_faster": int(retained.delay.lt(retained.delay_full).sum()),
                    "median_paired_delay": (retained.delay - retained.delay_full).median(),
                    "mean_paired_penalty": (events.penalized_delay - events.penalized_delay_full).mean(),
                    "early": int(faults.early.sum()),
                    "weekly_intervals": json.dumps(weeks_interval(paired)),
                }
            )
    return pd.DataFrame(rows)


def fleet(data):
    local = data[data.q.eq(0.025) & data.truth.eq("normal") & data.channel.isin(ahu.CHANNELS)]
    keys = ["building", "profile", "detector", "policy"]
    combined = local.groupby([*keys, "unit", "day"], as_index=False).agg(
        both=("available", "all"), flags=("flag", "sum")
    )
    combined["joint_flags"] = combined["flags"].where(combined.both, 0)
    return combined.groupby(keys, as_index=False).agg(
        windows=("day", "size"),
        both=("both", "sum"),
        false=("flags", "sum"),
        false_both=("joint_flags", "sum"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    records = []
    read = scoring = release = 0.0
    for building in BUILDINGS[:1] if args.smoke else BUILDINGS:
        start = perf_counter()
        source, days, _ = ahu.load(AHU / "input" / f"{building}.csv", building)
        grid = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=23), freq="h")
        read += perf_counter() - start
        for i, (unit, data) in enumerate(source.groupby("unit"), start=1):
            frame = data.set_index("start").reindex(grid)
            rows, scores_seconds, release_seconds = run_unit(building, unit, frame, days)
            records.extend(rows)
            scoring += scores_seconds
            release += release_seconds
            if args.smoke and i == 3:
                break
    data = pd.concat(records, ignore_index=True)
    paired, budget = summarize(data), fleet(data)
    details = {"rows": len(data), "read_seconds": read, "scoring_seconds": scoring, "release_seconds": release}
    if not args.smoke:
        destination = ROOT / "results" / "ahu"
        destination.mkdir(parents=True, exist_ok=True)
        data.to_csv(destination / "decisions.csv.gz", index=False)
        paired.to_csv(destination / "paired.csv", index=False)
        budget.to_csv(destination / "fleet.csv", index=False)
        (destination / "runtime.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(details))


if __name__ == "__main__":
    main()
