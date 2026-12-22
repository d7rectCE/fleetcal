"""Post hoc denominator audit on the original E205 traces. No new fits or decisions."""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODES = ("flags0", "flags96", "standalone")


def load(name):
    key = "results/" + name
    path = HERE / key
    status = json.loads((HERE / "results/status.json").read_bytes())
    if hashlib.sha256(path.read_bytes()).hexdigest() != status["outputs"][key]:
        raise ValueError(f"{name} checksum mismatch")
    if name.endswith(".json"):
        return json.loads(path.read_bytes())
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    episodes = load("episodes.json")
    traces = defaultdict(list)
    for row in load("trace.csv.gz"):
        if row["scenario"] == "original":
            traces[row["address"], int(row["block"])].append(row)
    timely = {m: 0 for m in MODES}
    open_now = timely.copy()
    can_observe = 0
    longest = timedelta()
    for ep in episodes:
        start, end = map(datetime.fromisoformat, (ep["begin"], ep["end"]))
        longest = max(longest, end - start)
        rows = traces[ep["address"], ep["block"]]
        within = [r for r in rows if start <= datetime.fromisoformat(r["close"]) <= end]
        if len(within) != ep["eligible_closes"]:
            raise ValueError(f"Different number of eligible closes at {start}")
        can_observe += bool(within)
        for m in MODES:
            first = next((int(r["tick"]) for r in rows if r[m + "_issued"] == "True"), 721)
            open_now[m] += any(r[m + "_eligible"] == "True" and int(r["tick"]) <= first for r in within)
            timely[m] += any(int(r["tick"]) == first for r in within)
    # Sensitivity to the sole conflicting timestamp. This does not change the
    # primary population or replace a nonempty Reset/Run in the data.
    (record,) = [r for r in load("technical_log.csv.gz") if r["address"] == "WT06" and r["row"] == "13330"]
    begin = datetime.fromisoformat(record["start"])
    stop = begin + timedelta(days=float(record["duration_source"]))
    interval = traces[record["address"], 1]
    measured = [
        r
        for r in interval
        if datetime.fromisoformat(r["close"]) - timedelta(hours=1) < stop and datetime.fromisoformat(r["close"]) > begin
    ]
    within = [r for r in interval if begin <= datetime.fromisoformat(r["close"]) <= stop]
    # A new hit needs a path with no hit by that deadline in the original
    # replay. Any pre-intervention release is identical in both paths.
    ceilings = {
        horizon: {
            mode: sum(
                not any(r[mode + "_issued"] == "True" and int(r["hour"]) <= 144 + horizon for r in rows)
                for rows in traces.values()
            )
            for mode in MODES
        }
        for horizon in (192, 576)
    }
    print(
        json.dumps(
            {
                "episodes": len(episodes),
                "max_duration": str(longest),
                "closed_facts_in_episode": can_observe,
                "episodes_with_decision_opportunity": open_now,
                "hits": timely,
                "new_hit_ceilings_out_of_30": ceilings,
                "unresolved_if_duration": {
                    "begin": str(begin),
                    "end": str(stop),
                    "overlapping_facts": len(measured),
                    "closes": len(within),
                    "hits": {m: sum(r[m + "_issued"] == "True" for r in within) for m in MODES},
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
