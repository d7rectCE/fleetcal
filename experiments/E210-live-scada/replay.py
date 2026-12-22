"""Replay fixed SCADA families and keep decisions and flag-time evidence."""

import math
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
from river import drift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E170 = HERE.parent / "E170-monitor-transfer"
sys.path[:0] = [str(ROOT), str(E170)]

from scada_inputs import load_scada

from fleetcal.live import LiveFleet

SITES = ("Kelmarsh", "Penmanshiel")
CASES = ("original", "moderate", "strong")
DETECTORS = ("adwin", "ddm", "ph")
RAW = (*DETECTORS, "or")
LIVE = ("flags+0", "flags+96", "standalone")
MATCHED = ("gate+0", "gate+96", "gate+96/window")
METHODS = (*RAW, *LIVE, "mean", "scheduled")
HORIZON, PERIODS, STRIDE = 720, 2, 24
DEADLINES = (192, 576)
SHIFT_AT = 144
BUDGET = 0.05


@dataclass(frozen=True)
class Panel:
    site: str
    names: list[str]
    reference: np.ndarray
    hours: np.ndarray
    losses: dict[str, np.ndarray]
    metadata: dict


def utc(hour):
    return str(np.datetime64(int(hour), "h")) + ":00:00Z"


def load_panel(site):
    dates, errors, names, source = load_scada(site)
    if np.any(np.diff(dates) <= np.timedelta64(0, "s")) or np.any(dates != dates.astype("datetime64[h]")):
        raise ValueError(f"{site}: fact times must be increasing UTC hours")
    # Shift nominal fact times back to the year of the target hour.
    years = (dates - np.timedelta64(1, "h")).astype("datetime64[Y]").astype(int) + 1970
    hours = dates.astype("datetime64[h]").astype(np.int64)
    fit = years == 2020
    ref = np.flatnonzero(years == 2021)[:HORIZON]
    eval_ = np.flatnonzero(years == 2022)[: PERIODS * HORIZON]
    if len(ref) != HORIZON or len(eval_) != PERIODS * HORIZON or not np.isfinite(errors).all():
        raise ValueError(f"{site}: insufficient synchronous finite data")
    if errors.shape != (len(dates), 5) or not np.flatnonzero(fit)[-1] < ref[0] <= ref[-1] < eval_[0]:
        raise ValueError(f"{site}: unexpected panel geometry or chronology")

    q40, q70, q85 = np.quantile(errors[fit], (0.4, 0.7, 0.85), axis=0, method="linear")
    shifts = np.stack((np.zeros(len(names)), q85 - q70, q85 - q40))
    if np.any(shifts[1] <= 0) or np.any(shifts[2] <= shifts[1]):
        raise ValueError(f"{site}: amplitudes not positive and ordered")

    clock = hours[eval_].reshape(PERIODS, HORIZON)
    opened = clock[:, 0] - 1
    onsets = opened + SHIFT_AT
    active = clock > onsets[:, None]
    actual = errors[eval_].reshape(PERIODS, HORIZON, len(names))
    reference = (errors[ref] > q85).astype(int)
    datasets = {
        case: (actual + active[:, :, None] * shift > q85).astype(int) for case, shift in zip(CASES, shifts, strict=True)
    }
    original = datasets["original"]
    for data in datasets.values():
        if not np.array_equal(data[~active], original[~active]) or np.any(data < original):
            raise AssertionError("Invalid pairing or causal intervention")
    if np.any(datasets["moderate"] > datasets["strong"]):
        raise AssertionError("Invalid ordering of intervened bits")

    meta = {
        "source": source,
        "fit": {
            "facts": int(fit.sum()),
            "first_fact": utc(hours[fit][0]),
            "last_fact": utc(hours[fit][-1]),
        },
        "reference": {
            "facts": len(ref),
            "first_fact": utc(hours[ref][0]),
            "last_fact": utc(hours[ref][-1]),
            "missing_hours": int(hours[ref[-1]] - hours[ref[0]] + 1 - len(ref)),
        },
        "addresses": [
            {
                "address": name,
                "q40_pu": float(q40[i]),
                "q70_pu": float(q70[i]),
                "q85_pu": float(q85[i]),
                "moderate_pu": float(shifts[1, i]),
                "strong_pu": float(shifts[2, i]),
                "fit_rate": float((errors[fit, i] > q85[i]).mean()),
                "reference_ones": int(reference[:, i].sum()),
            }
            for i, name in enumerate(names)
        ],
        "periods": [
            {
                "period": i + 1,
                "open": utc(opened[i]),
                "first_fact": utc(clock[i, 0]),
                "close": utc(clock[i, -1]),
                "onset": utc(onsets[i]),
                "first_affected_fact": utc(clock[i, active[i]][0]),
                "first_affected_tick": int(np.flatnonzero(active[i])[0]) + 1,
                "facts": HORIZON,
                "missing_hours": int(clock[i, -1] - opened[i] - HORIZON),
                "successor_gap_hours": int(opened[i + 1] - clock[i, -1]) if i + 1 < PERIODS else None,
                "post_rate": {case: float(data[i, active[i]].mean()) for case, data in datasets.items()},
            }
            for i in range(PERIODS)
        ],
    }
    return Panel(site, names, reference, clock, datasets, meta)


def live_monitors(names, reference, periods, horizon, stride):
    refs = dict(zip(names, reference.T.tolist(), strict=True))
    settings = {
        "detectors": DETECTORS,
        "periods": periods,
        "horizon": horizon,
        "stride": stride,
        "fleet_budget": BUDGET,
        "fdr": BUDGET,
    }
    return {
        "flags+0": LiveFleet(refs, mode="flags", followup=0, **settings),
        "flags+96": LiveFleet(refs, mode="flags", followup=96, **settings),
        "standalone": LiveFleet(refs, mode="standalone", **settings),
    }


def levels(k, periods, previous_alerts):
    h = sum(Fraction(1, j) for j in range(1, 2 + k * (periods - 1)))
    budget = Fraction(BUDGET)
    level = min(budget / k, budget * (1 + previous_alerts) / (k * periods * h))
    numeric = float(level)
    return math.nextafter(numeric, 0.0) if numeric > level else numeric


def first_utc(clock, tick):
    return None if tick is None else utc(clock[tick - 1])


def native_detectors():
    return {
        "adwin": drift.ADWIN(),
        "ddm": drift.binary.DDM(),
        "ph": drift.PageHinkley(mode="up", threshold=8, delta=0.01),
    }


def save_evidence(events, site, case, fact, readings):
    for method, reading in readings.items():
        if not reading.flags and not reading.alert:
            continue
        # A combined row preserves simultaneous flags and their one shared p.
        events.append(
            {
                "site": site,
                "case": case,
                "period": reading.period,
                "address": reading.address,
                "tick": reading.tick,
                "fact_utc": utc(fact),
                "method": method,
                "loss": reading.loss,
                "flags": "|".join(reading.flags),
                "last_flag": reading.last_flag,
                "start": reading.start,
                "reference_mean": reading.reference_mean,
                "window_mean": reading.window_mean,
                "p_value": reading.p_value,
                "fleet_p_value": reading.fleet_p_value,
                "level": reading.level,
                "eligible": reading.eligible,
                "alert": reading.alert,
                "first_alert": reading.first_alert,
            }
        )


def replay_case(panel, case, events):
    bits = panel.losses[case]
    k = len(panel.names)
    periods, horizon, _ = bits.shape
    monitors = live_monitors(panel.names, panel.reference, periods, horizon, STRIDE)
    paths = []
    mean_total = 0
    for period, (data, clock) in enumerate(zip(bits, panel.hours, strict=True), start=1):
        onset = clock[0] - 1 + SHIFT_AT
        native = [native_detectors() for _ in panel.names]
        flags = [{key: [] for key in RAW} for _ in panel.names]
        first = [dict.fromkeys((*METHODS, *MATCHED)) for _ in panel.names]
        previous = {m: model.cumulative_alerts for m, model in monitors.items()}
        quota = {m: model.level for m, model in monitors.items()}
        for method, actual in quota.items():
            ideal = levels(k, periods, previous[method])
            if not math.nextafter(ideal, 0.0) <= actual <= ideal:
                raise AssertionError(f"Incorrect frozen quota: {actual} vs {ideal}")
        for tick, (losses, stamp) in enumerate(zip(data.tolist(), clock, strict=True), start=1):
            for i, (address, loss) in enumerate(zip(panel.names, losses, strict=True)):
                for detector in native[i].values():
                    detector.update(loss)
                names = tuple(d for d, obj in native[i].items() if obj.drift_detected)
                raw = (*names, "or") if names else ()
                for detector in raw:
                    flags[i][detector].append(tick)
                    if first[i][detector] is None:
                        first[i][detector] = tick

                readings = {m: model.update(address, loss, period=period, tick=tick) for m, model in monitors.items()}
                check_readings(readings, names, flags[i]["or"], quota)
                for method, reading in readings.items():
                    if reading.alert:
                        if first[i][method] is not None or reading.first_alert != tick:
                            raise AssertionError("More than one release or inconsistent first tick")
                        first[i][method] = tick
                    if reading.first_alert != first[i][method]:
                        raise AssertionError("Inconsistent persistent release tick")

                standalone = readings["standalone"]
                immediate = readings["flags+0"]
                follow = readings["flags+96"]
                matched = (
                    immediate.eligible and standalone.p_value <= standalone.level,
                    follow.eligible and standalone.p_value <= standalone.level,
                    follow.eligible and follow.p_value <= standalone.level,
                )
                for method, crossed in zip(MATCHED, matched, strict=True):
                    if crossed and first[i][method] is None:
                        first[i][method] = tick
                save_evidence(events, panel.site, case, stamp, readings)

        mean_level = levels(k, periods, mean_total)
        for i, address in enumerate(panel.names):
            ref_rate = float(panel.reference[:, i].mean())
            full_rate = float(data[:, i].mean())
            difference = max(0.0, full_rate - ref_rate)
            mean_p = math.exp(-2 * difference**2 / (1 / len(panel.reference) + 1 / horizon))
            first[i]["mean"] = horizon if mean_p <= mean_level else None
            first[i]["scheduled"] = horizon
            for method, first_tick in first[i].items():
                delay = int(clock[first_tick - 1] - onset) if first_tick is not None else None
                raw_method = method if method in RAW else "or"
                raw_ticks = flags[i][raw_method]
                paths.append(
                    {
                        "site": panel.site,
                        "case": case,
                        "period": period,
                        "address": address,
                        "method": method,
                        "first_tick": first_tick,
                        "first_fact_utc": first_utc(clock, first_tick),
                        "delay_hours": delay,
                        "flags_total": len(raw_ticks) if method in RAW else None,
                        "first_flag_tick": raw_ticks[0] if method not in ("mean", "scheduled") and raw_ticks else None,
                        "first_post_flag_tick": next((t for t in raw_ticks if clock[t - 1] > onset), None)
                        if method not in ("mean", "scheduled")
                        else None,
                        "flags_before_onset": sum(clock[t - 1] <= onset for t in raw_ticks) if method in RAW else None,
                        "level": quota.get(method, quota["standalone"] if method in MATCHED else None)
                        if method != "mean"
                        else mean_level,
                        "mean_p": mean_p if method == "mean" else None,
                        "reference_rate": ref_rate,
                        "period_rate": full_rate,
                    }
                )
        mean_total += sum(row["mean"] is not None for row in first)
        for method, monitor in monitors.items():
            if monitor.cumulative_alerts != previous[method] + sum(row[method] is not None for row in first):
                raise AssertionError("Inconsistent cumulative grants")
            if monitor.complete != (period == periods):
                raise AssertionError("Completion before or after period boundary")
    return paths


def check_readings(readings, names, flag_ticks, quota):
    now = readings["standalone"]
    last = flag_ticks[-1] if flag_ticks else None
    active = last is not None and now.tick - last <= 96
    for method, reading in readings.items():
        if reading.flags != names or reading.last_flag != last or reading.level != quota[method]:
            raise AssertionError("River flags, last flag or quota disagree")
        if not 0 < reading.p_value <= reading.fleet_p_value <= 1:
            raise AssertionError("Invalid p-value")
    immediate = readings["flags+0"]
    follow = readings["flags+96"]
    if immediate.eligible != bool(names) or follow.eligible != active or not now.eligible:
        raise AssertionError("Eligibility does not match flag history")
    if now.p_value != immediate.p_value or (names or not active) and now.p_value != follow.p_value:
        raise AssertionError("Inconsistent p-value across identical start grids")
    if active and (follow.start > last or follow.p_value < now.p_value):
        raise AssertionError("A follow-up witness must include the last flag")
