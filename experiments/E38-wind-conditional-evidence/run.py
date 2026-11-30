"""Run the field and controlled arms of the conditional-evidence experiment."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from evidence import verify
from synthetic import publish_summary, simulate
from wind import BUDGET, run_farm, summarize

ROOT = Path(__file__).resolve().parent
FORWARD = ROOT.parent / "E26-wind-forward-transfer"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument(
        "--summarize-synthetic", action="store_true", help="rebuild counts from existing synthetic paths"
    )
    args = parser.parse_args()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    if args.summarize_synthetic:
        publish_summary(output, args.smoke)
        return
    verify()
    manifest = json.loads((FORWARD / "archives.json").read_text(encoding="utf-8"))
    with ProcessPoolExecutor(max_workers=2) as executor:
        jobs = [executor.submit(run_farm, farm, spec, args.smoke) for farm, spec in manifest.items()]
        simulate(output, args.smoke)
        results = [job.result() for job in jobs]
    raw = pd.DataFrame([row for rows, _, _ in results for row in rows])
    cells = pd.DataFrame([row for _, rows, _ in results for row in rows])
    raw.to_csv(output / "wind.csv", index=False)
    cells.to_csv(output / "cells.csv", index=False)
    summarize(raw).to_csv(output / "wind-summary.csv", index=False)
    address = raw[raw.scope.eq("model") & raw.level.lt(BUDGET)]
    address.groupby(["farm", "policy", "period"], as_index=False)["flag_on_proxy_member"].sum().to_csv(
        output / "address-burden.csv", index=False
    )
    (output / "timing.json").write_text(json.dumps([meta for _, _, meta in results], indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
