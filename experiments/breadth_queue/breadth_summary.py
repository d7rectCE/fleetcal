"""Summarise only a complete immutable broad queue; no automatic winner claims."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import breadth_engine as engine


def wilson(count, n):
    z = 1.959963984540054
    rate = count / n
    center = (rate + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, center - half), min(1.0, center + half)


def main():
    from run_queue import manifest, result_path, valid_result

    pinned = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest() == pinned
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    for task in pinned["tasks"]:
        valid_result(result_path(task), task, digest)
    for group, folder in engine.FOLDERS.items():
        tasks = [t for t in pinned["tasks"] if t["group"] == group and t["cfg"]["stage"] != "train"]
        rows = []
        for base in dict.fromkeys(t["cfg"]["base"] for t in tasks):
            scenes = dict.fromkeys(t["cfg"]["scene"] for t in tasks if t["cfg"]["base"] == base)
            for scene in scenes:
                selected = [t for t in tasks if t["cfg"]["base"] == base and t["cfg"]["scene"] == scene]
                cfg = selected[0]["cfg"]
                parts, truths, taus, cohorts = [], [], [], []
                for task in selected:
                    with np.load(result_path(task), allow_pickle=False) as data:
                        parts.append(data["hits"])
                        truths.append(data["changed"])
                        taus.append(data["tau"])
                        cohorts.extend([task["cfg"]["cohort"]] * task["reps"])
                times = np.concatenate(parts)
                truth = np.concatenate(truths)
                tau = np.concatenate(taus)
                cohorts = np.array(cohorts)
                for cohort in ("all", 0, 1):
                    subset = np.ones(len(times), bool) if cohort == "all" else cohorts == cohort
                    tt, changed, onset = times[subset], truth[subset], tau[subset]
                    n = len(tt)
                    for a, variant in enumerate(engine.variants(cfg)):
                        for d, name in enumerate(engine.NAMES):
                            for qi, q in enumerate(engine.levels(cfg)):
                                hit_times = tt[:, a, :, d, qi]
                                alarm = hit_times < engine.H
                                v = (alarm & ~changed).sum(axis=1)
                                detected = alarm & changed & (hit_times >= onset[:, None])
                                premature = alarm & changed & (hit_times < onset[:, None])
                                alarms_any = alarm.any(axis=1)
                                lo, hi = wilson(int(alarms_any.sum()), n)
                                se = v.std(ddof=1) / np.sqrt(n)
                                denominator = changed.sum(axis=1)
                                power = (
                                    (detected.sum(axis=1) / np.maximum(denominator, 1)).mean() if changed.any() else ""
                                )
                                delay = (hit_times - onset[:, None])[detected]
                                rows.append(
                                    {
                                        "base": base,
                                        "scene": scene,
                                        "cohort": cohort,
                                        "configuration": engine.canonical(
                                            {key: value for key, value in cfg.items() if key != "cohort"}
                                        ),
                                        "variant": variant,
                                        "detector": name,
                                        "periods": n,
                                        "k": cfg["k"],
                                        "q": q,
                                        "nominal_fleet_budget": q * cfg["k"],
                                        "mean_V": float(v.mean()),
                                        "EV_se": float(se),
                                        "EV_normal_low": max(0.0, float(v.mean() - 1.96 * se)),
                                        "EV_normal_high": float(v.mean() + 1.96 * se),
                                        "any_alarm_rate": float(alarms_any.mean()),
                                        "any_ci_low": lo,
                                        "any_ci_high": hi,
                                        "found_fraction": power,
                                        "premature_count": int(premature.sum()),
                                        "detected_count": int(detected.sum()),
                                        "conditional_delay_median": float(np.median(delay)) if len(delay) else "",
                                    }
                                )
        out = engine.ROOT / "experiments" / folder / "report"
        out.mkdir(exist_ok=True)
        with (out / "metrics.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        lines = [
            f"# {group}: broad screening (complete numerical summary)",
            "",
            "Exploratory. No acceptance of q=0.0005, no universal guarantees, no automatic ranking.",
            "Evaluation seed cohorts are independent conditional on a SHARED threshold trained on pooled training cohorts; they are not independent replications of the entire calibration.",
            "I/J/K use independent known-DGP threshold training and validation, not a deployable reference-only calibrator.",
            "L is reference-only fitted calibration. Its unequal actual levels preclude unqualified power comparisons.",
            "Intervals are pointwise, not corrected across this search. Fleet EV intervals are normal approximations over independent parks; zero events do NOT certify zero risk.",
            "Wilson intervals refer to any-alarm probability. For K=1 nulls it equals per-period false alarm probability; for parks it is NOT E[V].",
            "Power excludes alarms before change; conditional delay is reported alongside detection count/fraction. First alarm ends monitoring.",
            "Panel truth denotes absolute loss deterioration; median/PCA may suppress common deterioration and alter the target.",
            "The two seed cohorts and pooled results are retained in metrics.csv. No decision on superiority until independent attained-level review.",
            "",
            "| base | scene | variant | detector | q | E[V] | any alarm | found | delay |",
            "|---|---|---|---|---:|---:|---:|---:|---:|",
        ]
        for row in rows:
            if row["cohort"] == "all":
                lines.append(
                    f"| {row['base']} | {row['scene']} | {row['variant']} | {row['detector']} | {row['q']:.6g} | {row['mean_V']:.5g} | {row['any_alarm_rate']:.5g} | {row['found_fraction']} | {row['conditional_delay_median']} |"
                )
        (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
