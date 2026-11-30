"""Fetch time-aligned NOAA CO-OPS observations and astronomical predictions."""

import argparse
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import product
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
STATIONS = ("8518750", "9414290", "8724580")
INPUT = ROOT / "input"
API = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
KINDS = {"hourly_height": b"Date Time, Water Level", "predictions": b"Date Time, Prediction"}


def get(station, year, kind):
    args = {
        "begin_date": f"{year}0101",
        "end_date": f"{year}1231",
        "station": station,
        "product": kind,
        "datum": "MSL",
        "time_zone": "gmt",
        "units": "metric",
        "application": "fleetcal_research",
        "format": "csv",
    }
    if kind == "predictions":
        args["interval"] = "h"
    url = API + "?" + urlencode(args)
    destination = INPUT / f"{station}-{year}-{kind}.csv"
    if destination.exists():
        previous = destination.read_bytes()
        if previous.startswith(KINDS[kind]):
            return destination.name, {"url": url, "sha256": hashlib.sha256(previous).hexdigest()}
    for _ in range(3):
        result = subprocess.run(
            [
                "curl.exe",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--connect-timeout",
                "12",
                "--max-time",
                "38",
                url,
            ],
            capture_output=True,
            check=False,
        )
        if result.returncode == 0 and result.stdout.startswith(KINDS[kind]):
            temporary = destination.with_suffix(".csv.part")
            temporary.write_bytes(result.stdout)
            temporary.replace(destination)
            return destination.name, {"url": url, "sha256": hashlib.sha256(result.stdout).hexdigest()}
        if b"No data was found" in result.stdout:
            return destination.name, {"url": url, "absent": result.stdout.decode(errors="replace")[:120]}
    raise OSError(f"{station}/{year}/{kind}: {result.stderr.decode(errors='replace')[:160]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--early-history", action="store_true")
    args = parser.parse_args()
    INPUT.mkdir(exist_ok=True)
    if args.smoke:
        stations, years = STATIONS[:1], (2003,)
        manifest_name = "manifest-smoke.json"
    elif args.early_history:
        stations, years = (STATIONS[0], STATIONS[2]), range(1980, 2000)
        manifest_name = "manifest-early.json"
    else:
        stations, years = STATIONS, range(2000, 2026)
        manifest_name = "manifest.json"
    results, errors = {}, {}
    tasks = list(product(stations, years, KINDS))
    with ThreadPoolExecutor(max_workers=4) as executor:
        jobs = {executor.submit(get, *task): task for task in tasks}
        for completed, task in enumerate(as_completed(jobs), start=1):
            try:
                name, result = task.result()
                results[name] = result
            except OSError as exc:
                message = str(exc)
                errors[str(jobs[task])] = message
                print(message, flush=True)
            if completed == len(jobs) or completed % 12 == 0:
                print(f"{completed}/{len(jobs)} NOAA responses, {len(errors)} unresolved", flush=True)
    (INPUT / manifest_name).write_text(json.dumps({"files": results, "errors": errors}, indent=2), encoding="utf8")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
