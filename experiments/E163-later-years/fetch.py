"""Download four complete turbine exports. No measurements are analysed by this script."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E03-scada-residuals"))
import download


def fetch(row):
    rec, name, n, md5 = row
    print(name, download.download(rec, name, n, md5, directory=HERE / "data"), flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, json.loads((HERE / "archives.json").read_bytes())))
