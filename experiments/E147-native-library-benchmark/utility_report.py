"""Compare unchanged NannyML scores using only frozen E147 synthetic outcomes."""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DETECTOR = "nannyml_mae"
NATIVE = ("native_upper", "native_two_sided")
RANK, SIMPLE = "period_rank", "simple_threshold"
OTHER = ("bates_simes", "wilks", "model_replay")
KEY = ("cohort", "law", "detector", "scope", "m", "bank", "K", "scenario")
METRICS = ("count", "early", "post_change", "median_delay_ticks_among_post_change")
RISK = ("lower95", "upper95", "fixed_bank_status", "EV_homogeneous", "EV_upper95")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expected_keys(cohort, law, cfg):
    scenarios = ["null", *cfg["alternatives"]]
    native = itertools.product(["native"], [0], [-1], cfg["fleets"], scenarios, NATIVE)
    calibrated = itertools.product(
        cfg["scopes"], cfg["sizes"], range(cfg["banks"]), cfg["fleets"], scenarios, (RANK, SIMPLE, *OTHER)
    )
    return {
        (str(cohort), law, DETECTOR, scope, str(size), str(bank), str(fleet), scenario, method)
        for scope, size, bank, fleet, scenario, method in itertools.chain(native, calibrated)
    }


def native_key(key, method):
    cohort, law, detector, _scope, _size, _bank, fleet, scenario = key
    return cohort, law, detector, "native", "0", "-1", fleet, scenario, method


def index_rates(rows, cohort, law, cfg):
    table = {}
    for row in rows:
        if row["detector"] != DETECTOR:
            continue
        key = tuple(row[field] for field in (*KEY, "method"))
        if key in table:
            raise ValueError(f"duplicate rate key: {key}")
        scenario = row["scenario"]
        expected_n = cfg["null_paths"] if scenario == "null" else cfg["alternative_paths"]
        if int(row["n"]) != expected_n or float(row["q"]) != cfg["alpha"] / int(row["K"]):
            raise ValueError(f"denominator or quota mismatch: {key}")
        table[key] = row
    expected = expected_keys(cohort, law, cfg)
    if table.keys() != expected:
        raise ValueError(f"missing or unexpected rate counterpart: {sorted(expected ^ table.keys())[:3]}")
    return table


def joined(table, key):
    try:
        rank, simple = (table[(*key, method)] for method in (RANK, SIMPLE))
        upper, two_sided = (table[native_key(key, method)] for method in NATIVE)
    except KeyError as error:
        raise ValueError(f"missing method/counterpart: {error}") from error
    if {field: value for field, value in rank.items() if field != "method"} != {
        field: value for field, value in simple.items() if field != "method"
    }:
        raise ValueError(f"different stored rank/threshold outcomes: {key}")
    if any((row["n"], row["q"]) != (rank["n"], rank["q"]) for row in (upper, two_sided)):
        raise ValueError(f"native/calibrated denominator or quota mismatch: {key}")
    return rank, upper, two_sided


def status(row):
    if row["decision_status"] == "unreachable":
        if row["threshold"] != "inf" or int(row["count"]) != 0:
            raise ValueError("unreachable threshold cannot release an alarm")
        return "abstention_unreachable"
    if row["decision_status"] not in {"reachable", "native_not_budget_calibrated"} or row["threshold"] == "inf":
        raise ValueError("inconsistent threshold reachability")
    return row["fixed_bank_status"]


def first(hits):
    return np.where(hits.any(axis=1), hits.argmax(axis=1), -1)


def nanny_hits(scores, upper, lower):
    upper_hits = scores > upper
    return upper_hits, upper_hits | (scores < lower)


def ordinary_hits(scores, maxima, eligible, level):
    ordered = np.sort(maxima)
    denominator = len(ordered) + 1
    probability = (denominator - np.searchsorted(ordered, scores, side="left")) / denominator
    admissible = np.flatnonzero(np.arange(1, denominator) / denominator <= level)
    cutoff = ordered[-int(admissible[-1] + 1)] if admissible.size else math.inf
    rank_hits = (probability <= level) & eligible
    threshold_hits = (scores > cutoff) & eligible
    if not np.array_equal(rank_hits, threshold_hits):
        raise ValueError("rank/threshold differ at a stored look")
    return rank_hits, float(cutoff)


def assert_metrics(crossings, row):
    hits = int(np.count_nonzero(crossings >= 0))
    post = crossings[crossings >= 2] if row["scenario"] != "null" else []
    early = hits - len(post) if row["scenario"] != "null" else 0
    delay = float(np.median((post + 1) * 24 - 48)) if len(post) else None
    stored = row[METRICS[-1]]
    actual = hits, early, len(post), delay
    expected = (*(int(row[field]) for field in METRICS[:3]), float(stored) if stored else None)
    if actual != expected:
        raise ValueError(f"score decisions do not reproduce stored outcomes: {row}")


def paired_first(native, candidate, *, window, alternative):
    if native.ndim != 1 or native.shape != candidate.shape:
        raise ValueError("paired decisions require the same ordered paths")
    native_alarm, candidate_alarm = native >= 0, candidate >= 0
    result = {
        "only_native": int(np.count_nonzero(native_alarm & ~candidate_alarm)),
        "only_candidate": int(np.count_nonzero(candidate_alarm & ~native_alarm)),
        "both": int(np.count_nonzero(native_alarm & candidate_alarm)),
        "neither": int(np.count_nonzero(~native_alarm & ~candidate_alarm)),
    }
    timing = (
        "both_early",
        "native_early_candidate_post",
        "native_post_candidate_early",
        "jointly_post_change",
        "candidate_earlier",
        "same_time",
        "candidate_later",
        "difference_minus_one_window",
        "difference_plus_one_window",
        "median_candidate_minus_native_ticks",
    )
    if not alternative:
        return {**result, **dict.fromkeys(timing)}
    joint_post = (native >= 2) & (candidate >= 2)
    difference = (candidate[joint_post] - native[joint_post]) * window
    return {
        **result,
        "both_early": int(np.count_nonzero(native_alarm & candidate_alarm & (native < 2) & (candidate < 2))),
        "native_early_candidate_post": int(np.count_nonzero(native_alarm & (native < 2) & (candidate >= 2))),
        "native_post_candidate_early": int(np.count_nonzero((native >= 2) & candidate_alarm & (candidate < 2))),
        "jointly_post_change": len(difference),
        "candidate_earlier": int(np.count_nonzero(difference < 0)),
        "same_time": int(np.count_nonzero(difference == 0)),
        "candidate_later": int(np.count_nonzero(difference > 0)),
        "difference_minus_one_window": int(np.count_nonzero(difference == -window)),
        "difference_plus_one_window": int(np.count_nonzero(difference == window)),
        "median_candidate_minus_native_ticks": float(np.median(difference)) if len(difference) else None,
    }


def outcome_columns(prefix, outcome, is_null):
    return {
        **{f"{prefix}_{field}": outcome[field] if not is_null or field == "count" else "" for field in METRICS},
        f"{prefix}_no_alarm": int(outcome["n"]) - int(outcome["count"]),
        **{f"{prefix}_{field}": outcome[field] if is_null else "" for field in RISK},
    }


def aligned_row(key, trio, fit):
    rank = trio[0]
    row = dict(zip(KEY, key, strict=True))
    is_null = rank["scenario"] == "null"
    risk_status = status(rank)
    row.update(
        H_ticks=fit["H_ticks"],
        window_ticks=fit["window_ticks"],
        nannyml_version=fit["nannyml_version"],
        score_fit_sha256=fit["score_fit_sha256"],
        q=rank["q"],
        n_shared_queries=rank["n"],
        native_score_fit_rows=fit["score_fit_rows"],
        native_upper_cut=fit["native_upper_cut"],
        native_lower_cut_two_sided_only=fit["native_lower_cut"],
        native_empirical_bank_periods=0,
        rank_threshold_bank_periods_synthetic=rank["empirical_bank_periods"],
        measured_real_calibration_periods=0,
        rank_threshold_model_replay_paths=0,
        rank_threshold_cut=rank["threshold"],
        rank_grid_floor=rank["grid_floor"],
        rank_threshold_decision_status="abstention_unreachable"
        if rank["decision_status"] == "unreachable"
        else "reachable",
        rank_threshold_identical=True,
    )
    for prefix, outcome in zip(("rank_threshold", *NATIVE), trio, strict=True):
        row.update(outcome_columns(prefix, outcome, is_null))
        if is_null and prefix == "rank_threshold":
            row[f"{prefix}_fixed_bank_status"] = risk_status
    return row


def append_pair(row, method, native, candidate):
    fields = paired_first(native, candidate, window=row["window_ticks"], alternative=row["scenario"] != "null")
    row.update({f"{method}_vs_native_upper_{field}": value for field, value in fields.items()})


def pair_summary(aligned):
    groups = defaultdict(list)
    for row in aligned:
        if row["scenario"] != "null":
            for method in ("rank_threshold", "bates_simes", "wilks"):
                groups[row["scope"], row["scenario"], method].append(row)
    result = []
    for (scope, scenario, method), rows in sorted(groups.items()):
        reached = [row for row in rows if row[f"{method}_decision_status"] == "reachable"]
        joint = [row[f"{method}_vs_native_upper_jointly_post_change"] for row in reached]
        result.append(
            {
                "scope": scope,
                "scenario": scenario,
                "method": method,
                "comparison_cells": len(rows),
                "unreachable_cells": len(rows) - len(reached),
                "reachable_cells_without_joint_post": joint.count(0),
                "reachable_joint_post_per_cell_min_max": [min(joint), max(joint)] if joint else None,
            }
        )
    return result


def verify_cell(result, table, fit, cfg):
    scenarios = ["null", *cfg["alternatives"]]
    chunks = cfg["horizon"] // cfg["window"]
    with np.load(result, allow_pickle=False) as saved:
        bank = saved["bank"][..., 1]
        null = saved["null"][..., 1]
        alternatives = saved["alternatives"][..., 1]
        upper, lower = float(saved["native_upper"]), float(saved["native_lower"])
    if (upper, lower) != (fit["native_upper_cut"], fit["native_lower_cut"]) or not lower <= upper:
        raise ValueError("stored score/setting mismatch")
    expected_shapes = (
        (cfg["banks"], max(cfg["sizes"]), chunks),
        (cfg["null_paths"], chunks),
        (len(cfg["alternatives"]), cfg["alternative_paths"], chunks),
    )
    if any(
        array.shape != shape or not np.isfinite(array).all()
        for array, shape in zip((bank, null, alternatives), expected_shapes, strict=True)
    ):
        raise ValueError("invalid or incomplete score paths")
    scores = np.concatenate([null, *alternatives])
    groups = np.split(
        np.arange(len(scores)), np.cumsum([len(null)] + [cfg["alternative_paths"]] * (len(scenarios) - 2))
    )
    all_eligible = np.ones_like(scores, dtype=bool)
    upper_hits, two_sided_hits = nanny_hits(scores, upper, lower)
    native_cross = first(upper_hits)
    base = (str(fit["cohort"]), fit["law"], DETECTOR)
    for method, crosses in zip(NATIVE, (native_cross, first(two_sided_hits)), strict=True):
        for fleet, (scenario, indices) in itertools.product(cfg["fleets"], zip(scenarios, groups, strict=True)):
            key = (*base, "native", "0", "-1", str(fleet), scenario)
            assert_metrics(crosses[indices], table[(*key, method)])
    rows = []
    for scope in cfg["scopes"]:
        eligible = upper_hits if scope == "native_flags" else all_eligible
        maxima = (np.where(bank > upper, bank, -math.inf) if scope == "native_flags" else bank).max(axis=-1)
        for bank_id, size, fleet in itertools.product(range(cfg["banks"]), cfg["sizes"], cfg["fleets"]):
            key = (*base, scope, str(size), str(bank_id), str(fleet))
            hits, cutoff = ordinary_hits(scores, maxima[bank_id, :size], eligible, cfg["alpha"] / fleet)
            crosses = first(hits)
            conditional = {}
            for method in ("bates_simes", "wilks"):
                cut = float(table[(*key, "null", method)]["threshold"])
                conditional[method] = (cut, first((scores > cut) & eligible))
            for scenario, indices in zip(scenarios, groups, strict=True):
                full_key = (*key, scenario)
                outcomes = joined(table, full_key)
                rank = outcomes[0]
                if float(rank["threshold"]) != cutoff:
                    raise ValueError(f"rank cutoff differs: {full_key}")
                assert_metrics(crosses[indices], rank)
                row = aligned_row(full_key, outcomes, fit)
                append_pair(row, "rank_threshold", native_cross[indices], crosses[indices])
                for method, (cut, candidate_cross) in conditional.items():
                    outcome = table[(*full_key, method)]
                    if float(outcome["threshold"]) != cut:
                        raise ValueError(f"inconsistent stored threshold across scenarios: {full_key}, {method}")
                    assert_metrics(candidate_cross[indices], outcome)
                    is_null = scenario == "null"
                    row.update(outcome_columns(method, outcome, is_null))
                    row[f"{method}_cut"] = outcome["threshold"]
                    row[f"{method}_decision_status"] = (
                        "abstention_unreachable" if outcome["decision_status"] == "unreachable" else "reachable"
                    )
                    if is_null:
                        row[f"{method}_fixed_bank_status"] = status(outcome)
                    append_pair(row, method, native_cross[indices], candidate_cross[indices])
                rows.append(row)
    return rows


def grid(cfg):
    rows = []
    for size, fleet in itertools.product(cfg["sizes"], cfg["fleets"]):
        q = cfg["alpha"] / fleet
        floor = 1 / (size + 1)
        bs_floor = max(floor, -math.expm1(math.log(cfg["delta"]) / max(1, size // 2)))
        rows.append(
            {
                "m": size,
                "K": fleet,
                "q": q,
                "rank_grid_floor": floor,
                RANK: floor <= q,
                "bates_simes": bs_floor <= q,
                "wilks": math.exp(size * math.log1p(-q)) <= cfg["delta"],
            }
        )
    return rows


def diagnostics(tables, rules, cfg):
    allowed = {(str(row["m"]), str(row["K"])): row for row in rules}
    cells = defaultdict(list)
    for table in tables:
        for row in table.values():
            method, scope = row["method"], row["scope"]
            if scope not in cfg["scopes"] or method not in (RANK, *OTHER):
                continue
            if method != "model_replay" and (
                (row["decision_status"] == "reachable") != allowed[row["m"], row["K"]][method]
            ):
                raise ValueError("stored reachability disagrees with preset grid")
            if row["scenario"] == "null" and scope == "native_flags":
                size = int(row["m"]) if method != "model_replay" else cfg["model_paths"]
                cells[(row["law"], size, int(row["K"]), method)].append(row)
    summaries = []
    for (law, size, fleet, method), rows in sorted(cells.items()):
        unique = {(row["cohort"], row["bank"]): row for row in rows}
        for row in rows:
            canonical = unique[row["cohort"], row["bank"]]
            if any(row[field] != canonical[field] for field in row if field != "m"):
                raise ValueError("model-bank repeated rows disagree")
        states = Counter(status(row) for row in unique.values())
        risk = [float(row["EV_homogeneous"]) for row in unique.values() if row["decision_status"] == "reachable"]
        summaries.append(
            {
                "law": law,
                "size": size,
                "K": fleet,
                "method": method,
                "stored_rows": len(rows),
                "bank_cells": len(unique),
                "statuses": dict(states),
                "descriptive_EV_min_max": [min(risk), max(risk)] if risk else None,
            }
        )
    return summaries


def panel_rows(source, cohort, cfg):
    rows = {}
    for row in source:
        if row["detector"] != DETECTOR or row["method"] not in (*NATIVE, RANK, SIMPLE):
            continue
        key = row["scope"], int(row["K"]), row["fraction"], row["method"]
        if (
            key in rows
            or int(row["cohort"]) != cohort
            or int(row["panels"]) != cfg["panel_paths"]
            or row["bank"] != "0"
            or int(row["m"]) != max(cfg["sizes"])
        ):
            raise ValueError(f"panel key/denominator mismatch: {key}")
        rows[key] = row
    expected = set(itertools.product(cfg["scopes"], cfg["fleets"], ("0.0", "0.1", "0.5"), (NATIVE[0], RANK, SIMPLE)))
    if rows.keys() != expected:
        raise ValueError("missing or unexpected panel counterpart")
    fields = (
        "mean_false_addresses",
        "panel_mean_lower95_normal_descriptive",
        "panel_mean_upper95_normal_descriptive",
        "native_or_significant_detection_rate",
    )
    joined_rows = []
    for scope, fleet, fraction in itertools.product(cfg["scopes"], cfg["fleets"], ("0.0", "0.1", "0.5")):
        rank, simple, native = (rows[scope, fleet, fraction, method] for method in (RANK, SIMPLE, NATIVE[0]))
        if any(rank[field] != simple[field] for field in rank if field != "method"):
            raise ValueError("different stored rank/threshold panel outcomes")
        equivalent_upper = rows["native_flags", fleet, fraction, NATIVE[0]]
        if any(native[field] != equivalent_upper[field] for field in native if field != "scope"):
            raise ValueError("native upper panel cannot change with wrapper scope")
        shared = ("cohort", "bank", "m", "K", "fraction", "changed", "panels", "healthy_addresses")
        if any(rank[field] != native[field] for field in shared) or any(
            row["healthy_scores_unchanged"] != "True" for row in (rank, native)
        ):
            raise ValueError("panel denominators or paired healthy scores disagree")
        record = {field: rank[field] for field in shared}
        record.update(law="ar_gaussian", H_ticks=cfg["horizon"], rho=cfg["rho"], scope=scope)
        for prefix, outcome in (("rank_threshold", rank), ("native_upper", native)):
            record.update({f"{prefix}_{field}": outcome[field] for field in fields})
        record["native_two_sided"] = "not_stored_for_panels"
        record["rank_threshold_identity"] = "stored_panel_summaries_match"
        joined_rows.append(record)
    return joined_rows


def runtime(parity, costs, smoke, cfg):
    return {
        "full_api_combined": {
            "paths_per_cell": 6,
            "chunks_per_path": cfg["horizon"] // cfg["window"],
            "cells": [{"cohort": row["cohort"], "law": row["law"], **row["timing"]} for row in parity],
        },
        "parity_kernel_same_fixture_seconds": None,
        "warm_kernel_smoke_combined": smoke,
        "batch_kernel_combined": costs,
        "bank_and_model_paths_per_cell": [cfg["banks"] * max(cfg["sizes"]), cfg["banks"] * cfg["model_paths"]],
        "audit_and_alternative_paths_per_cell": [
            cfg["null_paths"],
            cfg["alternative_paths"] * len(cfg["alternatives"]),
        ],
        "native_nannyml_only_seconds": None,
        "wrapper_fit_overhead_seconds": None,
        "wrapper_inference_overhead_seconds": None,
        "simple_threshold_overhead_seconds": None,
        "annotation_score_only_timing_supplement": "../utility-cost/results.json",
    }


def collect(results):
    manifest_path = results / "manifest.json"
    manifest = read_json(manifest_path)
    receipt = read_json(results / "run-receipt.json")
    if receipt["state"] != "complete" or digest(manifest_path) != receipt["manifest_sha256"]:
        raise ValueError("refusing E147 results without a verified complete manifest")

    def artifact(name):
        path = results / name
        if digest(path) != manifest["artifacts"][name]:
            raise ValueError(f"frozen artifact digest mismatch: {name}")
        return path

    freeze = read_json(artifact("freeze.json"))
    cfg = freeze["config"]
    if (
        cfg != manifest["config"]
        or freeze["sources"] != manifest["sources"]
        or (cfg["horizon"], cfg["window"]) != (96, 24)
    ):
        raise ValueError("mismatched frozen E147 setup")
    for name, sha in freeze["sources"].items():
        if digest(HERE / name) != sha:
            raise ValueError(f"frozen source digest mismatch: {name}")
    parity = read_json(artifact("parity/parity.json"))
    costs = read_json(artifact("costs.json"))
    expected_cells = set(itertools.product(cfg["cohorts"], cfg["laws"]))
    for items in (parity, costs):
        if len(items) != len(expected_cells) or {(row["cohort"], row["law"]) for row in items} != expected_cells:
            raise ValueError("missing or duplicate parity/runtime cell")
    if any(row["versions"] != cfg["versions"] or not row["max_error"] <= 1e-12 for row in parity):
        raise ValueError("mismatched library versions or failed score parity")
    tables, aligned = [], []
    for item in parity:
        cohort, law = item["cohort"], item["law"]
        table = index_rates(read_csv(artifact(f"rates-{cohort}-{law}.csv")), cohort, law, cfg)
        api = read_json(artifact(f"parity/{cohort}-{law}-api.json"))
        api_hits = nanny_hits(np.asarray(api["scores"], dtype=float)[..., 1], api["upper"], api["lower"])
        if (
            any(api[field] != item[field] for field in ("upper", "lower", "reference_sha256", "versions"))
            or not np.array_equal(api_hits[0], np.asarray(api["native_flags_upper"])[..., 1])
            or not np.array_equal(api_hits[1], api["nanny_two_sided"])
            or not np.array_equal(api_hits[1], np.asarray(api["library_flags"])[..., 1])
        ):
            raise ValueError("saved API alerts do not match native settings or strict threshold semantics")
        fit = {
            "cohort": cohort,
            "law": law,
            "H_ticks": cfg["horizon"],
            "window_ticks": cfg["window"],
            "nannyml_version": item["versions"]["nannyml"],
            "score_fit_sha256": item["reference_sha256"],
            "score_fit_rows": item["reference_chunking"]["rows"],
            "native_upper_cut": item["upper"],
            "native_lower_cut": item["lower"],
        }
        aligned.extend(verify_cell(artifact(f"scores-{cohort}-{law}.npz"), table, fit, cfg))
        tables.append(table)
    panels = [
        row for cohort in cfg["cohorts"] for row in panel_rows(read_csv(artifact(f"panels-{cohort}.csv")), cohort, cfg)
    ]
    rules = grid(cfg)
    checked = sum(int(row["n_shared_queries"]) for row in aligned)
    summary = {
        "config": cfg,
        "manifest_sha256": receipt["manifest_sha256"],
        "source_hashes_verified": len(freeze["sources"]),
        "max_parity_error": max(row["max_error"] for row in parity),
        "rank_threshold_outcome_groups": len(aligned),
        "rank_threshold_first_crossings_checked": checked,
        "rank_threshold_look_decisions_checked": (cfg["horizon"] // cfg["window"]) * checked,
        "grid": rules,
        "operational_count_thresholds": read_json(artifact("operating-grid.json")),
        "fixed_bank_descriptive": diagnostics(tables, rules, cfg),
        "paired_alternative_cell_summary_not_pooled": pair_summary(aligned),
        "runtime": runtime(parity, costs, read_json(artifact("smoke.json")), cfg),
        "registered_compute_seconds": receipt["compute_seconds"],
    }
    return aligned, panels, summary


def table(headers, rows):
    return "\n".join("| " + " | ".join(map(str, row)) + " |" for row in (headers, ["---"] * len(headers), *rows))


def ru(value, precision=4):
    return f"{float(value):.{precision}f}".replace(".", ",")


def span(values):
    return f"{ru(min(values))}–{ru(max(values))}"


def risk_cell(row, prefix):
    def field(name):
        return row[f"{prefix}_{name}"]

    classes = {
        "within_fixed_bank_bound": "в пределах",
        "above_fixed_bank_bound": "выше",
        "inconclusive": "не ясно",
        "abstention_unreachable": "отказ",
    }
    lower = int(row["K"]) * float(field("lower95"))
    return (
        f"{field('count')}; {ru(field('EV_homogeneous'))} "
        f"[{ru(lower)}; {ru(field('EV_upper95'))}]; {classes[field('fixed_bank_status')]}"
    )


def detection_cell(row, prefix):
    early, after, no_alarm = (row[f"{prefix}_{field}"] for field in ("early", "post_change", "no_alarm"))
    return f"{early} / {after} / {no_alarm}"


def pairing_cell(row, method):
    prefix = f"{method}_vs_native_upper_"
    return tuple(
        row[prefix + suffix]
        for suffix in (
            "only_native",
            "only_candidate",
            "both",
            "neither",
            "jointly_post_change",
            "candidate_earlier",
            "same_time",
            "candidate_later",
        )
    )


def render(aligned, panels, summary):
    cfg = summary["config"]
    scopes = {
        (row["cohort"], row["law"], row["scope"], row["K"], row["scenario"]): row
        for row in aligned
        if row["bank"] == "0" and int(row["m"]) == max(cfg["sizes"])
    }
    heads = ("Когорта", "Закон", "Верх NannyML", "Двухсторонний NannyML", "fleetcal flags-only = строгий порог")
    prefixes = (*NATIVE, "rank_threshold")
    sample = [(str(cohort), law, "native_flags", "10") for cohort in cfg["cohorts"] for law in sorted(cfg["laws"])]
    null_sample = [scopes[(*key, "null")] for key in sample]
    reductions = sum(int(row["rank_threshold_count"]) < int(row["native_upper_count"]) for row in null_sample)
    above_budget = sum(row["rank_threshold_fixed_bank_status"] == "above_fixed_bank_bound" for row in null_sample)

    def all_scope(key):
        return (*key[:2], "all_chunks", *key[3:])

    alt_heads = (*heads, "all-ticks = его строгий порог")
    risk = table(
        alt_heads,
        [
            (
                *key[:2],
                *(risk_cell(scopes[(*key, "null")], prefix) for prefix in prefixes),
                risk_cell(scopes[(*all_scope(key), "null")], "rank_threshold"),
            )
            for key in sample
        ],
    )

    def alternatives_row(key, scenario):
        return (
            *(detection_cell(scopes[(*key, scenario)], prefix) for prefix in prefixes),
            detection_cell(scopes[(*all_scope(key), scenario)], "rank_threshold"),
        )

    bias = table(alt_heads, [(*key[:2], *alternatives_row(key, "bias")) for key in sample])
    illustration = ("0", "ar_gaussian", "native_flags", "10")
    details = table(
        ("Альтернатива", *alt_heads[2:]),
        [
            (scenario, *alternatives_row(illustration, scenario))
            for scenario in cfg["alternatives"]
            if scenario != "bias"
        ],
    )
    example = scopes[(*illustration, "bias")]
    pair_table = table(
        (
            "Правило",
            "Порог",
            "Только NannyML",
            "Только правило",
            "Оба",
            "Ни одно",
            "Оба после",
            "Раньше",
            "Вместе",
            "Позже",
        ),
        [
            (
                label,
                "достижим" if row[f"{method}_decision_status"] == "reachable" else "отказ",
                *pairing_cell(row, method),
            )
            for label, row, method in (
                ("flags-only = порог", example, "rank_threshold"),
                ("all-ticks = его порог", scopes[(*all_scope(illustration), "bias")], "rank_threshold"),
                ("BS flags-only", example, "bates_simes"),
                ("Wilks flags-only", example, "wilks"),
            )
        ],
    )
    all_ticks = scopes["0", "iid_gaussian", "all_chunks", "1", "null"]
    flags_only = scopes["0", "iid_gaussian", "native_flags", "1", "null"]
    ordinary_grid = {(row["m"], row["K"]): row for row in summary["grid"]}

    def label(size, fleet):
        row = ordinary_grid[size, fleet]
        choices = [
            label for method, label in ((RANK, "rank/порог"), ("bates_simes", "BS"), ("wilks", "Wilks")) if row[method]
        ]
        return ", ".join(choices) or "Отказ"

    eligibility = table(
        ("m полных путей", "Пол ранга", *(f"K={fleet} (q={ru(cfg['alpha'] / fleet)})" for fleet in cfg["fleets"])),
        [(size, ru(1 / (size + 1), 7), *(label(size, fleet) for fleet in cfg["fleets"])) for size in cfg["sizes"]],
    )
    diagnostics = {
        (row["law"], row["K"], row["method"]): row
        for row in summary["fixed_bank_descriptive"]
        if row["size"] == max(cfg["sizes"]) or row["method"] == "model_replay"
    }

    def bank_cell(law, fleet, method):
        row = diagnostics[law, fleet, method]
        return (
            f"{span(row['descriptive_EV_min_max'])}; "
            f"{row['statuses'].get('above_fixed_bank_bound', 0)}/{row['bank_cells']}"
        )

    bank = table(
        ("Закон", "Rank K=10", "Rank K=100", "Replay K=10", "Replay K=100"),
        [
            (law, *(bank_cell(law, fleet, method) for method in (RANK, "model_replay") for fleet in (10, 100)))
            for law in sorted(cfg["laws"])
        ],
    )
    panel = table(
        ("Изменено", "Здоровых", "Верх: V / обнаружено", "Rank = порог: V / обнаружено"),
        [
            (
                row["changed"],
                row["healthy_addresses"],
                *(
                    f"{ru(row[f'{prefix}_mean_false_addresses'])} / "
                    f"{ru(row[f'{prefix}_native_or_significant_detection_rate']) if row[f'{prefix}_native_or_significant_detection_rate'] else '—'}"
                    for prefix in (NATIVE[0], "rank_threshold")
                ),
            )
            for row in panels
            if (row["cohort"], row["K"], row["scope"]) == ("0", "10", "native_flags")
        ],
    )
    times = summary["runtime"]
    api = times["full_api_combined"]["cells"]
    costs = times["batch_kernel_combined"]
    runtime_table = table(
        ("Граница замера", "Нагрузка", "Секунды"),
        [
            (
                "Полный API Evidently + NannyML",
                "6 путей × 4 окна/ячейка; import + setup + score; без времени граничных фикстур",
                span([row["total_seconds"] for row in api]),
            ),
            (
                "Только фаза score в том же API (обе библиотеки)",
                "Те же 6 путей; часть окон недоступна",
                span([row["score_seconds"] for row in api]),
            ),
            ("Числовое ядро на тех же 6 путях parity", "Известна точность, нет парного таймера", "не измерено"),
            (
                "Прогретый smoke: генерация + расчёт двух скоров",
                "256 синтетических путей на запуск",
                span([row["hot_seconds"] for row in times["warm_kernel_smoke_combined"]]),
            ),
            (
                "Пакетное ядро: генерация и скоринг bank + replay",
                "31 984 прямых + 65 520 модельных путей/ячейка",
                span([row["bank_and_model_kernel_seconds"] for row in costs]),
            ),
            (
                "Пакетное ядро: генерация и скоринг audit + альтернатив",
                "40 000 + 5 × 1 000 путей/ячейка",
                span([row["audit_and_alternative_kernel_seconds"] for row in costs]),
            ),
            (
                "Исторический замер: NannyML отдельно / раздельное время аннотатора и порога",
                "Нет раздельных таймеров старого прогона",
                "не измерено в исходном E147",
            ),
        ],
    )
    return f"""# E147 — что даёт калибровка неизменного MAE NannyML

**Вывод.** fleetcal распределяет бюджет ложных тревог по парку и для неизменного скора выражает редкость его максимума относительно явно заданных штатных периодов. В основной политике он отбирает верхние нативные флаги: может подавить ранний флаг или выпустить тревогу позже, но не создать флаг в новом окне. Эквивалентный строгий порог на том же банке воспроизводит **все** выпуски и их время: выигрыша в обнаружении при этом же риске нет. Нативный флаг и фильтр не выравнивались по фактическому риску; их сравнение показывает управление нагрузкой, а не превосходство при равном уровне. Это результат синтетики, не полевой допуск.

## Что именно выровнено

- NannyML 0.13.1, MAE по фактическим ошибкам; в каждой паре один и тот же score fit (2048 синтетических наблюдений: 85 полных и одно частичное окно), настройки и MAE. Окна по 24 такта, H=96 (четыре окна), K=1/10/100, номинал E[V]=0,05 ложного адреса на парк за H. Сохранённые данные API подтверждают двухстороннюю семантику; основной расчёт использовал числовое ядро с расхождением скоров не выше {summary["max_parity_error"]:.3g} в parity-фикстурах обеих библиотек, не полный API на каждом пути.
- **Нативный верх** — объявленная политика ухудшения `MAE > upper`. **Фактический alert API** — `MAE > upper` или `MAE < lower`; равенство не флаг. Их сохранённые outcomes сравниваются отдельно. Обе политики знают нативную опору, но не получают дополнительный банк полных периодов и не калибруются по K. Сравнение выровнено по скору и запросам, **не** по объёму истории нативного и калиброванного правил.
- **Основной fleetcal `native_flags`** оценивает только моменты верхних флагов; полный штатный период без флагов входит в банк с максимумом −∞ (отсутствие наблюдений не эквивалентно отсутствию флага). **`all_chunks`** может выпустить тревогу без верхнего флага, это другая политика, не улучшение исходного детектора. Пример на том же `iid_gaussian`, когорте 0, bank=0, m=1999, K=1: на нуле {flags_only["rank_threshold_count"]} выпусков flags-only против {all_ticks["rank_threshold_count"]} all-ticks из {all_ticks["n_shared_queries"]} тех же запросов.
- **Сильная база** — тот же фильтр допустимых окон и сравнение строго `score > c`, где `c` — соответствующая порядковая статистика максимумов **того же банка**. Для ранга `(1 + #{{M_bank ≥ S}})/(m+1)` совпадения считаются консервативно; сравнение `p ≤ q` тождественно этому порогу, в том числе при совпадениях и отказе. Нарастающий минимум рангов соответствует максимуму допустимого скора к текущему времени; последовательный просмотр ограничен H.

[Выровненные outcomes CSV (gzip)](aligned.csv.gz) содержит оба способа выпуска, все законы, когорты, размеры, банки, K и сценарии; одинаковые поля rank/порога сведены в одну колонку на метрику. Ключ: закон, когорта, детектор, scope, m, bank, K, сценарий, плюс H, окно, версия и SHA-256 score fit. Нативный ключ не содержит банка (`bank=-1, m=0, scope=native` во входе); одна и та же строка проецируется на соответствующие сравнения, не образуя повторов. Из сохранённых MAE-записей без генерации или API проверены совпадения на {summary["rank_threshold_look_decisions_checked"]:,} позициях просмотра и тождество первых выпусков на {summary["rank_threshold_first_crossings_checked"]:,} запросах с учётом повторного использования путей ({summary["rank_threshold_outcome_groups"]:,} групп); это **число проверенных решений**, не статистический n.

## Риск и обнаружение на одних и тех же ячейках

Срез для чтения: bank=0, m=1999, K=10, **все** законы и когорты; нет отбора по риску или обнаружению. Нуль: в ячейке «ложные адреса из 40 000 независимых нулевых путей одного адреса; оценка K×частота [две отдельные односторонние границы 95%]; статус относительно 0,05». `K×частота` — ожидаемое число ложных адресов в гомогенном парке за H, не вероятность хотя бы одной тревоги. «В пределах» означает верхнюю границу ≤0,05, «выше» — нижнюю >0,05, иначе «не ясно». Для нативного правила это сопоставление с целью, а не проверка его собственного заявленного уровня.

{risk}

В этом срезе flags-only дал меньше ложных адресов, чем нативный верх, в {reductions}/{len(sample)} ячеек; в остальных — столько же. При этом в {above_budget}/{len(sample)} ячеек даже нижняя граница для flags-only выше цели. Это снижение числа выпусков, не подтверждение уровня для любого выбранного банка.

Bias, те же ячейки: «первый выпуск до изменения / первый выпуск после изменения / нет выпуска к H». Категории дают ровно 1 000 одних и тех же путей в каждом столбце. Первые два окна закрываются на тактах 24 и 48 (до изменения); следующие — на 72 и 96 (после). Сценарии используют общие базовые пути; ни их, ни повторное применение банков нельзя суммировать как независимые повторы.

{bias}

Остальные сценарии, одна и та же иллюстративная ячейка (AR Gaussian, когорта 0, bank=0, m=1999, K=10; полный срез по остальным ячейкам в CSV):

{details}

**Парное сравнение времени.** «Только», «оба» и «ни одно» относятся к наличию любого выпуска к H (общий знаменатель 1 000). Для времени берём исключительно пути, где **оба** правила впервые выпустили после изменения; «раньше / вместе / позже» относятся к первому выпуску правила относительно нативного верхнего флага на том же пути. Смещение — время правила минус время нативного верхнего флага, в тактах. Если таких путей нет, парная задержка не определена (пусто в CSV), а не равна нулю. Ранний первый выпуск не переклассифицируем как обнаружение после изменения; CSV отдельно показывает оба ранних выпуска и переходы «раньше изменения → после» в обоих направлениях.

{pair_table}

Этот пример — bias в той же ячейке AR Gaussian, когорта 0, bank=0, m=1999, K=10, без выбора по результату. Среди {example["rank_threshold_vs_native_upper_jointly_post_change"]} путей с обоими первыми выпусками после изменения flags-only выпустил на 24 такта позже в {example["rank_threshold_vs_native_upper_difference_plus_one_window"]} случаях, одновременно — в {example["rank_threshold_vs_native_upper_same_time"]}. Совпадение парной медианы с нулём не означает отсутствие задержек или потерь. [CSV](aligned.csv.gz) содержит такие пары для каждой ячейки и сценария, отдельно для обоих scope, BS и Wilks; строгий порог не дублируется, поскольку его решения тождественны rank. Медианы среди обнаружений конкретного метода сохранены для сверки, но не сравниваются между разными подмножествами. В [JSON](summary.json) диапазоны числа пар по ячейкам и число отказов, без объединения путей. Нативные правила и калиброванный выпуск не выровнены по фактической нагрузке; это не сравнение превосходства при равном риске.

## Цена и границы формальной интерпретации

Квоты заданы до просмотра скоров: q=0,05/K. Ниже — достижимость по одному только m и заранее заданным q, δ=0,05; BS — Bates–Simes. `+∞` даёт отказ, не успешно работающую сигнализацию. Даже достижимый порог не обещает, что флаги или превышения встретятся в конкретной выборке.

{eligibility}

При K=100 у обычного ранга первое достижимое m=1999, у BS/Wilks все проверенные m недостижимы. BS/Wilks используют те же пути, окно, область выпуска и банк, но иной порог ради другой гарантии, не ради равного фактического риска. При отказе ноль выпусков и ноль совместных обнаружений — следствие недостижимости, а не сравнимая задержка или успех по уровню. Нативный MAE требует только собственный score fit. Rank/эквивалентный порог сверх него используют m независимых полных синтетических штатных путей из истинного закона в данном опыте; в полевой постановке нужен обоснованный банк сопоставимых измеренных периодов, которых этому аудиту предоставлено **0**. Gaussian model replay вместо этих m использовал B=4095 путей из одной модели, подогнанной по score-fit опоре; B — не число измеренных периодов. Меньшие m — префиксы той же опоры, а не новые независимые банки.

**Маргинальный ранг** при обменности полного будущего нулевого пути с калибровочными обеспечивает P(выпуск)≤q по случайности банка и пути. Для одного уже выбранного банка это не обещание его условного риска. **BS/Wilks** при требуемой i.i.d. опоре и том же будущем нуле ограничивают риск условно для хороших банков; вероятность плохого банка ≤δ при заданной постановке, не «гарантия каждого банка» или всего парка банков без отдельного учёта δ. **Эмпирический аудит E147** даёт локальные односторонние границы на фиксированном банке; они не составляют общий 95%-й сертификат по всем банкам, K, законам и scope. 16 банков в каждой law×cohort применены к одной и той же выборке запросов: 16×40 000 не являются независимым маргинальным аудитом.

Ниже flags-only, диапазон точечных K×частот и число фиксированных bank×cohort с нижней границей выше цели. Это описательные диапазоны, **не объединённые доверительные интервалы**. Rank: m=1999; replay: B=4095, его повторы по колонке m дедуплицированы. Превышения условного обычного ранга не опровергают маргинальную теорему. Gaussian replay на t3/GARCH даёт явное нарушение цели, несмотря на число синтетических путей; корректная размерность сетки не исправляет неверный закон.

{bank}

## Зависимый парк

[Отдельные панели](panels.csv): AR Gaussian, общий фактор ρ=0,3, bank=0, m=1999, по 2 000 **целых панелей** на ячейку. Сравниваются верхний MAE и flags-only (отдельно сохранён all-ticks); двухсторонних панельных outcomes, раннего/позднего разбиения и задержки здесь нет. V — среднее число ложных адресов по здоровым координатам в целых панелях; «обнаружено» — доля изменённых адресов, у которых был выпуск, без заявления независимости адресов. Нормальные границы из файла — только описательные, особенно при редких counts; ноль с нулевой оценочной дисперсией не приёмка. Пример: K=10, когорта 0, flags-only:

{panel}

## Вычислительная цена (только имеющиеся таймеры)

{runtime_table}

Пакетные цифры не разделены по методам, а smoke и полный API имеют разную нагрузку: делить их времена и объявлять ускорение или нулевую надбавку нельзя. В [сводке JSON](summary.json) — исходные измерения по тем же law×cohort и `null` для отсутствующих **исторических** замеров. Время формирования этого отчёта не используется как runtime wrapper.

[Отдельный инженерный замер на готовых MAE](../utility-cost/REPORT.md) измеряет построение банка максимумов и онлайн-цену реальных рангов относительно эквивалентного строгого порога. Это одна фиксированная конфигурация, без пересчёта MAE, JSON-валидации или I/O. Она не восполняет отсутствие раздельного NannyML API-таймера и не даёт относительной стоимости всего NannyML.

## Решение

Польза — управление заранее выделенным бюджетом и интерпретируемая редкость уже вычисленного скора ценой дополнительной истории, фильтрации, возможной задержки, а при недостаточной опоре — отказа. Сильная база с тем же банком и порогом воспроизводит решение. Исходный порядок скоров не меняется: ранговое p-value — монотонное ступенчатое преобразование, которое может дать разным скорам одинаковое p. Это не новый детектор, не выигрыш при равном риске и не сравнение CBPE/DLE или всего продукта NannyML. Выигрыши других **скоров** в E05E не относятся к этой p-value надстройке. Полевой допуск остаётся заблокирован без пригодных независимых штатных периодов и обоснования переносимости; техническая сверка на архиве разработки не аудит. H=96 тактов не проверяет H=720 часов: менять горизонт без новой опоры и проверки нельзя.

[Замороженный отчёт E147](../report/REPORT.md) · [Контекст E05/E147](../../../docs/reports/native-score-comparison.md) · [Фактические команды](COMMANDS.md)
"""


def main():
    if sys.argv[1:] not in ([], ["--verify"]):
        raise SystemExit("usage: utility_report.py [--verify]")
    aligned, panels, summary = collect(HERE / "results")
    files = {
        "aligned.csv.gz": gzip.compress(csv_bytes(aligned), mtime=0),
        "panels.csv": csv_bytes(panels),
        "summary.json": (json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"),
        "REPORT.md": render(aligned, panels, summary).encode("utf-8"),
    }
    output = HERE / "utility-report"
    if sys.argv[1:]:
        for name, content in files.items():
            if (output / name).read_bytes() != content:
                raise SystemExit(f"stored utility output differs: {name}")
        action = "verified"
    else:
        output.mkdir(exist_ok=True)
        for name, content in files.items():
            (output / name).write_bytes(content)
        action = "wrote"
    print(f"{action} {len(files)} files; {len(aligned)} aligned groups; {len(panels)} panel rows")
    print(f"identical rank/threshold decisions at {summary['rank_threshold_look_decisions_checked']} stored looks")


if __name__ == "__main__":
    main()
