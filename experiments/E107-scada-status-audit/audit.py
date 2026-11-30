"""Audit coverage and operating-state proxies in the existing SCADA exports."""

import argparse
import csv
import hashlib
import json
import platform
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
E03 = HERE.parent / "E03-scada-residuals"
E26 = HERE.parent / "E26-wind-forward-transfer"
E88 = HERE.parent / "E88-scada-loss-daily" / "results"
TIME = "# Date and time"
FIELDS = (
    "Data Availability",
    "Time-based System Avail.",
    "Available Capacity for Production (kW)",
    "Lost Production to Curtailment (Total) (kWh)",
    "Lost Production to Downtime (kWh)",
)
IDEAL = np.array([1, 1, 2050, 0, 0])
FARMS = ("Kelmarsh", "Penmanshiel")
TEN = pd.Timedelta(minutes=10)
YEARS = range(2020, 2025)
MEMBER = re.compile(r"(?:^|/)Turbine_Data_[A-Za-z]+_(\d+)_")


def metadata(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inputs():
    first = metadata(E03 / "archives.json")
    second = metadata(E26 / "archives.json")
    for farm in FARMS:
        members = second[farm]["turbines"]
        for year in YEARS:
            early = year <= 2022
            choices = first[farm]["files"][str(year)] if early else [second[farm]["files"][str(year)]]
            for name, size, checksum in choices:
                prefix = E03 / "data" if early else E26 / "input"
                yield farm, year, members, prefix / name, size, checksum


def grid_for(year):
    return pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="10min", inclusive="left")


def header(stream, member):
    utc = False
    for _ in range(45):
        line = stream.readline().decode("utf-8-sig").strip()
        utc |= line.casefold() == "# time zone: utc"
        if line.startswith((TIME + ",", f'"{TIME}",')):
            names = next(csv.reader([line]))
            if not utc or any(names.count(name) != 1 for name in (TIME, *FIELDS)):
                raise ValueError(f"{member}: missing UTC or ambiguous operational fields")
            return names
    raise ValueError(f"{member}: no telemetry header")


def check_positions(positions, previous):
    before = np.r_[previous, positions[:-1]]
    fresh_block = positions == 0
    if np.any(~fresh_block & (positions != before + 1)):
        raise ValueError("Found an off-grid order in the cumulative export")
    return before[fresh_block & (before >= 0)] + 1


def reconcile(first, conflict, positions, measured, end):
    prior = np.maximum.accumulate(np.r_[end, positions])
    fresh = positions > prior[:-1]
    first[positions[fresh]] = measured[fresh]
    alternate = measured[~fresh]
    seen = positions[~fresh]
    finite = np.isfinite(alternate)
    discrepancy = finite & (alternate != first[seen])
    for j in range(measured.shape[1]):
        conflict[seen[discrepancy[:, j]], j] = True
    return int(prior[-1]), finite.sum(axis=0)


def load_status(archive, member, year, short):
    calendar = grid_for(year)
    keys = pd.Index(calendar.strftime("%Y-%m-%d %H:%M:%S"))
    first = np.full((len(calendar), len(FIELDS)), np.nan)
    conflict = np.zeros(first.shape, dtype=bool)
    repeated = np.zeros(len(FIELDS), dtype=int)
    blocks, records, previous, end = [], 0, -1, -1
    with archive.open(member) as stream:
        names = header(stream, member)
        keep = [names.index(name) for name in (TIME, *FIELDS)]
        for table in pd.read_csv(
            stream, header=None, usecols=keep, dtype={j: float for j in keep[1:]}, chunksize=100000
        ):
            pos = keys.get_indexer(table[keep[0]])
            if (pos < 0).any():
                raise ValueError(f"{member}: timestamps outside the declared year and grid")
            if year > 2022:
                blocks.extend(check_positions(pos, previous).tolist())
                previous = int(pos[-1])
            elif np.any(np.diff(np.r_[previous, pos]) <= 0):
                raise ValueError(f"{member}: duplicated or unordered timestamps")
            else:
                previous = int(pos[-1])
            values = table[keep[1:]].to_numpy()
            end, more = reconcile(first, conflict, pos, values, end)
            repeated += more
            records += len(pos)
            if short:
                break
    if year > 2022 and not short:
        blocks.append(previous + 1)
        if len(blocks) < 2 or blocks != [*range(blocks[0], len(calendar), blocks[0]), len(calendar)]:
            raise ValueError(f"{member}: unexpected cumulative export sizes")
    cleaned = np.where(conflict, np.nan, first)
    positive = cleaned == IDEAL
    diagnostics = {
        "source_rows": records,
        "export_blocks": len(blocks),
        "first_known": np.isfinite(first).sum(axis=0).tolist(),
        "later_finite": repeated.tolist(),
        "conflicting_ticks": conflict.sum(axis=0).tolist(),
        "usable_known": np.isfinite(cleaned).sum(axis=0).tolist(),
        "positive_ticks": positive.sum(axis=0).tolist(),
        "availability_capacity_disagree": int(
            (np.isfinite(cleaned[:, 1:3]).all(axis=1) & (positive[:, 1] != positive[:, 2])).sum()
        ),
    }
    return {
        "strict": positive.all(axis=1),
        "availability": positive[:, :2].all(axis=1),
        "strict_known": np.isfinite(cleaned).all(axis=1),
        "audit": diagnostics,
    }


def audit_archive(task, short):
    farm, year, targets, path, size, expected = task
    output = {}
    with ZipFile(path) as archive:
        selected = [(m, int(match[1])) for m in archive.namelist() if (match := MEMBER.search(m))]
        selected = [(m, turbine) for m, turbine in selected if turbine in targets]
        if not selected:
            return output
        with path.open("rb") as source:
            if path.stat().st_size != size or hashlib.file_digest(source, "md5").hexdigest() != expected:
                raise ValueError(f"{path.name}: archive hash differs")
        for member, turbine in selected[:1] if short else selected:
            output[(farm, year, turbine)] = load_status(archive, member, year, short)
            print(f"{farm} {year} turbine {turbine}: SCADA verified", flush=True)
    return output


def overlap_ticks(start, end, year):
    first = pd.Timestamp(year, 1, 1, tz="UTC")
    last = pd.Timestamp(year + 1, 1, 1, tz="UTC")
    begin = max(start.ceil("10min"), first)
    close = min(end.floor("10min"), last)
    if close <= begin:
        return slice(0, 0)
    return slice(int((begin - first) // TEN), int((close - first) // TEN))


def event_checks(farm, turbine, available, base, rows):
    details = []
    for row in rows.itertuples(index=False):
        selection = [((farm, y, turbine), overlap_ticks(row.start, row.end, y)) for y in YEARS]
        slices = [(available[key], span) for key, span in selection if span.stop > span.start]
        observed = row.known_hours >= 4 and 4 * row.known_hours >= 3 * row.expected_hours and np.isfinite(row.mae)
        details.append(
            {
                "turbine": turbine,
                "year": row.year,
                "start": row.start.isoformat(),
                "end": row.end.isoformat(),
                "ticks": max(int((row.end.floor("10min") - row.start.ceil("10min")) // TEN), 0),
                "known_ticks": sum(int(mask["strict_known"][span].sum()) for mask, span in slices),
                "strict_ticks": sum(int(mask["strict"][span].sum()) for mask, span in slices),
                "loose_ticks": sum(int(mask["availability"][span].sum()) for mask, span in slices),
                "mae": row.mae if observed else None,
                "target": bool(row.mae >= max(1.5 * base, base + 0.05)) if observed and base is not None else None,
            }
        )
    return details


def farm_summary(farm, raw, source, assets, events):
    calendar = pd.DatetimeIndex(pd.to_datetime(source[f"{farm}_calendar"], unit="ns", utc=True))
    loss = source[f"{farm}_losses"]
    forced = source[f"{farm}_forced_long"].astype(bool)
    assert loss.shape == (len(assets), len(calendar), 24) and not source[f"{farm}_mains_healthy"].any()
    strict, loose = [], []
    for turbine in assets:
        by_year = [raw[(farm, year, turbine)] for year in YEARS]
        strict.append(np.concatenate([item["strict"] for item in by_year]))
        loose.append(np.concatenate([item["availability"] for item in by_year]))
    strict = np.asarray(strict).reshape(*loss.shape, 6).all(axis=-1)
    loose = np.asarray(loose).reshape(*loss.shape, 6).all(axis=-1)
    assert np.all(~strict | loose)
    measured = np.isfinite(loss)
    before = (strict & measured).sum(axis=-1) >= 18
    anywhere = (loose & measured).sum(axis=-1) >= 18
    normal = before & ~forced
    development = calendar.year <= 2022
    hourly_operational_loss = np.where(strict, loss, np.nan)
    support = normal[:, development].sum(axis=1)
    baselines = [
        float(np.median(np.nanmean(d[daily & development], axis=1))) if n else None
        for d, daily, n in zip(hourly_operational_loss, normal, support, strict=True)
    ]
    phases = {"2020-2022": development, **{str(y): calendar.year == y for y in (2023, 2024)}}
    outcomes = {}
    for label, phase in phases.items():
        matched = normal[:, phase]
        note = forced[:, phase]
        outcomes[label] = {
            "days": int(phase.sum()),
            "strict_before_veto": before[:, phase].sum(axis=1).tolist(),
            "relaxed_before_veto": anywhere[:, phase].sum(axis=1).tolist(),
            "strict_with_forced": (before[:, phase] & note).sum(axis=1).tolist(),
            "normal_by_asset": matched.sum(axis=1).tolist(),
            "all_normal": int(matched.all(axis=0).sum()),
            "mixed": int((matched.any(axis=0) & note.any(axis=0)).sum()),
            "normal_in_mixed_by_asset": (matched & note.any(axis=0)).sum(axis=1).tolist(),
        }
    cases = []
    for turbine, base in zip(assets, baselines, strict=True):
        rows = events.loc[events.farm.eq(farm) & events.turbine.eq(turbine)]
        cases.extend(event_checks(farm, turbine, raw, base, rows))
    return {
        "members": assets,
        "minimum_bank": 20 * len(assets) - 1,
        "eligible_bank": support.tolist(),
        "baseline_mae": baselines,
        "roles": outcomes,
        "events": cases,
        "targets_by_asset": [sum(e["target"] is True for e in cases if e["turbine"] == a) for a in assets],
        "measured_events_by_asset": [sum(e["mae"] is not None for e in cases if e["turbine"] == a) for a in assets],
    }


def check_small():
    original = np.full((4, 5), np.nan)
    conflict = np.zeros((4, 5), dtype=bool)
    end, copies = reconcile(original, conflict, np.array([0, 1, 0, 1, 2]), np.tile(IDEAL, (5, 1)), -1)
    assert end == 2 and copies.tolist() == [2] * 5 and not conflict.any()
    next_row = IDEAL[None].copy()
    next_row[0, 2] = 0
    reconcile(original, conflict, np.array([0]), next_row, end)
    assert np.argwhere(conflict).tolist() == [[0, 2]]
    assert check_positions(np.array([0, 1, 0, 1, 2]), -1).tolist() == [2]
    a, b = (pd.Timestamp(x, tz="UTC") for x in ("2023-12-31 23:43", "2024-01-01 00:22"))
    assert overlap_ticks(a, b, 2023) == slice(52559, 52560)
    assert overlap_ticks(a, b, 2024) == slice(0, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    tasks = list(inputs())
    if args.smoke:
        tasks = [tasks[0], tasks[3], tasks[-1]]
    inspected = {}
    with ThreadPoolExecutor(max_workers=3) as workers:
        for subset in workers.map(lambda task: audit_archive(task, args.smoke), tasks):
            assert not (subset.keys() & inspected.keys())
            inspected.update(subset)
    if args.smoke:
        print("Passed repeated-field reconciliation and SCADA archive smoke.")
        return
    current = metadata(E88 / "summary.json")["farms"]
    events = pd.read_csv(E88 / "events.csv", parse_dates=["start", "end"])
    with np.load(E88 / "paths.npz", allow_pickle=False) as source:
        results = {farm: farm_summary(farm, inspected, source, current[farm]["members"], events) for farm in FARMS}
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    snapshot = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "fields": FIELDS,
        "read_audit": {"_".join(map(str, key)): value["audit"] for key, value in sorted(inspected.items())},
        "farms": results,
    }
    (out / "summary.json").write_text(json.dumps(snapshot, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(
        out / "status.npz",
        **{
            "_".join(map(str, key)) + "_" + name: value[name]
            for key, value in sorted(inspected.items())
            for name in ("strict", "availability", "strict_known")
        },
    )


if __name__ == "__main__":
    main()
