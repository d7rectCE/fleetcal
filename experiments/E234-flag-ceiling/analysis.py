"""E234 summaries computed only from saved, hashed cells and the pilot."""

import math

import numpy as np
from engine import DETECTORS, ENDS, GRID, LAWS, MAIN, N, check, first_term
from pilot import RAW, cp, read

NUMERIC = 1e-8
FAMILY = 2 * 2 * 5 * 2 * 9 * 2


def candidate_table(max_log, budgets):
    n = len(max_log)
    epsilon = math.sqrt(math.log(FAMILY / 0.05) / (2 * n))
    candidates = []
    for z, null in enumerate(LAWS[:2]):
        b = float(np.mean(budgets[z]))
        for c in GRID:
            a = float(np.mean(first_term(max_log[:, z], c)))
            check(0 <= a <= 1 and 0 <= b <= 1, "component range")
            u1 = min(1.0, a + epsilon)
            u2 = min(1.0, b + epsilon)
            candidates.append(
                {
                    "null": null,
                    "c": c,
                    "mean_D": a,
                    "mean_P_scaled": b,
                    "upper_D": u1,
                    "upper_P_scaled": u2,
                    "point_sum": a + (c / 2000) * b,
                    "upper": min(1.0, u1 + (c / 2000) * u2 + NUMERIC),
                }
            )
    return candidates


def frequency(events):
    k = int(np.count_nonzero(events))
    return {"paths": k, "events": int(events.sum()), "frequency": k / len(events), "cp95": cp(k, len(events))}


def summarize(manifest):
    rows = []
    raw = []
    for seed in MAIN:
        quotas = []
        for law in LAWS:
            cell = next(m for m in manifest["cells"] if m["seed"] == seed and m["law"] == law)
            with np.load(RAW / cell["file"], allow_pickle=False) as data:
                early, count = data["early"], data["count"]
                if law != "D":
                    quotas.append(data["quota"])
                else:
                    maxima = data["max_log"]
            for d, name in enumerate(DETECTORS):
                raw.append(
                    {
                        "seed": seed,
                        "law": law,
                        "source": name,
                        "n": len(count),
                        "early": frequency(early[:, d]),
                        "full": frequency(early[:, d] + count[:, d, 1]),
                        "through_336": frequency(early[:, d] + count[:, d, 0]),
                        "window_336": frequency(count[:, d, 0]),
                        "window_720": frequency(count[:, d, 1]),
                    }
                )
        for d, name in enumerate(DETECTORS):
            for j, end in enumerate(ENDS):
                limits = candidate_table(maxima[:, d, j, :], [q[:, d, j] for q in quotas])
                winner = min(limits, key=lambda r: r["upper"])
                observed = next(
                    r[f"window_{end}"] for r in raw if r["seed"] == seed and r["law"] == "D" and r["source"] == name
                )
                check(
                    observed["frequency"] == limits[0]["mean_D"] == limits[len(GRID)]["mean_D"], "c=0 not flag presence"
                )
                rows.append(
                    {
                        "seed": seed,
                        "end": end,
                        "source": name,
                        "flag_paths_D": observed["paths"],
                        "flag_rate_D": observed["frequency"],
                        "flag_only_upper": limits[0]["upper"],
                        "best": winner,
                        "grid": limits,
                    }
                )
    verdicts = []
    for end in ENDS:
        for detector in DETECTORS:
            pair = [r for r in rows if r["source"] == detector and r["end"] == end]
            upper = [r["best"]["upper"] for r in pair]
            check(len(pair) == 2, "need both seeds")
            verdicts.append(
                {
                    "source": detector,
                    "end": end,
                    "upper_by_seed": upper,
                    "excluded": all(u < 0.8 for u in upper),
                    "excluded_by_flags_alone": all(r["flag_only_upper"] < 0.8 for r in pair),
                }
            )
    pilot = read(RAW / "pilot.json")
    return {
        "n_per_cell": N,
        "seeds": MAIN,
        "sources": DETECTORS,
        "nominal_target": 0.8,
        "family": FAMILY,
        "alpha": 0.05,
        "one_component_margin": math.sqrt(math.log(FAMILY / 0.05) / (2 * N)),
        "numerical_margin": NUMERIC,
        "verdicts": verdicts,
        "bounds": rows,
        "raw_flags": raw,
        "pilot": pilot["summary"],
        "pilot_events": [{"law": c["law"], "seed": c["seed"], "flags": c["ranks"]} for c in pilot["cells"]],
        "cost": {
            "pilot_forecast_seconds": pilot["projected_seconds"],
            "main_wall_seconds": manifest["main_wall_seconds"],
            "pilot_ranking_seconds": sum(c["rank_seconds"] for c in pilot["summary"].values()),
            "pilot_audit_seconds": sum(r["audit_seconds"] for c in pilot["cells"] for r in c["ranks"]),
            "artifact_bytes_before_report": manifest["artifact_bytes"],
        },
    }
