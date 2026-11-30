"""Complete numerical summaries only; scientific conclusions require review."""

import csv
import hashlib
import json
from pathlib import Path

import engine
import numpy as np

HERE = Path(__file__).resolve().parent


def wilson(count, n):
    z = 1.959963984540054
    rate = count / n
    center = (rate + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, center - half), min(1, center + half)


def decisions(cfg, data):
    hits, loss = data["hits"], data["loss_before_alarm"]
    detectors = [engine.NAMES[i] for i in engine.detector_indices(cfg)]
    if cfg["group"] == "N":
        k = cfg["k"]
        for a, variant in enumerate(engine.variants(cfg)):
            for d, detector in enumerate(detectors):
                for dual in (False, True):
                    qi = int(dual)
                    global_hit = hits[:, a, k, d, qi] if dual else np.full(len(hits), engine.H)
                    yield (
                        f"{variant}/{detector}/{'dual' if dual else 'local_only'}",
                        0.05,
                        hits[:, a, :k, d, qi],
                        global_hit,
                        loss[:, a, :k, d, qi],
                        dual,
                    )
    else:
        for a, variant in enumerate(engine.variants(cfg)):
            for d, detector in enumerate(detectors):
                for qi, q in enumerate((0.05, 0.005)):
                    yield (
                        f"{variant}/{detector}",
                        q,
                        hits[:, a, :, d, qi],
                        np.full(len(hits), engine.H),
                        loss[:, a, :, d, qi],
                        False,
                    )
        if cfg["group"] == "M":
            for qi, q in enumerate((0.05, 0.005)):
                yield (
                    "raw/clip3_plus_tail",
                    q,
                    np.minimum(hits[:, 0, :, 2, qi + 2], hits[:, 0, :, 7, qi + 2]),
                    np.full(len(hits), engine.H),
                    np.minimum(loss[:, 0, :, 2, qi + 2], loss[:, 0, :, 7, qi + 2]),
                    False,
                )


def metrics(cfg, data, cohort):
    truth, tau = data["changed"], data["tau"]
    n = len(truth)
    rows = []
    baseline = None
    for method, budget, times, global_hit, losses, dual in decisions(cfg, data):
        alarms = times < engine.H
        found = alarms & truth & (times >= tau[:, None])
        early = alarms & truth & (times < tau[:, None])
        global_truth = truth.any(axis=1)
        global_alarm = global_hit < engine.H
        global_found = global_alarm & global_truth & (global_hit >= tau)
        global_early = global_alarm & global_truth & (global_hit < tau)
        v_local = (alarms & ~truth).sum(axis=1)
        v_global = global_alarm & ~global_truth
        v = v_local + v_global
        se = float(v.std(ddof=1) / np.sqrt(n))
        any_alarm = alarms.any(axis=1) | global_alarm
        lo, hi = wilson(int(any_alarm.sum()), n)
        found_fraction = found.sum(axis=1) / np.maximum(truth.sum(axis=1), 1)
        delays = (times - tau[:, None])[found]
        key = (method.split("/")[0], budget)
        if baseline is None:
            baseline = {}
        if method.endswith("/cusum025"):
            baseline[key] = found_fraction
        difference = found_fraction - baseline[key] if key in baseline else None
        row = {
            "base": cfg["base"],
            "scene": cfg["scene"],
            "cohort": cohort,
            "method": method,
            "nominal_budget": budget,
            "repeats": n,
            "k": cfg["k"],
            "configuration": engine.canonical({k: v for k, v in cfg.items() if k not in ("cohort", "stage")}),
            "mean_V": float(v.mean()),
            "EV_se": se,
            "EV_normal_low": max(0, float(v.mean() - 1.96 * se)),
            "EV_normal_high": float(v.mean() + 1.96 * se),
            "mean_V_local": float(v_local.mean()),
            "mean_V_global": float(v_global.mean()),
            "any_alarm_rate": float(any_alarm.mean()),
            "any_ci_low": lo,
            "any_ci_high": hi,
            "found_fraction": float(found_fraction.mean()) if truth.any() else "",
            "detected_count": int(found.sum()),
            "premature_local_count": int(early.sum()),
            "premature_global_count": int(global_early.sum()),
            "mean_V_with_premature": float((v + early.sum(axis=1) + global_early).mean()),
            "conditional_delay_median": float(np.median(delays)) if len(delays) else "",
            "global_found_rate": float(global_found[global_truth].mean()) if dual and global_truth.any() else "",
            "global_conditional_delay_median": float(np.median((global_hit - tau)[global_found]))
            if global_found.any()
            else "",
            "mean_injected_loss": float(data["extra_loss"].mean()),
            "mean_loss_through_first_alarm": float(losses.mean()),
            "mean_baseline_context_delta": float(data["baseline_delta"].mean()),
            "paired_found_difference_vs_cusum": float(difference.mean())
            if difference is not None and truth.any()
            else "",
            "paired_difference_se": float(difference.std(ddof=1) / np.sqrt(n))
            if difference is not None and truth.any()
            else "",
        }
        rows.append(row)
    return rows


def main(smoke=False):
    from run_queue import manifest, result_path, valid_result

    pinned = manifest() if smoke else json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    if not smoke and manifest() != pinned:
        raise ValueError("Pinned files changed")
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    tasks = pinned["tasks"]
    if smoke:
        tasks = [dict(t, reps=32 if t["cfg"]["stage"] == "train" else 2) for t in tasks if t["chunk"] == 0]
    for task in tasks:
        valid_result(result_path(task, smoke), task, digest)
    for group, folder in engine.FOLDERS.items():
        rows = []
        for base in engine.bases():
            if base["group"] != group:
                continue
            for stage, scene, _ in engine.scenes(base):
                if stage == "train":
                    continue
                selected = [
                    t
                    for t in tasks
                    if t["cfg"]["base"] == base["base"] and t["cfg"]["stage"] == stage and t["cfg"]["scene"] == scene
                ]
                parts = {
                    field: []
                    for field in ("hits", "changed", "tau", "extra_loss", "loss_before_alarm", "baseline_delta")
                }
                cohorts = []
                for task in selected:
                    with np.load(result_path(task, smoke), allow_pickle=False) as data:
                        for field, values in parts.items():
                            values.append(data[field])
                    cohorts.extend([task["cfg"]["cohort"]] * task["reps"])
                joined = {field: np.concatenate(values) for field, values in parts.items()}
                cohorts = np.array(cohorts)
                for cohort in ("all", 0, 1):
                    mask = np.ones(len(cohorts), bool) if cohort == "all" else cohorts == cohort
                    rows.extend(
                        metrics(dict(base, scene=scene), {key: value[mask] for key, value in joined.items()}, cohort)
                    )
        out = engine.ROOT / "experiments" / folder / ("smoke_report" if smoke else "report")
        out.mkdir(exist_ok=True)
        with (out / "metrics.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        lines = [
            f"# {group}: complete numerical summary",
            "",
            "Exploratory known-DGP training, not fitted calibration or acceptance of q=0.0005.",
            "Each seed cohort has independent training AND evaluation. Pooled intervals describe evaluation conditional on those two fitted thresholds, not uncertainty across an unlimited number of trained thresholds.",
            "Power comparisons require attained-level review. Pointwise intervals; normal EV intervals can be inaccurate for rare clustered alerts. Zero events do not establish zero risk.",
            "First alarm per channel; detections exclude pre-change alarms. Global alerts are ONE separate decision and never count as detection of all models.",
            "N: V is healthy-model local alerts plus a false global alert if no model changed. Premature alerts are also reported separately and added in mean_V_with_premature.",
            "O: covariate_shift/measurement_error are contextual-null stress tests. Raw unconditional MAE can change under covariate_shift; those alerts are not automatically false for the original target.",
            "Loss through first alarm includes the observation triggering the alarm. Premature alarms consume the decision and cannot be interpreted as successful prevention.",
            "",
            "| scene | method | budget | E[V] | found | global found | delay |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
        lines += [
            f"| {r['scene']} ({r['base']}) | {r['method']} | {r['nominal_budget']} | {r['mean_V']:.6g} | {r['found_fraction']} | {r['global_found_rate']} | {r['conditional_delay_median']} |"
            for r in rows
            if r["cohort"] == "all"
        ]
        (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        # Only numerical diagnostic plots, not a ranking of power.
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        null = [r for r in rows if r["cohort"] == "all" and r["scene"] == "null"]
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.scatter(range(len(null)), [r["mean_V"] / r["nominal_budget"] for r in null], s=9)
        ax.axhline(1, color="black")
        ax.axhline(1.5, color="red", linestyle="--")
        ax.set(
            xlabel="Null cells in metrics.csv order",
            ylabel="Observed / nominal",
            title=f"{group}: diagnostic null level (not acceptance)",
        )
        fig.tight_layout()
        fig.savefig(out / "null_level.png", dpi=140)
        plt.close(fig)


if __name__ == "__main__":
    main()
