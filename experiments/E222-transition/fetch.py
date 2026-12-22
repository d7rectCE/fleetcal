"""Acquire the preset station groups, preserving the original AWC timestamps."""

import hashlib
import importlib.util
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
COHORTS = json.loads((HERE / "protocol.json").read_bytes())["cohorts"]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def fetch(prefix, hours, date):
    root = HERE / "input"
    root.mkdir(exist_ok=True)
    records = {}
    target = root / f"{prefix}manifest.json"
    original = json.loads(target.read_bytes()) if target.exists() else {}
    for station in (s for group in COHORTS for s in group):
        url = (
            f"https://aviationweather.gov/api/data/metar?ids={station}&format=json&hours={hours}&date={date}T00:00:00Z"
        )
        file = root / f"{prefix}{station}.json"
        absent = original.get(station, {}).get("status") == 204
        if not file.exists() and not absent:
            for attempt in range(3):
                time.sleep(1 + attempt)
                request = Request(
                    url, headers={"User-Agent": "fleetcal-academic/0.2 (observational time-series research)"}
                )
                with urlopen(request, timeout=40) as response:
                    data = response.read()
                    if response.status == 204 and not data:
                        continue
                assert isinstance(json.loads(data), list) and json.loads(data)
                with file.open("xb") as f:
                    f.write(data)
                break
        if file.exists():
            raw = file.read_bytes()
            records[station] = {
                "url": url,
                "status": 200,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "records": len(json.loads(raw)),
            }
        else:
            records[station] = {"url": url, "status": 204, "records": 0}
        print(json.dumps({"station": station, "part": prefix or "test", **records[station]}), flush=True)
    if target.exists():
        assert records == original
    else:
        with target.open("xb") as f:
            f.write(json.dumps(records, indent=2).encode())


if __name__ == "__main__":
    fetch("", 360, "2026-12-16")
    fetch("early-", 100, "2026-12-06")
