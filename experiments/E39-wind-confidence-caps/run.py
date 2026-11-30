"""Run the fitted conditional-cap comparison on archived and controlled panels."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E38-wind-conditional-evidence"))
from confidence_caps import verify
from simulate import simulate
from wind_eval import publish, run_farm

E26 = ROOT.parent / "E26-wind-forward-transfer"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    verify()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((E26 / "archives.json").read_text(encoding="utf-8"))
    with ProcessPoolExecutor(max_workers=2) as executor:
        jobs = [executor.submit(run_farm, farm, spec, args.smoke) for farm, spec in manifest.items()]
        simulate(output, args.smoke)
        results = [job.result() for job in jobs]
    publish(results, output)
    (output / "timing.json").write_text(
        json.dumps([meta for _, _, _, meta in results], indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
