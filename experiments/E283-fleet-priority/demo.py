"""Display one archived queue without revealing labels until --reveal."""

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "results"


def view(date, archive="wind", reveal=False, folder=FOLDER):
    if archive not in ("wind", "28101", "28102"):
        raise ValueError("unknown archive")
    name = archive + ".jsonl"
    data = (folder / name).read_bytes()
    manifest = json.loads((folder / "manifest.json").read_bytes())
    if hashlib.sha256(data).hexdigest() != manifest["outputs"][name]:
        raise ValueError("journal checksum mismatch")
    q = next((row for row in map(json.loads, data.splitlines()) if row["date"] == date), None)
    if q is None:
        raise ValueError("no such block start in this archive")
    rows = q["cards"]
    keys = {
        "fifo": lambda x: x["t"],
        "score": lambda x: -x["score"],
        "scaled": lambda x: -x["scaled"],
        "rank": lambda x: Fraction(x["p"]),
    }
    winners = {}
    for name, key in keys.items():
        best = min(map(key, rows), default=None)
        winners[name] = sorted(r["id"] for r in rows if key(r) == best)
        if winners[name] != q["winners"][name]:
            raise ValueError("different priority")
    result = {
        "archive": archive,
        "start": date,
        "review_slots": int(bool(rows)),
        "time_unit": "hour" if archive == "wind" else "10 min",
        "p_method": "first_flag_history" if archive == "wind" else "E277",
        "equal_priority": winners,
        "cards": sorted(rows, key=keys["rank"]),
    }
    if reveal:
        result["target_events"] = q["targets"]
        result["flag_before_events"] = q["early"] if archive == "wind" else None
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("date", help="first date of a saved block, e.g. 2024-01-31")
    parser.add_argument("--archive", choices=("wind", "28101", "28102"), default="wind")
    parser.add_argument("--reveal", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(view(args.date, args.archive, args.reveal), indent=2, allow_nan=False))
    except ValueError as e:
        parser.error(str(e))
