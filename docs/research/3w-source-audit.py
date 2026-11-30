"""Count the 3W mirror catalogue's real records and calendar start dates."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DIGEST = "198754708b4548d234475d7741f2a58d485ea5c6a1db77299af4ebf06e99f800"
NAME = re.compile(r"event_class=([0-9])/WELL-(\d+)_(\d{14})\.parquet")
OTHER = re.compile(r"event_class=([1-9])/(SIMULATED|DRAWN)_\d+\.parquet")
# Counts of real records from source version 2.0.0, Table 6.
EXPECTED = (594, 4, 22, 32, 343, 11, 6, 36, 14, 57)


def read_manifest(path):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != DIGEST:
        raise ValueError("3W catalogue does not match the audited snapshot")
    paths = json.loads(content)
    if len(paths) != 2228 or len(set(paths)) != len(paths):
        raise ValueError("Unexpected size or duplicate entries in 3W catalogue")
    groups = defaultdict(lambda: defaultdict(list))
    for p in paths:
        match = NAME.fullmatch(p)
        if match is not None:
            category, well, start = match.groups()
            groups[int(category)][well].append(datetime.strptime(start, "%Y%m%d%H%M%S").date())
        elif not OTHER.fullmatch(p):
            raise ValueError(f"Unrecognized catalogue entry: {p!r}")
    if tuple(sum(map(len, groups[i].values())) for i in range(10)) != EXPECTED:
        raise ValueError("Real record counts differ from the authors' table")
    return groups


def summarize(groups):
    wells = {}
    for well, normal in sorted(groups[0].items()):
        days = sorted(set(normal))
        other = {}
        for category in range(1, 10):
            changed = groups[category].get(well)
            if not changed:
                continue
            changed_days = sorted(set(changed))
            # Relaxation: all 39 early dates can be allocated to calibration,
            # with no dates withheld for model fitting or validation.
            cutoff = days[38] if len(days) >= 39 else None
            other[str(category)] = {
                "files": len(changed),
                "dates": len(changed_days),
                "first_date": changed_days[0].isoformat(),
                "last_date": changed_days[-1].isoformat(),
                "normal_dates_before_first_event": sum(day < changed_days[0] for day in days),
                "event_dates_after_39_normal_dates": None
                if cutoff is None
                else sum(day > cutoff for day in changed_days),
            }
        wells[well] = {
            "normal_files": len(normal),
            "normal_dates": len(days),
            "normal_files_per_year": dict(sorted(Counter(day.year for day in normal).items())),
            "date_39": days[38].isoformat() if len(days) >= 39 else None,
            "events": other,
        }
    return {
        "origin": "PetroDB mirror of Petrobras 3W version 2.0.0; record filenames only",
        "manifest_sha256": DIGEST,
        "real_files_by_class": dict(enumerate(EXPECTED)),
        "normal": wells,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    args = cli.parse_args()
    print(json.dumps(summarize(read_manifest(args.manifest)), indent=2))


if __name__ == "__main__":
    main()
