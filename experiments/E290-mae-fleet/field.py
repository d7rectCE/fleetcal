"""E290: calendar-time, absolute-error replay on two previously used SCADA panels.

No field labels establish the null. ``reviews`` counts first addresses, not errors.
Only ``strict`` applies 0.05/5: the 2021 archive has insufficient rank resolution.
The shadow rules deliberately use a strict historical maximum, without a guarantee.
"""

import csv
import hashlib
import importlib.util
import json
from math import fsum
from pathlib import Path

import numpy as np

LOADER = Path(__file__).resolve().parents[1] / "E170-monitor-transfer" / "scada_inputs.py"
SITES = {"Kelmarsh": range(1, 6), "Penmanshiel": range(11, 16)}
SCENARIOS = ("original", "all_1.5", "all_2", "first_2")
METHODS = ("native", "shadow_open", "shadow_free", "strict")
HOURS, BLOCKS = 720, 12
DAY, MIN_DAY, MIN_PERIOD = 24, 18, 540
START = 361
DEADLINE = START + 192 - 1


def _series():
    # E170.load_scada compresses the grid to shared facts; use its checked per-file reader instead.
    import pandas as pd

    spec = importlib.util.spec_from_file_location("e290_scada_inputs", LOADER)
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    raw = (source.SOURCE / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    if manifest["split"]["train"] != 2019 or source.PREDICTION != "prediction_healthy_soft_ridge_spline":
        raise ValueError("Expected the fixed 2019 E03 forecast, not the model selected in 2021")
    grid = pd.date_range("2020-01-01", "2023-01-01", inclusive="left", freq="h", tz="UTC")
    for site, turbines in SITES.items():
        for i, turbine in enumerate(turbines):
            name = f"{site}_{turbine:02d}"
            filename = name + ".csv.gz"
            errors, info = source._read(filename, manifest["results_sha256"][filename], grid)
            if np.isinf(errors).any() or np.any(errors < 0):
                raise ValueError(f"{name}: invalid absolute errors")
            # Year is that of the target hour, not the nominal close (+1 h).
            fit, reference, test = (errors[grid.year == year] for year in (2020, 2021, 2022))
            if (fit.size, reference.size, test.size) != (8784, 8760, 8760):
                raise ValueError("Unexpected calendar")
            meta = {
                "address": name,
                "site": site,
                "prediction": source.PREDICTION,
                "source_sha256": info["sha256"],
                "manifest_sha256": hashlib.sha256(raw).hexdigest(),
            }
            yield meta, i == 0, fit[: BLOCKS * HOURS], reference, test


def _blocks(values):
    # No month matching or use of the five trailing days in either 2021 or 2022.
    return values[: BLOCKS * HOURS].reshape(BLOCKS, HOURS)


def _fit(fit, reference):
    daily = []
    for day in fit.reshape(-1, DAY):
        values = day[np.isfinite(day)]
        if values.size >= MIN_DAY:
            daily.append(fsum(values) / values.size)
    if not daily:
        raise ValueError("No eligible day for the 2020 threshold")
    threshold = float(np.mean(daily) + 3 * np.std(daily, ddof=0))
    counts, means = [], []
    for block in _blocks(reference):
        values = block[np.isfinite(block)]
        counts.append(values.size)
        if values.size >= MIN_PERIOD:
            means.append(fsum(values) / values.size)
    return {
        "days2020": len(daily),
        "upper": threshold,
        "bank": len(means),
        "bank95": sum(n >= 684 for n in counts),
        "bank_full": counts.count(HOURS),
        "ref_counts": ";".join(map(str, counts)),
        "ref_max": max(means, default=None),
        "rank_min": 1 / (len(means) + 1) if means else None,
    }


def _replay(block, calibration):
    # Zero encodes no decision. K=5, q=.01: even an all-time record cannot pass
    # a plus-one rank unless B>=99. Do not equate this refusal with good control.
    if calibration["bank"] >= 99:
        raise ValueError("The structural refusal requires a 2021-only bank")
    upper, maximum = calibration["upper"], calibration["ref_max"]
    seen = []
    flag = evidence = flags = eligible_days = 0
    for t in range(DAY, HOURS + 1, DAY):
        day = block[t - DAY : t]
        values = day[np.isfinite(day)]
        seen.extend(values)
        if values.size >= MIN_DAY:
            eligible_days += 1
            if fsum(values) / values.size > upper:
                flags += 1
                flag = flag or t
        # Missing values are final. Future hours count in the denominator even
        # if the historical tape later reveals that some are unavailable.
        if (
            not evidence
            and maximum is not None
            and len(seen) >= MIN_PERIOD
            and fsum(seen) / (len(seen) + HOURS - t) > maximum
        ):
            evidence = t
    decisions = {
        "native": flag,
        "shadow_open": max(flag, evidence) if flag and evidence else 0,
        "shadow_free": evidence,
        "strict": 0,
    }
    audit = {
        "observed": len(seen),
        "eligible_days": eligible_days,
        "flags": flags,
        "first_flag": flag,
        "first_evidence": evidence,
        "mae": fsum(seen) / len(seen) if seen else None,
    }
    return decisions, audit


def _paths(meta, first, test, calibration):
    for period, original in enumerate(_blocks(test), 1):
        start = np.datetime64("2022-01-01T00", "h") + (period - 1) * HOURS
        baseline, base_audit = _replay(original, calibration)
        for scenario in SCENARIOS:
            target = scenario in ("all_1.5", "all_2") or (scenario == "first_2" and first)
            if target:
                block = original.copy()
                block[START - 1 :] *= 1.5 if scenario == "all_1.5" else 2.0
                decisions, audit = _replay(block, calibration)
            else:
                decisions, audit = baseline, base_audit
            for method, t in decisions.items():
                base_t = baseline[method]
                if (t != base_t and (0 < t < START or 0 < base_t < START)) or (base_t and not 0 < t <= base_t):
                    raise AssertionError("Changed pre-onset decision or lost a monotone crossing")
                yield {
                    "site": meta["site"],
                    "address": meta["address"],
                    "period": period,
                    "start_utc": str(start) + ":00:00Z",
                    "end_utc": str(start + HOURS) + ":00:00Z",
                    "scenario": scenario,
                    "method": method,
                    "target": int(target),
                    "bank": calibration["bank"],
                    **audit,
                    "baseline_at": base_t,
                    "issued_at": t,
                    "issued_utc": str(start + t) + ":00:00Z" if t else "",
                }


def _summary(site, scenario, method, rows):
    sample = [r for r in rows if (r["site"], r["scenario"], r["method"]) == (site, scenario, method)]
    if len({(r["address"], r["period"]) for r in sample}) != 60 or len(sample) != 60:
        raise AssertionError("All five addresses in all twelve calendar periods required")
    targets = [r for r in sample if r["target"]]
    if len(targets) != {"original": 0, "first_2": 12, "all_1.5": 60, "all_2": 60}[scenario]:
        raise AssertionError("Wrong number of intervention targets")
    return {
        "site": site,
        "scenario": scenario,
        "method": method,
        "n": len(sample),
        "reviews": sum(r["issued_at"] > 0 for r in sample),
        "targets": len(targets),
        "early": sum(0 < r["issued_at"] < START for r in targets),
        "hit192": sum(START <= r["issued_at"] <= DEADLINE for r in targets),
        "hit_end": sum(START <= r["issued_at"] <= HOURS for r in targets),
        "new192": sum(START <= r["issued_at"] <= DEADLINE and not r["baseline_at"] for r in targets),
        "new_end": sum(START <= r["issued_at"] <= HOURS and not r["baseline_at"] for r in targets),
        "no_alert": sum(not r["issued_at"] for r in targets),
        "other_reviews": sum(not r["target"] and r["issued_at"] > 0 for r in sample),
        "thin_test": sum(r["observed"] < MIN_PERIOD for r in sample),
        "no_bank": sum(not r["bank"] for r in sample),
        "min_bank": min(r["bank"] for r in sample),
        "max_bank": max(r["bank"] for r in sample),
        "missing_hours": sum(HOURS - r["observed"] for r in sample),
    }


def _write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build(root: Path):
    """Write summaries and supporting observations within the caller's result directory."""
    references, paths = [], []
    for meta, first, fit, reference, test in _series():
        calibration = _fit(fit, reference)
        references.append({**meta, **calibration})
        paths.extend(_paths(meta, first, test, calibration))
    summary = [
        _summary(site, scenario, method, paths) for site in SITES for scenario in SCENARIOS for method in METHODS
    ]
    root.mkdir(exist_ok=True, parents=True)
    _write(root / "field_reference.csv", references)
    _write(root / "field_paths.csv", paths)
    _write(root / "field.csv", summary)


def check():
    """Small deterministic boundary cases; no archive access or result writes."""
    fit = np.ones(72)
    fit[:6] = np.nan
    fit[24:31] = np.nan
    ref = np.ones(8760)
    ref[:181] = np.nan
    ref[720:900] = np.nan
    ref[1440:1476] = np.nan
    ref[8640:] = 100.0
    cal = _fit(fit, ref)
    assert (cal["days2020"], cal["upper"], cal["bank"], cal["bank95"], cal["bank_full"]) == (2, 1, 11, 10, 9)
    assert cal["ref_max"] == 1 and not any(_replay(np.ones(720), cal)[0].values())
    shift = np.ones(720)
    shift[360:] = 2.0
    times, _ = _replay(shift, cal)
    assert times == {"native": 384, "shadow_open": 552, "shadow_free": 552, "strict": 0}
    # Exactly 540 observations at 552 h. Neither the denominator nor the release
    # time can depend on missingness after this point.
    shift[:12] = np.nan
    shift[552:] = np.nan
    assert _replay(shift, cal)[0] == times
    shift[12] = np.nan
    assert _replay(shift, cal)[0]["shadow_free"] == 0
    empty = _fit(fit, np.full(8760, np.nan))
    assert _replay(np.full(720, 3.0), empty)[0] == {"native": 24, "shadow_open": 0, "shadow_free": 0, "strict": 0}
    # Missing final hours observed by the current checkpoint reduce the denominator.
    short = np.ones(720)
    short[:120] = np.nan
    short[120:672] = 1.125
    assert _replay(short, cal)[0]["shadow_open"] == 672
    rows = list(_paths({"site": "A", "address": "X"}, False, np.ones(8760), cal))
    assert not any(r["issued_at"] for r in rows if r["scenario"] == "first_2")
