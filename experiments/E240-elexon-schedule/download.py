"""Frozen E240 input inventory. No HTTP on verification or before the three pilot logs."""

import argparse
import gzip
import hashlib
import http.client
import json
import time
from datetime import UTC, datetime
from decimal import Decimal
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from preflight import gate
from schedule import (
    CACHE,
    CALENDAR,
    DAY,
    RAW,
    RIGHTS,
    check,
    encode,
    iso,
    read,
    requests_for,
    save,
    sha,
    stop,
    utc,
)


def now():
    return datetime.now(UTC)


def elapsed_retry(value, attempt):
    seconds = min(120, 2**attempt)
    if value:
        try:
            delay = int(value) if value.isdecimal() else (parsedate_to_datetime(value) - now()).total_seconds()
            seconds = max(seconds, delay)
        except (ValueError, TypeError, OverflowError):
            pass
    return seconds


def pause(delay):
    end = time.monotonic() + delay
    while (remaining := end - time.monotonic()) > 0:
        stop()
        time.sleep(min(2, remaining))


def parse(req, body):
    data = json.loads(body, parse_float=Decimal)
    check(isinstance(data, dict) and isinstance(data.get("data"), list), "missing data array")
    result = data["data"]
    start = utc(req["date"] + "T00:00Z")
    for row in result:
        check(
            row["dataset"] == req["dataset"] and start <= utc(row["publishTime"]) <= start + DAY,
            "wrong dataset or publication window",
        )
        utc(row["startTime"])
    return result


def cache_path(req):
    return CACHE / (req["dataset"] + "-" + req["date"] + ".json.gz")


def fetch(req):
    path = cache_path(req)
    errors = []
    for attempt in range(1, 10):
        stop()
        wait = None
        started = now()
        try:
            with urlopen(req["url"], timeout=45) as r:
                check(r.status == 200 and r.url == req["url"], "unexpected HTTP response")
                body = r.read()
                received = now()
                http_date = r.headers.get("Date")
            rows = parse(req, body)
        except HTTPError as exc:
            with exc:
                if exc.code not in (408, 425, 429, 500, 502, 503, 504):
                    raise
                wait = exc.headers.get("Retry-After")
                error = f"HTTP {exc.code}"
        except (URLError, OSError, http.client.HTTPException, ValueError, KeyError) as exc:
            error = type(exc).__name__ + ": " + str(exc)
        else:
            compressed = gzip.compress(body, compresslevel=5, mtime=0)
            meta = {
                **req,
                "file": path.name,
                "requested": iso(started),
                "downloaded": iso(received),
                "http_date": http_date,
                "status": 200,
                "retries": errors,
                "rows": len(rows),
                "raw_bytes": len(body),
                "gz_bytes": len(compressed),
                "sha256": hashlib.sha256(body).hexdigest(),
                "gz_sha256": hashlib.sha256(compressed).hexdigest(),
                "pilot_sha256": sha(RAW / "pilot.json"),
            }
            save(path, compressed)
            save(path.with_suffix(".meta"), encode(meta))
            return meta
        delay = elapsed_retry(wait, attempt)
        errors.append({"requested": iso(started), "error": error, "retry_after_s": delay})
        print(path.name, error, "retry", delay, flush=True)
        if attempt < 9:
            pause(delay)
    raise RuntimeError(f"No validated response for {req['url']}. Transport is not a missing value.")


def records(meta):
    path = cache_path(meta)
    check(
        path.name == meta["file"] and sha(path) == meta["gz_sha256"] and path.stat().st_size == meta["gz_bytes"],
        path.name,
    )
    body = gzip.decompress(path.read_bytes())
    check(hashlib.sha256(body).hexdigest() == meta["sha256"] and len(body) == meta["raw_bytes"], "raw bytes")
    rows = parse(meta, body)
    check(len(rows) == meta["rows"], "row count")
    return rows


def inventory(verify=False):
    gate(verify)
    if not verify:
        CACHE.mkdir(parents=True, exist_ok=True)
    pilot = sha(RAW / "pilot.json")
    queries = [req for d in CALENDAR for req in requests_for(d)]
    check(len({q["url"] for q in queries}) == len(queries) == 512, "expected calendar")
    items = []
    start = time.monotonic()
    next_call = start
    for i, req in enumerate(queries, 1):
        stop()
        path = cache_path(req)
        info = path.with_suffix(".meta")
        if verify or info.exists():
            meta = read(info)
            records(meta)
        else:
            check(not path.exists(), "orphaned gzip, inspect before requesting")
            pause(max(0, next_call - time.monotonic()))
            next_call = time.monotonic() + 0.5
            meta = fetch(req)
            records(meta)
        check(
            all(meta[k] == v for k, v in req.items()) and meta["status"] == 200 and meta["pilot_sha256"] == pilot,
            "request or pilot mismatch",
        )
        check(utc(meta["requested"]) <= utc(meta["downloaded"]), "retrieval timestamps")
        items.append(meta)
        if i % 32 == 0 or i == 1:
            size = sum(x["gz_bytes"] for x in items)
            check(size < 172_000_000, "insufficient space for results")
            print("verified", i, "of", len(queries), size, "bytes", round(time.monotonic() - start, 1), "s", flush=True)
    index = {"rights": RIGHTS, "pilot_sha256": pilot, "items": items}
    h = save(CACHE / "index.json", encode(index), verify)
    print("inventory", h, flush=True)
    return items


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-only", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.pilot_only:
        gate(args.verify)
    else:
        inventory(args.verify)
