"""Immutable NYISO monthly archives. Keep only the first 30 local days."""

import csv
import hashlib
import io
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "tmp" / "nyiso-e275"
MONTHS = (1, 4, 5, 6, 7, 8, 9, 10, 12)
ZONES = ("CAPITL", "CENTRL", "WEST")
KEYS = [f"{year}{month:02}" for year in range(2014, 2026) for month in MONTHS]
KINDS = ("isolf", "palIntegrated")


def path(key, kind):
    return CACHE / f"{key}01{kind}_csv.zip"


def fetch(job):
    key, kind = job
    file = path(key, kind)
    if file.exists():
        return
    url = f"https://mis.nyiso.com/public/csv/{kind}/{file.name}"
    for i in range(3):
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                body = r.read()
            with ZipFile(io.BytesIO(body)) as z:
                if z.testzip() is not None:
                    raise ValueError("CRC")
            file.write_bytes(body)
            return
        except (OSError, ValueError, BadZipFile) as exc:
            if i == 2:
                print("missing", key, kind, str(exc), flush=True)
            else:
                time.sleep(2 + i)


def download():
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, _ in enumerate(pool.map(fetch, [(k, d) for k in KEYS for d in KINDS]), 1):
            if i % 20 == 0:
                print("archives", i, flush=True)


def read_month(key):
    x = np.full((2, 720, 3), np.nan)
    year, month = key[:4], key[4:]
    for b, kind in enumerate(KINDS):
        with ZipFile(path(key, kind)) as z:
            for day in range(1, 31):
                file = f"{key}{day:02}{kind}.csv"
                lines = z.read(file).decode("utf-8-sig").splitlines()
                prefix = f"{month}/{day:02}/{year} "
                for row in csv.DictReader(lines):
                    stamp = row["Time Stamp"]
                    if not stamp.startswith(prefix):
                        continue
                    if stamp[len(prefix) + 2 :] not in (":00", ":00:00"):
                        raise ValueError("time resolution")
                    h = int(stamp[len(prefix) : len(prefix) + 2])
                    if not 0 <= h < 24:
                        raise ValueError("hour")
                    t = 24 * (day - 1) + h
                    if b == 0:
                        vals = [(j, row[name.title()]) for j, name in enumerate(ZONES)]
                    elif row["Name"] in ZONES:
                        vals = [(ZONES.index(row["Name"]), row["Integrated Load"])]
                    else:
                        continue
                    for j, v in vals:
                        if np.isfinite(x[b, t, j]):
                            raise ValueError("duplicate hour")
                        x[b, t, j] = float(v)
    if not np.isfinite(x).all():
        raise ValueError("incomplete")
    return x[1] - x[0]


def load():
    hashes = {}
    data = {}
    excluded = {}
    for key in KEYS:
        for kind in KINDS:
            p = path(key, kind)
            if p.exists():
                hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
        try:
            data[key] = read_month(key)
        except (ValueError, KeyError, FileNotFoundError) as e:
            excluded[key] = str(e) if not isinstance(e, FileNotFoundError) else "missing archive"
    return data, excluded, hashes


if __name__ == "__main__":
    download()
