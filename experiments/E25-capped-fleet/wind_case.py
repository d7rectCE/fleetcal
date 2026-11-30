"""Replay capped routing on the synchronized 720-hour periods from E24."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from rules import METHODS, emissions, thresholds

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E24-wind-logged-windows"))
from replay_wind import (
    E03,
    HOURS,
    MISSING,
    NANO_HOUR,
    bootstrap,
    collect,
    interpret,
    joint_grid,
    prefix,
    residual,
    unit_grid,
    windows,
)

HORIZON = 720


def replay(farm, info, smoke):
    indices, dates, bank, test = windows(HORIZON)
    units = info["turbines"][:3] if smoke else info["turbines"]
    grids = []
    for unit in units:
        raw = collect(farm, unit, info["files"])
        mains, touched, stops, longer, _ = interpret(raw, HOURS)
        values, _ = residual(farm, unit)
        grids.append(unit_grid(values, mains, touched, stops, longer, HORIZON, indices, dates))
    roles, _, group = joint_grid(grids)
    opening = np.stack([grid[1][0][test] for grid in grids], axis=1)
    ending = np.stack([grid[1][1][test] for grid in grids], axis=1)
    listed = opening != MISSING
    records = []
    for detector in group:
        raw = np.stack([grid[2][detector] for grid in grids], axis=2)
        gate = np.isfinite(prefix(group[detector], 5, 0.75))
        usable = np.where(gate[:, :, None], np.maximum(0, raw), -np.inf)
        for policy in ("telemetry", "no_forced"):
            keep = roles[policy][bank] & gate[bank].any(axis=1)
            reference = usable[bank][keep].max(axis=1)
            for method, cutoff in zip(METHODS, thresholds(reference), strict=True):
                bank_ready = bool(np.isfinite(cutoff).all())
                for position, path in enumerate(usable[test]):
                    valid = bool(gate[test][position].any())
                    times = emissions(path, cutoff, method)
                    announced = times > 0
                    arrival = dates[test][position] + times * NANO_HOUR
                    before = arrival < opening[position]
                    close = (arrival >= opening[position] - 24 * NANO_HOUR) & (arrival < ending[position])
                    timely = announced & listed[position] & close
                    records.append(
                        {
                            "farm": farm,
                            "period": position,
                            "detector": detector,
                            "bank_policy": policy,
                            "method": method,
                            "bank": len(reference),
                            "bank_ready": bank_ready,
                            "available": bank_ready and valid,
                            "normal_proxy": bool(roles["no_forced"][test][position]),
                            "event_units": int(listed[position].sum()),
                            "alerts": int(announced.sum()),
                            "any_alert": bool(announced.any()),
                            "before": int((timely & before).sum()),
                            "during": int((timely & ~before).sum()),
                            "timely": int(timely.sum()),
                            "localized": int((announced & listed[position]).sum()),
                            "selected_units": json.dumps(np.asarray(units)[announced].tolist()),
                            "emission_hours": json.dumps(times[announced].tolist()),
                        }
                    )
    return records


def summarize(results):
    fields = ["farm", "detector", "bank_policy", "method"]
    rows = []
    for key, records in results.groupby(fields):
        healthy = records.normal_proxy & records.available
        events = records.available & records.event_units.gt(0)
        rows.append(
            {
                **dict(zip(fields, key, strict=True)),
                "bank": int(records.bank.iloc[0]),
                "available": int(records.available.sum()),
                "proxy_null_windows": int(records.normal_proxy.sum()),
                "proxy_null_available": int(healthy.sum()),
                "proxy_null_alerts": int(records.loc[healthy, "alerts"].sum()),
                "proxy_null_interval": bootstrap(records, healthy, records.alerts.where(healthy, 0), HORIZON),
                "event_windows": int(events.sum()),
                "event_units": int(records.loc[events, "event_units"].sum()),
                "event_windows_flagged": int(records.loc[events, "any_alert"].sum()),
                "localized": int(records.localized.sum()),
                "timely_before": int(records.before.sum()),
                "timely_during": int(records.during.sum()),
                "alerts": int(records.alerts.sum()),
            }
        )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    begin = perf_counter()
    roots = json.loads((E03 / "archives.json").read_text(encoding="utf-8"))
    data = pd.DataFrame(row for farm, info in roots.items() for row in replay(farm, info, args.smoke))
    result = summarize(data)
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        data.to_csv(out / "wind.csv", index=False)
        result.to_csv(out / "wind_summary.csv", index=False)
    print(json.dumps({"wind_rows": len(data), "wind_seconds": perf_counter() - begin}))


if __name__ == "__main__":
    main()
