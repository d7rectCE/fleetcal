"""Traceable descriptive selections from saved summaries; no fitting or simulation."""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FOLDERS = {
    "I": "E01I-detector-portfolio",
    "J": "E01J-seasonal-options",
    "K": "E01K-panel-options",
    "L": "E01L-calibrator-screen",
}


def main():
    selected, sources, screens = {}, {}, []
    for group, folder in FOLDERS.items():
        path = ROOT / "experiments" / folder / "report" / "metrics.csv"
        sources[group] = {"file": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        with path.open(encoding="utf-8", newline="") as stream:
            rows = [
                dict(row, cfg=json.loads(row["configuration"]), csv_line=line)
                for line, row in enumerate(csv.DictReader(stream), 2)
            ]
        for budget in (0.05, 0.005):
            if group == "K" and budget == 0.005:
                continue
            null = [
                r
                for r in rows
                if r["cohort"] == "all"
                and r["scene"] == "null"
                and abs(float(r["nominal_fleet_budget"]) - budget) < 1e-10
            ]
            for variant in sorted({r["variant"] for r in null}):
                cells = [r for r in null if r["variant"] == variant]
                low = "EV_normal_low" if group == "K" else "any_ci_low"
                screens.append(
                    {
                        "group": group,
                        "variant": variant,
                        "nominal": budget,
                        "cells": len(cells),
                        "min_EV": min(float(r["mean_V"]) for r in cells),
                        "max_EV": max(float(r["mean_V"]) for r in cells),
                        "pointwise_lower_above_1_5_nominal": sum(float(r[low]) > 1.5 * budget for r in cells),
                    }
                )
        if group == "I":
            selected["I_t3_scores"] = [
                r
                for r in rows
                if r["cfg"]["noise"] == "t3"
                and float(r["q"]) == 0.005
                and r["detector"] in ("cusum025", "clipped_cusum", "mean672", "scan_multiscale")
                and r["scene"] in ("null", "step_mid", "pulse", "step_late")
            ]
        elif group == "J":
            selected["J_profiles"] = [
                r
                for r in rows
                if (r["cfg"]["season"], r["cfg"]["n"]) in (("year", 2000), ("month", 8000), ("multi", 8000))
                and float(r["q"]) == 0.05
                and r["detector"] == "cusum025"
                and r["variant"] in ("raw", "hour", "fourier_covered", "context")
            ]
            selected["J_year_rare"] = [
                r
                for r in rows
                if r["cfg"]["season"] == "year"
                and r["cfg"]["n"] == 2000
                and float(r["q"]) == 0.005
                and r["detector"] == "cusum025"
                and r["variant"] in ("raw", "context")
            ]
        elif group == "K":
            selected["K_partial_null"] = [
                r
                for r in rows
                if r["cfg"]["k"] == 10
                and r["cfg"]["rho"] == 0
                and not r["cfg"]["hetero"]
                and r["detector"] == "mean672"
                and r["variant"] in ("raw", "pca_fixed")
                and r["scene"] in ("null", "local10", "mass60")
                and abs(float(r["nominal_fleet_budget"]) - 0.05) < 1e-10
            ]
            selected["K_heterogeneous"] = [
                r
                for r in rows
                if r["cfg"]["k"] == 30
                and r["cfg"]["rho"] == 0.6
                and r["cfg"]["hetero"]
                and r["detector"] == "cusum025"
                and r["scene"] in ("null", "local10", "mass60", "mass100")
                and abs(float(r["nominal_fleet_budget"]) - 0.05) < 1e-10
            ]
        else:
            selected["L_null_cusum"] = [r for r in rows if r["detector"] == "cusum025" and r["scene"] == "null"]
            selected["L_robust_t3"] = [
                r
                for r in rows
                if r["cfg"]["noise"] == "t3"
                and float(r["q"]) == 0.05
                and r["detector"] in ("cusum025", "clipped_cusum", "mean672")
                and r["variant"] in ("arp_t", "oracle_unconditional")
            ]
            selected["L_oracle_caveat"] = [
                r
                for r in rows
                if r["cfg"]["noise"] == "slow"
                and float(r["q"]) == 0.005
                and r["scene"] == "null"
                and r["variant"] == "oracle_unconditional"
                and r["detector"] == "ewma020"
            ]
    output = {
        "scope": "Post-hoc descriptive examples; not a confirmatory selection or equal-attained-level ranking. Full matrices remain in source CSVs; cohorts share oracle train thresholds.",
        "sources": sources,
        "null_screens": screens,
        "selected": selected,
    }
    (HERE / "selected_rows.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Проверяемые срезы завершённой очереди I–L",
        "",
        output["scope"],
        "",
        "Числа извлечены из сохранённых CSV. Нулевые строки: E[V] и частота; альтернативы: E[V] только по исправным моделям, found — отдельно. Интервалы вероятности любой тревоги нельзя выдавать за интервалы found или E[V] парка.",
        "",
        "## Поисковые флаги нулевого уровня",
        "",
        "Точечные CI без поправки на весь поиск; числа флагов не являются глобальными тестами. Отсутствие флага не подтверждает точный номинал.",
        "",
        "| Блок | Ветка | Номинал | Ячеек | Диапазон E[V] | Нижняя CI > 1,5 номинала |",
        "|---|---|---:|---:|---|---:|",
    ]
    for r in screens:
        lines.append(
            f"| {r['group']} | {r['variant']} | {r['nominal']} | {r['cells']} | {r['min_EV']:.5g}–{r['max_EV']:.5g} | {r['pointwise_lower_above_1_5_nominal']} |"
        )
    for name, rows in selected.items():
        lines += [
            "",
            f"## {name}",
            "",
            "| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |",
            "|---:|---|---|---|---|---:|---:|---:|---:|",
        ]
        for r in rows:
            if r["cohort"] != "all":
                continue
            conditions = {k: v for k, v in r["cfg"].items() if k in ("noise", "season", "n", "k", "rho", "hetero")}
            found = f"{float(r['found_fraction']):.6g}" if r["found_fraction"] else "—"
            lines.append(
                f"| {r['csv_line']} | {json.dumps(conditions)} | {r['scene']} | {r['variant']} | {r['detector']} | {r['q']} | {float(r['mean_V']):.6g} | {found} | {r['conditional_delay_median'] or '—'} |"
            )
    (HERE / "SLICES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Extracted {sum(map(len, selected.values()))} rows including cohorts; {len(screens)} null screen summaries.")


if __name__ == "__main__":
    main()
