"""Event evidence on a UTC grid from the original Greenbyte exports."""

import re
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

E03 = Path(__file__).resolve().parents[1] / "E03-scada-residuals"
sys.path.insert(0, str(E03))
from scada import member_index, read_member

COLUMNS = ["Timestamp start", "Timestamp end", "Status", "Message", "IEC category"]
NANO_HOUR = pd.Timedelta(hours=1).value
MISSING = np.iinfo(np.int64).max


def collect(farm, turbine, files):
    records = []
    for year in (2019, 2020, 2021, 2022):
        members = []
        for name, size, _ in files[str(year)]:
            assigned = re.search(r"_WT(\d+)-(\d+)_", name)
            if assigned and not int(assigned[1]) <= turbine <= int(assigned[2]):
                continue
            path = E03 / "data" / name
            if path.stat().st_size != size:
                raise ValueError(f"Unexpected size: {name}")
            with ZipFile(path) as archive:
                entry = member_index(archive, farm).get(("status", turbine))
                if entry is not None:
                    members.append(read_member(archive, entry, COLUMNS[0], COLUMNS))
        if len(members) != 1:
            raise ValueError(f"{farm} {turbine} {year}: {len(members)} status tables")
        records.extend(members)
    return pd.concat(records, ignore_index=True).drop_duplicates()


def merged_intervals(starts, ends):
    result = []
    for start, stop in sorted(zip(starts, ends, strict=True)):
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], stop))
        else:
            result.append((start, stop))
    return np.asarray(result, dtype=np.int64).reshape(-1, 2)


def hours_mask(hours, intervals, full_hour):
    first, last = intervals.T
    first = -((-first) // NANO_HOUR) if full_hour else first // NANO_HOUR
    last = last // NANO_HOUR if full_hour else -((-last) // NANO_HOUR)
    valid = first < last
    hour_index = hours // NANO_HOUR
    edges = np.zeros(len(hours) + 1, dtype=int)
    np.add.at(edges, np.searchsorted(hour_index, first[valid]), 1)
    np.add.at(edges, np.searchsorted(hour_index, last[valid]), -1)
    return edges[:-1].cumsum() > 0


def interpret(table, hours):
    start = pd.to_datetime(table["Timestamp start"], utc=True, format="mixed", errors="coerce").dt.as_unit("ns")
    stop = pd.to_datetime(table["Timestamp end"], utc=True, format="mixed", errors="coerce").dt.as_unit("ns")
    status, category, message = (
        table[name].fillna("").str.strip().str.casefold() for name in ("Status", "IEC category", "Message")
    )
    full = status.eq("informational") & category.eq("full performance") & message.eq("mains operation")
    forced = status.eq("stop") & category.eq("forced outage")
    positive = start.notna() & stop.gt(start)
    uncertain = forced & start.notna() & ~positive
    full_intervals = merged_intervals(start[full & positive].array.asi8, stop[full & positive].array.asi8)
    stops = merged_intervals(start[forced & positive].array.asi8, stop[forced & positive].array.asi8)
    proxies = np.column_stack((start[uncertain].array.asi8, start[uncertain].array.asi8 + 24 * NANO_HOUR))
    mains = hours_mask(hours, full_intervals, True)
    touched = hours_mask(hours, np.concatenate((stops, proxies)), False)
    duration = stops[:, 1] - stops[:, 0]
    longer = {
        f"no_stop_{limit}h": hours_mask(hours, np.concatenate((stops[duration >= limit * NANO_HOUR], proxies)), False)
        for limit in (1, 6)
    }
    audit = {
        "unique_rows": len(table),
        "mains_rows": int(full.sum()),
        "mains_valid_rows": int((full & positive).sum()),
        "mains_missing_end": int((full & stop.isna()).sum()),
        "forced_valid_rows": int((forced & positive).sum()),
        "forced_uncertain_duration": int(uncertain.sum()),
        "forced_missing_start": int((forced & start.isna()).sum()),
        "hours_mains": int(mains.sum()),
        "hours_forced": int(touched.sum()),
        "hours_mains_and_forced": int((mains & touched).sum()),
    }
    return mains, touched, stops, longer, audit


def event_roles(block_starts, horizon, stopped):
    first, last = stopped.T
    eligible = last - first >= NANO_HOUR // 6
    ends = block_starts + horizon * NANO_HOUR
    upcoming = np.searchsorted(first[eligible], block_starts)
    start = np.r_[first[eligible], MISSING][upcoming]
    stop = np.r_[last[eligible], MISSING][upcoming]
    left = np.searchsorted(first, block_starts, side="left") - 1
    continuing = (left >= 0) & (np.r_[last, -1][left] > block_starts)
    inside = (start < ends) & ~continuing
    return np.where(inside, start, MISSING), np.where(inside, stop, MISSING), continuing
