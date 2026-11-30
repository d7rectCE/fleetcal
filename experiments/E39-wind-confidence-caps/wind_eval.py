"""Fit separate score and cap histories, then replay the original wind calendar."""

from time import perf_counter

import numpy as np
import pandas as pd
from confidence_caps import mixture_upper
from evidence import log_paths
from wind import BUDGET, NANO_HOUR, calendar, check_cells, gate, panel, selected_rows, status_matrix, summarize

PARK_DELTA = 0.01


def counts(hits, prior, phase, training):
    members = hits.shape[-1]
    visited = np.empty((4, 3, members), dtype=int)
    exceeded = np.empty_like(visited)
    for j in range(4):
        for state in range(3):
            mask = (training & (phase == j))[..., None] & (prior == state)
            visited[j, state] = mask.sum(axis=(0, 1))
            exceeded[j, state] = (mask & hits).sum(axis=(0, 1))
    return visited, exceeded


def run_farm(farm, spec, smoke):
    grid = calendar(smoke)
    hours, starts, indices, split = grid
    began = perf_counter()
    members, values, past_stops, test_stops, opening, ending, carry = panel(farm, spec, grid, smoke)
    loaded = perf_counter() - began
    began = perf_counter()
    time = hours[indices]
    early = time < pd.Timestamp("2021-01-01", tz="UTC").value
    training = ~early & (time < pd.Timestamp("2022-01-01", tz="UTC").value)
    all_stops = np.concatenate((past_stops, test_stops))
    threshold = np.nanquantile(np.where(early[..., None] & ~all_stops, np.abs(values), np.nan), 0.90, axis=(0, 1))
    if not np.isfinite(threshold).all():
        raise ValueError(f"{farm}: incomplete frozen score threshold")
    hits, prior, seen = status_matrix(values, threshold)
    phase = ((time // NANO_HOUR) % 24) // 6
    visited, successes = counts(hits, prior, phase, training)
    assert np.all(visited.sum(axis=(0, 1)) == training.sum())
    rate = np.divide(successes, visited, out=np.ones(visited.shape), where=visited >= 100)
    plugin = np.clip(rate + 0.05, 0.01, 1)
    ci = mixture_upper(successes, visited, PARK_DELTA / visited.size)
    fitted = perf_counter() - began
    tables = [
        {
            "farm": farm,
            "phase": j,
            "prior": state,
            "member": members[k],
            "visits": visited[j, state, k],
            "successes": successes[j, state, k],
            "confidence": ci[j, state, k],
            "plugin": plugin[j, state, k],
        }
        for j, state, k in np.ndindex(visited.shape)
    ]
    proxy = (seen[split:].mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    ready = np.isfinite(gate(values[split:], "local10"))
    validation = starts.year >= 2022
    output, checks, timing = [], [], {}
    for name, table, delta in (("confidence", ci, PARK_DELTA), ("plugin", plugin, 0.0)):
        began = perf_counter()
        cap = table[phase[..., None], prior, np.arange(len(members))]
        wealth = log_paths(hits[split:], cap[split:])
        rows = selected_rows(
            farm, name, starts[split:], members, wealth, ready, proxy, opening, ending, carry, calibration_budget=delta
        )
        output.extend({**row, "reserve": delta if row["scope"] == "park" else delta / len(members)} for row in rows)
        timing[name] = perf_counter() - began
        checks.extend(
            check_cells(
                farm,
                name,
                members,
                starts[validation],
                hits[validation],
                cap[validation],
                phase[validation],
                prior[validation],
                ~all_stops[validation],
            )
        )
    metadata = {"farm": farm, "threshold": threshold.tolist(), "load_s": loaded, "fit_s": fitted, "replay_s": timing}
    print(f"{farm}: {len(output)} decisions", flush=True)
    return output, checks, tables, metadata


def publish(results, folder):
    decisions = pd.DataFrame([row for rows, _, _, _ in results for row in rows])
    np.testing.assert_array_equal(
        decisions.hour.gt(0), decisions.diagnostic_tail.le(decisions.level) & decisions.available
    )
    decisions.to_csv(folder / "wind.csv", index=False)
    summarize(decisions).to_csv(folder / "wind-summary.csv", index=False)
    pd.DataFrame([row for _, checks, _, _ in results for row in checks]).to_csv(folder / "cells.csv", index=False)
    pd.DataFrame([row for _, _, tables, _ in results for row in tables]).to_csv(folder / "caps.csv", index=False)
    addressed = decisions[decisions.scope.eq("model") & decisions.level.lt(BUDGET)]
    addressed.groupby(["farm", "policy", "period"], as_index=False)["flag_on_proxy_member"].sum().to_csv(
        folder / "address-burden.csv", index=False
    )
