"""Build chronological hourly caps and replay them against the frozen E26 journals."""

import sys
from pathlib import Path
from time import perf_counter

import numpy as np
from evidence import group_paths, log_paths, release
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E27-segmented-month"))
from segmented_replay import HORIZON, MISSING, NANO_HOUR, calendar, gate, panel

BUDGET = 0.05
POLICIES = ("constant_05", "conditional_05", "conditional_15")


def status_matrix(values, threshold):
    seen = np.isfinite(values)
    hits = seen & (np.abs(values) > threshold)
    prior = np.full(hits.shape, 2, dtype=np.int8)
    prior[:, 1:] = np.where(seen[:, :-1], hits[:, :-1], 2)
    return hits, prior, seen


def fit_caps(hits, prior, phase, admit):
    constant = np.ones(hits.shape[-1])
    conditional = np.ones((4, 3, hits.shape[-1]))
    for k in range(hits.shape[-1]):
        y = hits[:, :, k]
        allowed = admit[:, :, k]
        if allowed.sum() >= 100:
            constant[k] = y[allowed].mean()
        for j in range(4):
            for state in range(3):
                mask = allowed & (phase == j) & (prior[:, :, k] == state)
                if mask.sum() >= 100:
                    conditional[j, state, k] = y[mask].mean()
    return constant, conditional


def predict(base, conditional, phase, prior):
    state_caps = conditional[phase[..., None], prior, np.arange(prior.shape[-1])]
    return {
        "constant_05": np.broadcast_to(np.clip(base + 0.05, 0.01, 1), prior.shape).copy(),
        "conditional_05": np.clip(state_caps + 0.05, 0.01, 1),
        "conditional_15": np.clip(state_caps + 0.15, 0.01, 1),
    }


def check_cells(farm, policy, members, starts, hits, limits, phase, prior, available):
    for year in sorted(set(starts.year)):
        year_mask = (starts.year == year)[:, None]
        for k, member in enumerate(members):
            for j in range(4):
                for state in range(3):
                    mask = year_mask & available[:, :, k] & (phase == j) & (prior[:, :, k] == state)
                    n = int(mask.sum())
                    if n:
                        yield {
                            "farm": farm,
                            "policy": policy,
                            "year": year,
                            "member": member,
                            "phase": j,
                            "prior": state,
                            "hours": n,
                            "hits": int(hits[:, :, k][mask].sum()),
                            "mean_cap": float(limits[:, :, k][mask].mean()),
                        }


def selected_rows(
    farm, policy, starts, members, log_local, admitted, proxy, opening, ending, carry, *, calibration_budget=0.0
):
    clock = starts.asi8[:, None] + np.arange(1, HORIZON + 1) * NANO_HOUR
    vicinity = (opening[:, None] != MISSING) & (clock[..., None] >= opening[:, None] - 24 * NANO_HOUR)
    vicinity &= clock[..., None] < ending[:, None]
    local = np.where(admitted, log_local, -np.inf)
    group_admitted = admitted.any(axis=2)
    group = np.where(group_admitted, group_paths(log_local), -np.inf)
    scopes = [("park", "park", None, group, group_admitted, (0.05, 0.10, 0.20))]
    scopes += [
        ("model", str(member), k, local[:, :, k], admitted[:, :, k], (BUDGET, BUDGET / len(members)))
        for k, member in enumerate(members)
    ]
    clean_start = ~carry.any(axis=1)
    for scope, unit, index, paths, ready, levels in scopes:
        risk = calibration_budget if index is None else calibration_budget / len(members)
        events = ((opening != MISSING).any(axis=1) & clean_start) if index is None else (opening[:, index] != MISSING)
        near = vicinity if index is None else vicinity[..., index]
        opportunity = (near & admitted).any(axis=(1, 2)) & clean_start if index is None else (near & ready).any(axis=1)
        for level in levels:
            if level <= risk:
                first = np.zeros(len(paths), dtype=int)
                log_peak = np.maximum(paths.max(axis=1), 0.0)
            else:
                first, log_peak = release(paths, level - risk)
            for i, hour in enumerate(first):
                selected = -1
                if hour:
                    selected = int(local[i, hour - 1].argmax()) if index is None else index
                timely = bool(hour and events[i] and vicinity[i, hour - 1, selected])
                delay = (clock[i, hour - 1] - opening[i, selected]) / NANO_HOUR if timely else None
                yield {
                    "farm": farm,
                    "policy": policy,
                    "scope": scope,
                    "unit": unit,
                    "period": starts[i].isoformat(),
                    "level": level,
                    "log_peak": log_peak[i],
                    "diagnostic_tail": min(1.0, risk + np.exp(-min(log_peak[i], 700))) if ready[i].any() else None,
                    "available": bool(level > risk and ready[i].any()),
                    "hour": int(hour),
                    "selected": members[selected] if hour else None,
                    "proxy_null": bool(proxy[i].all() if index is None else proxy[i, index]),
                    "flag_on_proxy_member": bool(hour and proxy[i, selected]),
                    "event": bool(events[i]),
                    "opportunity": bool(opportunity[i]),
                    "timely": timely,
                    "delay_hours": delay,
                }


def run_farm(farm, spec, smoke):
    grid = calendar(smoke)
    hours, starts, indices, split = grid
    started = perf_counter()
    members, values, past_stops, test_stops, opening, ending, carry = panel(farm, spec, grid, smoke)
    loaded = perf_counter() - started
    # Months in the first two archived years provide the only fitted data.
    fitting = starts.year < 2022
    fit_values, floor = values[fitting], 0.01
    observed = np.isfinite(fit_values) & ~past_stops[: fitting.sum()]
    threshold = np.nanquantile(np.where(observed, np.abs(fit_values), np.nan), 0.90, axis=(0, 1))
    if not np.isfinite(threshold).all():
        raise ValueError(f"{farm}: no fixed threshold for all turbines")
    hits, prior, seen = status_matrix(values, threshold)
    phase = ((hours[indices] // NANO_HOUR) % 24) // 6
    base, conditional = fit_caps(hits[fitting], prior[fitting], phase[fitting], observed)
    limits = predict(base, conditional, phase, prior)
    proxy = (seen[split:].mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    ready = np.isfinite(gate(values[split:], "local10"))
    stationary_proxy = seen & ~np.concatenate((past_stops, test_stops), axis=0)
    output, checks, timing = [], [], {}
    for policy, cap in limits.items():
        began = perf_counter()
        log_local = log_paths(hits[split:], cap[split:])
        output.extend(
            selected_rows(farm, policy, starts[split:], members, log_local, ready, proxy, opening, ending, carry)
        )
        timing[policy] = perf_counter() - began
        checks.extend(
            check_cells(
                farm,
                policy,
                members,
                starts[~fitting],
                hits[~fitting],
                cap[~fitting],
                phase[~fitting],
                prior[~fitting],
                stationary_proxy[~fitting],
            )
        )
    metadata = {
        "farm": farm,
        "thresholds": threshold.tolist(),
        "load_s": loaded,
        "run_s": timing,
        "members": members,
        "floor": floor,
    }
    print(f"{farm}: {len(output)} decisions, {len(checks)} conditional cells", flush=True)
    return output, checks, metadata


def summarize(frame):
    available = frame.available
    proxy = frame.proxy_null & available
    flagged = frame.hour.gt(0)
    groups = frame.assign(proxy_eval=proxy, proxy_flags=proxy & flagged, flags=flagged).groupby(
        ["farm", "policy", "scope", "unit", "level"], as_index=False
    )
    out = groups.agg(
        months=("available", "size"),
        available=("available", "sum"),
        dates_proxy=("proxy_eval", "sum"),
        flags_proxy=("proxy_flags", "sum"),
        flags_total=("flags", "sum"),
        events=("event", "sum"),
        opportunity=("opportunity", "sum"),
        timely=("timely", "sum"),
        median_delay=("delay_hours", "median"),
    )
    k, n = out["flags_proxy"].to_numpy(), out["dates_proxy"].to_numpy()
    out["iid_upper_95_idealized"] = np.where(k == n, np.where(n == 0, np.nan, 1), beta.ppf(0.95, k + 1, n - k))
    return out
