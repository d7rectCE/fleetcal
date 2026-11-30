"""Get the four pinned Greenbyte releases used for the forward holdout."""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E03-scada-residuals"))
from download import download


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "archives.json").read_text(encoding="utf-8"))
    pending = [(info["record"], *entry) for info in manifest.values() for entry in info["files"].values()]
    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        tasks = {executor.submit(download, *entry, directory=ROOT / "input"): entry[1] for entry in pending}
        for result in as_completed(tasks):
            name = tasks[result]
            try:
                print(name, result.result(), flush=True)
            except (OSError, RuntimeError) as error:
                failures.append(name)
                print(name, error, flush=True)
    if failures:
        raise SystemExit(f"Failed archives: {', '.join(failures)}")


if __name__ == "__main__":
    main()
