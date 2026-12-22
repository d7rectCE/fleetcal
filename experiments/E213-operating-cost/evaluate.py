"""Frozen chronological inputs and first-release evidence for E213."""

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E210 = HERE.parent / "E210-live-scada"
sys.path.insert(0, str(E210))

import replay
from replay import (
    BUDGET,
    CASES,
    DETECTORS,
    HORIZON,
    SHIFT_AT,
    STRIDE,
    Panel,
    first_utc,
    levels,
    load_scada,
    native_detectors,
    utc,
)

from fleetcal.live import LiveFleet

E170, SITES = replay.E170, replay.SITES
SKIP, PERIODS = 2, 8
FOLLOWUP = 96
DELTAS = {"d0": 0.0, "d05": 0.05, "d10": 0.10}
PRIMARY = "d05"
METHODS = (*DELTAS, "or", "mean", "scheduled")
DEADLINES = {"moderate": 576, "strong": 192}
LABELS = {"d0": "δ=0", "d05": "δ=0,05", "d10": "δ=0,10", "or": "OR", "mean": "Средняя", "scheduled": "План"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_panel(site, previous, manifest):
    dates, errors, names, source = load_scada(site)
    dates_hour = dates.astype("datetime64[h]")
    if np.any(dates != dates_hour) or np.any(np.diff(dates_hour.astype(int)) <= 0):
        raise ValueError(f"{site}: invalid nominal fact clocks")
    years = (dates_hour - np.timedelta64(1, "h")).astype("datetime64[Y]").astype(int) + 1970
    hours = dates_hour.astype(np.int64)
    fit = np.flatnonzero(years == 2020)
    ref = np.flatnonzero(years == 2021)[:HORIZON]
    available = np.flatnonzero(years == 2022)
    prior_facts = SKIP * HORIZON
    selected = available[prior_facts : (SKIP + PERIODS) * HORIZON]
    if (
        len(ref) != HORIZON
        or len(selected) != PERIODS * HORIZON
        or len(names) != 5
        or not fit[-1] < ref[0] <= ref[-1] < available[0] < selected[0]
        or not np.isfinite(errors).all()
    ):
        raise ValueError(f"{site}: unexpected synchronous panel geometry or chronology")

    def span(indices):
        return {"facts": len(indices), "first_fact": utc(hours[indices[0]]), "last_fact": utc(hours[indices[-1]])}

    q40, q70, q85 = np.quantile(errors[fit], (0.4, 0.7, 0.85), axis=0, method="linear")
    moderate, strong = q85 - q70, q85 - q40
    if np.any(moderate <= 0) or np.any(strong <= moderate):
        raise ValueError(f"{site}: amplitudes not positive and ordered")
    reference = (errors[ref] > q85).astype(int)
    addresses = [
        {
            "address": name,
            "q40_pu": float(q40[i]),
            "q70_pu": float(q70[i]),
            "q85_pu": float(q85[i]),
            "moderate_pu": float(moderate[i]),
            "strong_pu": float(strong[i]),
            "fit_rate": float((errors[fit, i] > q85[i]).mean()),
            "reference_ones": int(reference[:, i].sum()),
        }
        for i, name in enumerate(names)
    ]
    reference_meta = span(ref) | {"missing_hours": int(hours[ref[-1]] - hours[ref[0]] + 1 - len(ref))}
    metadata = {"fit": span(fit), "reference": reference_meta, "addresses": addresses, "source": source}
    if any(value != previous[key] for key, value in metadata.items()):
        raise ValueError(f"{site}: frozen E210 inputs changed")
    for i, period in enumerate(previous["periods"]):
        prior_clock = hours[available[i * HORIZON : (i + 1) * HORIZON]]
        if utc(prior_clock[0]) != period["first_fact"] or utc(prior_clock[-1]) != period["close"]:
            raise ValueError(f"{site}: E210 and E213 chronology disagree")
    raw_prefix = "experiments/E03-scada-residuals/results/"
    raw_hashes = {name: info["sha256"] for name, info in source["files"].items()}
    raw_hashes["manifest.json"] = source["manifest_sha256"]
    if any(manifest["inputs"][raw_prefix + name] != digest for name, digest in raw_hashes.items()):
        raise ValueError(f"{site}: E03 digests differ from E210")

    clock = hours[selected].reshape(PERIODS, HORIZON)
    opened = clock[:, 0] - 1
    onsets = opened + SHIFT_AT
    active = clock > onsets[:, None]
    actual = errors[selected].reshape(PERIODS, HORIZON, len(names))
    losses = {
        case: (actual + active[:, :, None] * shift > q85).astype(int)
        for case, shift in zip(CASES, (0.0, moderate, strong), strict=True)
    }
    if np.any(losses["original"] > losses["moderate"]) or np.any(losses["moderate"] > losses["strong"]):
        raise AssertionError(f"{site}: invalid bit ordering")
    if any(not np.array_equal(bits[~active], losses["original"][~active]) for bits in losses.values()):
        raise AssertionError(f"{site}: a stress changed a pre-onset bit")
    metadata["reference"]["bits_sha256"] = sha256(reference.astype(np.uint8).tobytes())
    metadata["e210_last_fact"] = utc(hours[available[prior_facts - 1]])
    metadata["e213_available_2022_facts"] = len(available)
    metadata["periods"] = [
        {
            "period": i + 1,
            "block_2022": i + SKIP + 1,
            "joint_facts_2022": [prior_facts + i * HORIZON + 1, prior_facts + (i + 1) * HORIZON],
            "open": utc(opened[i]),
            "first_fact": utc(clock[i, 0]),
            "close": utc(clock[i, -1]),
            "onset": utc(onsets[i]),
            "first_affected_fact": utc(clock[i, active[i]][0]),
            "first_affected_tick": int(np.flatnonzero(active[i])[0]) + 1,
            "missing_hours": int(clock[i, -1] - opened[i] - HORIZON),
            "preceding_gap_hours": int(opened[i] - (clock[i - 1, -1] if i else hours[available[prior_facts - 1]])),
            "post_rate": {case: float(bits[i, active[i]].mean()) for case, bits in losses.items()},
        }
        for i in range(PERIODS)
    ]
    return Panel(site, names, reference, clock, losses, metadata)


def previous_inputs():
    status = json.loads((E210 / "results/status.json").read_bytes())
    payload = (E210 / "results/input.json").read_bytes()
    if status["state"] != "complete" or sha256(payload) != status["outputs"]["results/input.json"]:
        raise ValueError("The archived E210 input is missing or changed")
    metadata = json.loads(payload)
    if any(len(site["periods"]) != SKIP for site in metadata.values()):
        raise ValueError("Unexpected E210 block count")
    return metadata, status


def make_monitors(names, reference, periods, horizon, stride):
    refs = dict(zip(names, reference.T.tolist(), strict=True))
    return {
        method: LiveFleet(
            refs,
            detectors=DETECTORS,
            periods=periods,
            horizon=horizon,
            stride=stride,
            followup=FOLLOWUP,
            delta=delta,
            fleet_budget=BUDGET,
            fdr=BUDGET,
            mode="flags",
            decision="risk",
        )
        for method, delta in DELTAS.items()
    }


def deadline_metrics(delay, deadline):
    if delay is None:
        return "none", deadline + 1
    if delay <= 0:
        return "early", deadline + 1
    if delay > deadline:
        return "late", deadline + 1
    return "timely", delay


def replay_case(panel, case, evidence=None, stride=STRIDE):
    bits = panel.losses[case]
    periods, horizon, k = bits.shape
    monitors = make_monitors(panel.names, panel.reference, periods, horizon, stride)
    paths = []
    boundaries_seen = set()
    mean_total = 0
    for period, (data, original, clock) in enumerate(zip(bits, panel.losses["original"], panel.hours, strict=True), 1):
        onset = clock[0] - 1 + SHIFT_AT
        native = [native_detectors() for _ in panel.names]
        flag_ticks = [[] for _ in panel.names]
        first = [dict.fromkeys(METHODS) for _ in panel.names]
        previous = {m: model.cumulative_alerts for m, model in monitors.items()} | {"mean": mean_total}
        quota = {m: model.level for m, model in monitors.items()} | {"mean": levels(k, periods, mean_total)}
        for method, level in quota.items():
            ideal = levels(k, periods, previous[method])
            if not math.nextafter(ideal, 0.0) <= level <= ideal:
                raise AssertionError(
                    f"Unexpected quota on {panel.site}, {case}, {period}, {method}: {level} vs {ideal}"
                )

        for tick, (losses, stamp) in enumerate(zip(data.tolist(), clock, strict=True), 1):
            for i, (address, loss) in enumerate(zip(panel.names, losses, strict=True)):
                for detector in native[i].values():
                    detector.update(loss)
                flags = tuple(d for d, obj in native[i].items() if obj.drift_detected)
                if flags:
                    flag_ticks[i].append(tick)
                    first[i]["or"] = flag_ticks[i][0]
                last = flag_ticks[i][-1] if flag_ticks[i] else None
                age = tick - last if last is not None else None
                eligible = age is not None and age <= FOLLOWUP
                if age in (0, FOLLOWUP, FOLLOWUP + 1):
                    boundaries_seen.add(age)
                ordered_p = []
                for method, model in monitors.items():
                    row = model.update(address, loss, period=period, tick=tick)
                    ordered_p.append(row.p_value)
                    if (row.flags, row.last_flag, row.eligible, row.level) != (flags, last, eligible, quota[method]):
                        raise AssertionError("Unexpected River flags, allowance or frozen quota")
                    if not 0 < row.p_value <= row.fleet_p_value <= 1 or (eligible and row.start > last):
                        raise AssertionError("Invalid p-value or flag witness")
                    expected_release = eligible and first[i][method] is None and row.p_value <= quota[method]
                    if row.alert != expected_release:
                        raise AssertionError("First release differs from allowance and quota")
                    if row.alert:
                        first[i][method] = tick
                    if row.first_alert != first[i][method]:
                        raise AssertionError("Inconsistent first release ledger")
                    if evidence is not None and eligible:
                        evidence.append(
                            {
                                "site": panel.site,
                                "case": case,
                                "period": period,
                                "address": address,
                                "method": method,
                                "tick": tick,
                                "fact_utc": utc(stamp),
                                "loss": loss,
                                "flags": "|".join(flags),
                                "last_flag": last,
                                "window_start": row.start,
                                "reference_rate": row.reference_mean,
                                "window_rate": row.window_mean,
                                "p_value": row.p_value,
                                "fleet_p_value": row.fleet_p_value,
                                "level": row.level,
                                "release": row.alert,
                                "first_tick": row.first_alert,
                            }
                        )
                if ordered_p != sorted(ordered_p):
                    raise AssertionError("Increasing allowance decreased the p-value on the same path")

        for i, address in enumerate(panel.names):
            ref_rate = float(panel.reference[:, i].mean())
            path_rate = float(data[:, i].mean())
            mean_p = math.exp(-2 * max(0.0, path_rate - ref_rate) ** 2 / (1 / len(panel.reference) + 1 / horizon))
            first[i]["mean"] = horizon if mean_p <= quota["mean"] else None
            first[i]["scheduled"] = horizon
            for method, tick in first[i].items():
                delay = int(clock[tick - 1] - onset) if tick is not None else None
                penalty, category, extra = None, None, None
                if case in DEADLINES:
                    category, penalty = deadline_metrics(delay, DEADLINES[case])
                    cost_window = (clock > onset) & (clock <= onset + penalty)
                    extra = int((data[cost_window, i] - original[cost_window, i]).sum())
                paths.append(
                    {
                        "site": panel.site,
                        "case": case,
                        "period": period,
                        "address": address,
                        "method": method,
                        "first_tick": tick,
                        "first_fact_utc": first_utc(clock, tick),
                        "delay_hours": delay,
                        "category": category,
                        "penalized_hours": penalty,
                        "extra_misses": extra,
                        "native_or_flags": len(flag_ticks[i]),
                        "first_or_flag_tick": first[i]["or"],
                        "previous_releases": previous.get(method),
                        "level": quota.get(method),
                        "mean_p": mean_p if method == "mean" else None,
                        "reference_rate": ref_rate,
                        "path_rate": path_rate,
                    }
                )
        mean_total += sum(row["mean"] is not None for row in first)
        for method, model in monitors.items():
            if model.complete != (period == periods) or model.cumulative_alerts != previous[method] + sum(
                row[method] is not None for row in first
            ):
                raise AssertionError("Unexpected period closure or release count")
    return paths, boundaries_seen
