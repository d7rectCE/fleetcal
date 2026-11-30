"""Descriptive, post-hoc slices of immutable M/N/O CSVs; no simulations."""

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FOLDERS = {"M": "E01M-robust-loss", "N": "E01N-two-channel", "O": "E01O-context-misspecification"}


def main():
    selected, screens, sources = [], [], {}
    for group, folder in FOLDERS.items():
        path = ROOT / "experiments" / folder / "report" / "metrics.csv"
        sources[group] = {"file": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        with path.open(encoding="utf-8", newline="") as stream:
            rows = [
                dict(row, csv_line=i, group=group, cfg=json.loads(row["configuration"]))
                for i, row in enumerate(csv.DictReader(stream), 2)
            ]
        pooled = [r for r in rows if r["cohort"] == "all"]
        for budget in sorted({r["nominal_budget"] for r in rows}):
            for scene in ("null", "covariate_shift", "measurement_error") if group == "O" else ("null",):
                subsets = {"all": [r for r in pooled if r["nominal_budget"] == budget and r["scene"] == scene]}
                if group == "O" and scene != "null":
                    subsets = {
                        variant: [r for r in subsets["all"] if r["method"].startswith(variant + "/")]
                        for variant in ("raw", "x_only", "linear_xw", "quadratic_xw", "oracle_context")
                    }
                for variant, subset in subsets.items():
                    low = "EV_normal_low" if group == "N" else "any_ci_low"
                    screens.append(
                        {
                            "group": group,
                            "scene": scene,
                            "variant": variant,
                            "budget": float(budget),
                            "cells": len(subset),
                            "min_rate": min(float(r["mean_V"]) for r in subset),
                            "max_rate": max(float(r["mean_V"]) for r in subset),
                            "lower_CI_above_1.5_nominal": sum(float(r[low]) > 1.5 * float(budget) for r in subset),
                        }
                    )
        if group == "N":
            for variant in ("raw", "median", "pca"):
                subset = [
                    r for r in pooled if r["scene"] in ("local10", "mass60") and r["method"].startswith(variant + "/")
                ]
                screens.append(
                    {
                        "group": group,
                        "scene": "partial_null",
                        "variant": variant,
                        "budget": 0.05,
                        "cells": len(subset),
                        "min_rate": min(float(r["mean_V"]) for r in subset),
                        "max_rate": max(float(r["mean_V"]) for r in subset),
                        "lower_CI_above_1.5_nominal": sum(float(r["EV_normal_low"]) > 0.075 for r in subset),
                    }
                )
        for row in rows:
            if group == "M":
                keep = (
                    float(row["nominal_budget"]) == 0.005
                    and row["scene"] in ("null", "dense_025", "sparse27_025", "sparse5_025", "burst5_025")
                    and row["method"]
                    in (
                        "raw/cusum025",
                        "raw/clip3",
                        "raw/tail_cusum",
                        "raw/clip3_plus_tail",
                        "raw/mean168",
                        "raw/whiten_cusum",
                    )
                )
            elif group == "N":
                keep = "cusum025" in row["method"] or "mean168" in row["method"]
            else:
                keep = (
                    row["cfg"]["noise"] == "ar03"
                    and row["method"].endswith("/cusum025")
                    and float(row["nominal_budget"]) == 0.005
                )
            if keep:
                selected.append(row)
    result = {
        "created": datetime.now().astimezone().isoformat(timespec="seconds"),
        "scope": "Post-hoc descriptive slices. Pointwise intervals and varying attained levels; no confirmatory selection or automatic winner. O contextual-null is distinct from unconditional MAE-null.",
        "sources": sources,
        "screens": screens,
        "selected": selected,
    }
    (HERE / "selected_rows.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# M/N/O: descriptive CSV slices",
        "",
        result["scope"],
        "",
        "| Group | Configuration | Scene | Method | Budget | E[V] | Found | Global found | Delay |",
        "|---|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in selected:
        if row["cohort"] == "all":
            cfg = {key: value for key, value in row["cfg"].items() if key not in ("group", "base", "scene", "n")}
            lines.append(
                f"| {row['group']} | {json.dumps(cfg, sort_keys=True)} | {row['scene']} | {row['method']} | {row['nominal_budget']} | {float(row['mean_V']):.6g} | {row['found_fraction']} | {row['global_found_rate']} | {row['conditional_delay_median']} |"
            )
    (HERE / "SLICES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"selected_rows": len(selected), "screens": screens}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
