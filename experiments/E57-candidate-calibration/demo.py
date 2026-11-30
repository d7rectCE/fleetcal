"""Evaluate one flag against the E57 WT01 reference, without rerunning River."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from fleetcal import CandidateCalibration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=Path(__file__).parent / "results/reference.json")
    parser.add_argument("--score", type=float, default=56.79605977406443, help="native two-sided River PH score")
    parser.add_argument("--ordinal", type=int, default=1, help="one-based flag number on the UTC day")
    args = parser.parse_args()
    reference = json.loads(args.reference.read_text(encoding="utf8"))
    result = CandidateCalibration(reference["periods"]).score_candidate(args.ordinal, args.score)
    print(
        json.dumps(
            {**asdict(result), "candidate_pvalue": result.candidate_pvalue, "period_pvalue": result.period_pvalue},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
