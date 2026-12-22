"""Download the frozen observation slice once. No fabricated receipt timestamps."""

import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
PROTO = json.loads((ROOT / "protocol.json").read_bytes())
FOLDER = ROOT / "input"


def fetch(early=False):
    FOLDER.mkdir(exist_ok=True)
    metadata = {}
    for station in PROTO["stations"]:
        url = (
            f"https://aviationweather.gov/api/data/metar?ids={station}&format=json&hours=360&date=2026-12-16T00:00:00Z"
        )
        # AWC limits each reply to 400. Fetch training hours separately
        # when the response is capped, before examining any model losses.
        if early:
            url = url.replace("hours=360&date=2026-12-16", "hours=100&date=2026-12-06")
        prefix = "early-" if early else ""
        path = FOLDER / f"{prefix}{station}.json"
        if not path.exists():
            time.sleep(1.0)
            req = Request(url, headers={"User-Agent": "fleetcal-academic/0.2 (observational time-series research)"})
            with urlopen(req, timeout=40) as response:
                raw = response.read()
            if not raw or not isinstance(json.loads(raw), list):
                raise ValueError(f"{station}: missing archive")
            with path.open("xb") as target:
                target.write(raw)
        raw = path.read_bytes()
        rows = json.loads(raw)
        metadata[station] = {"url": url, "sha256": hashlib.sha256(raw).hexdigest(), "records": len(rows)}
        print(station, len(rows), min(r["receiptTime"] for r in rows), max(r["receiptTime"] for r in rows), flush=True)
    data = json.dumps(metadata, indent=2).encode()
    file = FOLDER / f"{prefix}manifest.json"
    if file.exists():
        if file.read_bytes() != data:
            raise ValueError("archive fingerprint mismatch")
    else:
        file.write_bytes(data)


if __name__ == "__main__":
    fetch()
    fetch(True)
