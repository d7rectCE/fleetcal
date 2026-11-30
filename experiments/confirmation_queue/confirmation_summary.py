"""Complete-only E01P summaries; no graphics and no claim of whole-CDF validity."""

import csv
import json
from collections import defaultdict

import confirmation_engine as engine
import numpy as np
from scipy.stats import beta


def cp_bounds(count, n):
    if not 0 <= count <= n or n <= 0:
        raise ValueError("Invalid binomial counts")
    return (
        0.0 if count == 0 else float(beta.ppf(0.025, count, n - count + 1)),
        1.0 if count == n else float(beta.ppf(0.975, count + 1, n - count)),
    )


def wilson(count, n):
    z = 1.959963984540054
    rate = count / n
    center = (rate + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (0.0 if count == 0 else max(0.0, center - half), 1.0 if count == n else min(1.0, center + half))


def decision(kind, count, n):
    low, high = cp_bounds(count, n)
    if kind == "null":
        return "accepted" if high <= 0.005 else ("contradicted" if low > 0.005 else "inconclusive")
    return "accepted" if low >= 0.5 else ("contradicted" if high < 0.5 else "inconclusive")


def event_masks(hits, tau, horizon):
    alarm = hits < horizon
    early = alarm & (hits < tau)
    detected = alarm & (hits >= tau)
    return alarm, early, detected


def summarize_arrays(cfg, arrays, cohort):
    hits, tau = arrays["hits"], arrays["tau"]
    n = len(hits)
    rows, pairs = [], []
    for arm, variant in enumerate(engine.VARIANTS):
        for qi, q in enumerate(engine.LEVELS):
            for di, detector in enumerate(engine.SPECS):
                hit = hits[:, arm, qi, di]
                alarm, early, detected = event_masks(hit, tau, cfg["h"])
                event = alarm if cfg["kind"] == "null" else detected
                count = int(event.sum())
                lo, hi = wilson(count, n)
                cp_low, cp_high = cp_bounds(count, n)
                primary = (
                    cohort == "pooled"
                    and variant == "latent_margin2"
                    and di == 0
                    and q == 0.005
                    and cfg["scale"] in (1.0, 1.5)
                )
                rows.append(
                    {
                        "configuration": engine.canonical(cfg),
                        "cohort": cohort,
                        "variant": variant,
                        "detector": detector.name,
                        "q": q,
                        "kind": cfg["kind"],
                        "n": n,
                        "count": count,
                        "rate": count / n,
                        "wilson_low": lo,
                        "wilson_high": hi,
                        "cp_lower_97_5": cp_low,
                        "cp_upper_97_5": cp_high,
                        "primary": int(primary),
                        "decision": decision(cfg["kind"], count, n) if primary else "descriptive",
                        "alarm_count": int(alarm.sum()),
                        "early_count": int(early.sum()),
                        "detected_count": int(detected.sum()) if cfg["kind"] == "power" else "",
                        "no_alarm_count": int((~alarm).sum()),
                        "not_detected_count": n - count if cfg["kind"] == "power" else "",
                        "median_delay_given_detection": float(np.median(hit[detected] - tau[detected]))
                        if detected.any()
                        else "",
                        "mean_delay_given_detection": float(np.mean(hit[detected] - tau[detected]))
                        if detected.any()
                        else "",
                        "EV_K10_null": 10 * count / n if cfg["kind"] == "null" else "",
                        "EV_K10_CP_upper": 10 * cp_high if cfg["kind"] == "null" else "",
                    }
                )
    for a, b in ((1, 0), (2, 1), (2, 0)):
        for qi, q in enumerate(engine.LEVELS):
            for di, detector in enumerate(engine.SPECS):
                ah = event_masks(hits[:, a, qi, di], tau, cfg["h"])
                bh = event_masks(hits[:, b, qi, di], tau, cfg["h"])
                for event_index, event_name in ((0, "alarm"), (2, "discovery")):
                    if cfg["kind"] == "null" and event_index == 2:
                        continue
                    diff = ah[event_index].astype(float) - bh[event_index].astype(float)
                    half = 1.959963984540054 * diff.std(ddof=1) / np.sqrt(n) if n > 1 else None
                    pairs.append(
                        {
                            "configuration": engine.canonical(cfg),
                            "cohort": cohort,
                            "variant_a": engine.VARIANTS[a],
                            "variant_b": engine.VARIANTS[b],
                            "event": event_name,
                            "detector": detector.name,
                            "q": q,
                            "n": n,
                            "difference": float(diff.mean()),
                            "ci_low_normal": float(diff.mean() - half) if half is not None else "",
                            "ci_high_normal": float(diff.mean() + half) if half is not None else "",
                            "added": int((diff > 0).sum()),
                            "removed": int((diff < 0).sum()),
                        }
                    )
    return rows, pairs


def export(pinned, destination, path_for=None):
    from confirmation_runner import manifest_digest, result_path, valid_result

    path_for = path_for or result_path
    digest = manifest_digest(pinned)
    parts = defaultdict(list)
    for task in pinned["tasks"]:
        path = path_for(task)
        if not path.is_file():
            raise ValueError(f"Incomplete experiment: {path}")
        valid_result(path, task, digest)
        with np.load(path, allow_pickle=False) as data:
            parts[(task["cid"], task["cohort"])].append({k: data[k] for k in ("hits", "tau", "fit_diagnostics")})
    rows, pairs, diagnostics = [], [], []
    configs = {t["cid"]: t["cfg"] for t in pinned["tasks"]}
    for cid, cfg in configs.items():
        for cohort in ("pooled", 0, 1):
            selected = [
                a for (key, c), aa in parts.items() if key == cid and (cohort == "pooled" or c == cohort) for a in aa
            ]
            if not selected:
                continue
            arrays = {k: np.concatenate([a[k] for a in selected]) for k in selected[0]}
            rr, pp = summarize_arrays(cfg, arrays, cohort)
            rows.extend(dict(config=cid, **r) for r in rr)
            pairs.extend(dict(config=cid, **p) for p in pp)
            f = arrays["fit_diagnostics"]
            diagnostics.append(
                {
                    "config": cid,
                    "cohort": cohort,
                    "fields": engine.FIT_FIELDS,
                    "mean": f.mean(axis=0).tolist(),
                    "min": f.min(axis=0).tolist(),
                    "max": f.max(axis=0).tolist(),
                    "repairs": f[:, :, 4].sum(axis=0).astype(int).tolist(),
                    "df_at_lower": (f[:, :, 5] == 2.1).sum(axis=0).tolist(),
                    "df_at_upper": (f[:, :, 5] == 200).sum(axis=0).tolist(),
                }
            )
    destination.mkdir(parents=True, exist_ok=True)
    for name, records in (("summary.csv", rows), ("paired.csv", pairs)):
        with (destination / name).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    (destination / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2), encoding="utf-8")
    primary = [r for r in rows if r["primary"]]
    complete_design = pinned["tasks"] == engine.tasks()
    accepted = complete_design and len(primary) == 4 and all(r["decision"] == "accepted" for r in primary)
    decisions = {
        "complete_registered_design": complete_design,
        "narrow_candidate_supported": accepted,
        "scientific_review": "required",
        "primary_cells": primary,
        "interpretation": "Each family has two one-sided CP97.5 bounds; not simultaneous95 coverage of all four bounds or whole p-CDF validity.",
    }
    (destination / "decisions.json").write_text(json.dumps(decisions, indent=2), encoding="utf-8")
    lines = [
        "# E01P numerical summary",
        "",
        "Scientific review required; numerical decisions do not close stage 1.",
        "Primary event: null first alarm; power FIRST alarm at tau<=t<H. Earlier alarms are not discoveries.",
        "Rates and Wilson intervals are descriptive; acceptance uses one-sided CP97.5 per primary cell.",
        "Each family has joint95 coverage over its two DGP cells; no claim of whole-CDF or universal control.",
        "Paired normal intervals are approximate; zero SE does not prove equivalence. Unequal actual levels prohibit superiority claims.",
        "Conditional delays exclude early alarms and misses; not a stand-alone speed ranking.",
        "",
        "| config | cohort | variant | detector | q | event count/N | rate | CP lower / upper | decision |",
        "|---|---|---|---|---:|---|---:|---|---|",
    ]
    lines += [
        f"| {r['config']} | {r['cohort']} | {r['variant']} | {r['detector']} | {r['q']} | {r['count']}/{r['n']} | {r['rate']:.6g} | {r['cp_lower_97_5']:.6g} / {r['cp_upper_97_5']:.6g} | {r['decision']} |"
        for r in rows
    ]
    (destination / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
