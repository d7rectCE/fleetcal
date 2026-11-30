"""Apply the frozen screening rule and size independent confirmation runs."""

import argparse
import json
import math
from pathlib import Path

import pandas as pd
from scipy.stats import binom

ROOT = Path(__file__).resolve().parent
TYPICAL = ("kel_garch", "pen_garch")
LEVEL_ORDER = (0.005, 0.01, 0.025)
PLANNING_RATIO = 0.65
CELL_POWER = 0.90
FAMILY_TAIL = 0.05 / (2 * len(TYPICAL))


def screen(metrics):
    metrics = metrics.loc[metrics["case"].isin(TYPICAL)]
    identity = ["case", "calibration", "detector", "q", "margin"]
    null = metrics.loc[metrics["alternative"] == "null"]
    power = metrics.loc[metrics["alternative"] == "scale_1.5"]
    paired = null.merge(power, on=identity, suffixes=("_null", "_power"), validate="one_to_one")
    if set(paired["case"]) != set(TYPICAL):
        raise RuntimeError("Both typical scenarios are required for selection")
    paired["relative_null"] = paired["fraction_null"] / paired["q"]
    ranking = (
        paired.groupby(identity[1:])
        .agg(
            cases=("case", "nunique"),
            worst_relative_null=("relative_null", "max"),
            worst_power=("fraction_power", "min"),
            time_per_repeat=("seconds_mean_null", "mean"),
        )
        .reset_index()
    )
    ranking["eligible"] = (
        (ranking["cases"] == len(TYPICAL)) & (ranking["worst_relative_null"] <= 0.8) & (ranking["worst_power"] >= 0.5)
    )
    for q in LEVEL_ORDER:
        finalists = ranking.loc[ranking["eligible"] & ranking["q"].eq(q)]
        if len(finalists):
            cutoff = finalists["worst_power"].max() - 0.05
            best = finalists.loc[finalists["worst_power"].ge(cutoff)].sort_values(
                ["time_per_repeat", "worst_power", "calibration", "detector", "margin"],
                ascending=[True, False, True, True, True],
            )
            return best.iloc[0], ranking
    return None, ranking


def plan_size(q):
    step = max(100, math.ceil(1 / q / 100) * 100)
    n = 2 * math.ceil(20 / q / 2)
    while True:
        largest = int(binom.ppf(FAMILY_TAIL, n, q))
        if binom.cdf(largest, n, q) > FAMILY_TAIL:
            largest -= 1
        power = float(binom.cdf(largest, n, PLANNING_RATIO * q))
        if power >= CELL_POWER:
            return n, largest, power
        n += 2 * math.ceil(step / 2)


def write_design(base, selected, q, label, seed, out):
    n, largest, demonstration_power = plan_size(q)
    arm = next(a for a in base["calibrators"] if a["name"] == selected["calibration"])
    arm = {**arm, "margins": [int(selected["margin"])]}
    design = {
        "h": base["h"],
        "b": base["b"],
        "seeds": [seed, seed + 1],
        "null_repeats": n,
        "power_repeats": 1000,
        "batch_size": 32,
        "tail_probability": FAMILY_TAIL,
        "levels": [q],
        "calibrators": [arm],
        "scenarios": [s for s in base["scenarios"] if s["name"] in TYPICAL],
        "alternatives": base["alternatives"],
        "primary_detector": selected["detector"],
        "planning": {
            "ratio_of_true_to_nominal": PLANNING_RATIO,
            "per_cell_pass_probability": demonstration_power,
            "max_null_events": largest,
            "minimum_detection": 0.50,
        },
    }
    proposed = out / f"confirm-{label}.json"
    with proposed.open("x", encoding="utf-8") as stream:
        json.dump(design, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(f"Proposal {label}: q={q}, R={n}, accept level with at most {largest} alarms")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=Path, default=ROOT / "results" / "design-development" / "metrics.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "confirmation-proposals")
    args = parser.parse_args()
    chosen, table = screen(pd.read_csv(args.metrics, keep_default_na=False, na_values=[""]))
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / "screening.csv", index=False)
    if chosen is None:
        print("No candidate passes the screening rule at the three practical levels.")
        return
    print(chosen.to_string())
    base = json.loads((ROOT / "design-development.json").read_text(encoding="utf-8"))
    write_design(base, chosen, float(chosen["q"]), "working", 202611211101, args.out)
    write_design(base, chosen, 0.0005, "rare", 202611211201, args.out)


if __name__ == "__main__":
    main()
