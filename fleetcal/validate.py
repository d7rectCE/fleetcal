"""Validate a frozen candidate rule on UTC-day observations supplied as JSON."""

import argparse
import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

from fleetcal.candidates import CandidateCalibration
from fleetcal.validation import ValidationDay, validate_transfer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON with reference and holdout records")
    parser.add_argument("--level", type=float, default=0.05)
    parser.add_argument("--ceiling", type=float, help="known physical upper bound of the evaluated score")
    parser.add_argument("--ordinal", type=int, default=1, help="one-based flag number for support diagnostics")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    source = json.loads(args.input.read_text(encoding="utf-8-sig"))
    reference = {date.fromisoformat(d): v for d, v in source["reference"].items()}
    days = [
        ValidationDay(
            date.fromisoformat(d["day"]),
            d["slots"],
            d["normal_proxy"],
            {int(k): v for k, v in d["flags"].items()},
            d["baseline_flags"],
            d.get("episodes", ()),
        )
        for d in source["holdout"]
    ]
    ceiling = args.ceiling if args.ceiling is not None else source.get("score_ceiling")
    audit = validate_transfer(reference, days, level=args.level, score_ceiling=ceiling, seed=args.seed)
    result = {k: v for k, v in asdict(audit).items() if k != "days"}
    result["support"] = asdict(
        CandidateCalibration(reference.values()).support(args.level, ordinal=args.ordinal, score_ceiling=ceiling)
    )
    result["ordinal"] = args.ordinal
    result["calendar_days"] = len(days)
    result["normal_rate"] = audit.normal_alert_days / audit.normal_days if audit.normal_days else None
    result["baseline_normal_rate"] = audit.baseline_normal_alert_days / audit.normal_days if audit.normal_days else None
    result["totals"] = {
        k: sum(getattr(row, k) for row in audit.days)
        for k in (
            "missing",
            "unsupported",
            "candidates",
            "scored",
            "episodes",
            "native_opportunities",
            "native_first_hits",
            "retained_first_hits",
            "hits",
            "baseline_hits",
        )
    }
    result["interpretation"] = "historical proxy, descriptive calendar-block intervals"
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
