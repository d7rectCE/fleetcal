"""Download DWD source archives in station number order, no observation selection."""

import concurrent.futures
import re
import time
import urllib.request
import zipfile
from pathlib import Path

CACHE = Path(__file__).resolve().parents[3] / "tmp/e269-dwd"
URL = "https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/wind/historical/"


def files():
    CACHE.mkdir(parents=True, exist_ok=True)
    index = CACHE / "index.html"
    if not index.exists():
        index.write_bytes(urllib.request.urlopen(URL, timeout=30).read())
    return sorted(set(re.findall(r"10minutenwerte_wind_\d{5}_20200101_20251231_hist\.zip", index.read_text("utf8"))))


def fetch(name):
    path = CACHE / name
    if path.exists() and zipfile.is_zipfile(path):
        return True
    for attempt in range(3):
        try:
            with urllib.request.urlopen(URL + name, timeout=25) as f:
                data = f.read()
            tmp = path.with_suffix(".part")
            tmp.write_bytes(data)
            if zipfile.is_zipfile(tmp):
                tmp.replace(path)
                return True
        except OSError as exc:
            if attempt == 2:
                print(name, str(exc), flush=True)
        time.sleep(1 + attempt)
    return False


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for i, ok in enumerate(pool.map(fetch, files()[:160]), 1):
            if i % 20 == 0:
                print(i, len(list(CACHE.glob("*.zip"))), flush=True)
