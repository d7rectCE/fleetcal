"""Run the wind and physical evaluations of E28."""

import argparse
import json
from pathlib import Path

import pandas as pd
from repeat_rule import smoke_rule

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--component", choices=("all", "wind", "hydraulic"), default="all")
    args = parser.parse_args()
    smoke_rule()
    out = ROOT / "results" / ("smoke" if args.smoke else "full")
    out.mkdir(parents=True, exist_ok=True)
    if args.component in ("all", "wind"):
        from wind_cases import run_wind

        wind, times = run_wind(args.smoke)
        pd.DataFrame(wind).to_csv(out / "wind.csv", index=False)
        (out / "timing_wind.json").write_text(json.dumps(times, indent=2) + "\n", encoding="utf-8")
    if args.component in ("all", "hydraulic"):
        from hydraulic_cases import run_hydraulic

        hydraulic, times = run_hydraulic(args.smoke)
        pd.DataFrame(hydraulic).to_csv(out / "hydraulic.csv", index=False)
        (out / "timing_hydraulic.json").write_text(json.dumps(times, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
