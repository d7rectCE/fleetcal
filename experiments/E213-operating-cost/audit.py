"""Post-hoc descriptive check of lost calendar coverage and reference mismatch."""

import csv
import gzip
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "results"


def audit():
    data = json.loads((ROOT / "input.json").read_bytes())
    summary = {}
    for site, panel in data.items():
        periods = panel["periods"]
        addresses = panel["addresses"]
        weights = [721 - p["first_affected_tick"] for p in periods]
        summary[site] = {
            "reference": sum(a["reference_ones"] for a in addresses) / (720 * len(addresses)),
            "post_onset": {
                case: sum(n * p["post_rate"][case] for n, p in zip(weights, periods, strict=True)) / sum(weights)
                for case in ("original", "moderate", "strong")
            },
            "missing_hours": sum(p["missing_hours"] for p in periods),
            "possible_at_close": {
                hours: len(addresses)
                * sum(
                    0
                    < (datetime.fromisoformat(p["close"]) - datetime.fromisoformat(p["onset"])).total_seconds()
                    <= hours * 3600
                    for p in periods
                )
                for hours in (192, 576)
            },
            "max_flag_age_hours": 0,
            "max_unspent_age_hours": 0,
        }
    flags = {}
    with gzip.open(ROOT / "decisions.csv.gz", "rt", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["method"] != "d05":
                continue
            entry = summary[row["site"]]
            key = row["site"], row["case"], row["period"], row["address"], row["last_flag"]
            when = datetime.fromisoformat(row["fact_utc"])
            if row["flags"]:
                flags[key] = when
            age = int((when - flags[key]).total_seconds() / 3600)
            entry["max_flag_age_hours"] = max(entry["max_flag_age_hours"], age)
            if not row["first_tick"] or int(row["first_tick"]) == int(row["tick"]):
                entry["max_unspent_age_hours"] = max(entry["max_unspent_age_hours"], age)
    return summary


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
