"""Sequential BMRS requests after the synthetic gate. Do not fetch on --verify."""

import gzip
import hashlib
import http.client
import json
import time
from datetime import UTC, datetime
from decimal import Decimal
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from gap_grid import CACHE, CODE, NIGHT, OLD, RAW, check, iso, requests, stop, utc
from pilot import gate
from schedule import CALENDAR, DAY, RIGHTS, encode, read, requests_for, save, sha


def parse(req, body):
    payload = json.loads(body, parse_float=Decimal)
    check(isinstance(payload, dict) and isinstance(payload.get("data"), list), "missing data array")
    start = utc(req["date"] + "T00:00Z")
    for r in payload["data"]:
        check(r["dataset"] == req["dataset"] and start <= utc(r["publishTime"]) <= start + DAY, "dataset or UTC date")
        utc(r["startTime"])
    return payload["data"]


def now():
    return datetime.now(UTC)


def pause(delay):
    end = time.monotonic() + delay
    while (rest := end - time.monotonic()) > 0:
        stop()
        time.sleep(min(rest, 2))


def path_for(req):
    return CACHE / (req["dataset"] + "-" + req["date"] + ".json.gz")


def fetch(req):
    from email.utils import parsedate_to_datetime

    attempts = []
    for i in range(1, 10):
        stop()
        start = now()
        retry_after = None
        try:
            with urlopen(req["url"], timeout=45) as response:
                check(response.status == 200 and response.url == req["url"], "unexpected HTTP response")
                raw = response.read()
                received = now()
                stamp = response.headers.get("Date")
            rows = parse(req, raw)
        except HTTPError as exc:
            with exc:
                if exc.code not in (408, 425, 429, 500, 502, 503, 504):
                    raise
                message = f"HTTP {exc.code}"
                retry_after = exc.headers.get("Retry-After")
        except (URLError, OSError, http.client.HTTPException, ValueError, KeyError) as exc:
            message = type(exc).__name__ + ": " + str(exc)
        else:
            dest = path_for(req)
            blob = gzip.compress(raw, compresslevel=5, mtime=0)
            meta = {
                **req,
                "requested": iso(start),
                "downloaded": iso(received),
                "http_date": stamp,
                "status": 200,
                "attempts_before_success": attempts,
                "rows": len(rows),
                "file": dest.name,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "raw_bytes": len(raw),
                "gz_bytes": len(blob),
                "gz_sha256": hashlib.sha256(blob).hexdigest(),
                "pilot": sha(RAW / "pilot.json"),
            }
            save(dest, blob)
            save(dest.with_suffix(".meta"), encode(meta))
            return meta
        delay = min(120, 2**i)
        if retry_after:
            try:
                delay = max(
                    delay,
                    int(retry_after)
                    if retry_after.isdecimal()
                    else (parsedate_to_datetime(retry_after) - now()).total_seconds(),
                )
            except (TypeError, ValueError, OverflowError):
                pass
        attempts.append({"requested": iso(start), "error": message, "pause_s": delay})
        print(path_for(req).name, message, delay, flush=True)
        if i < 9:
            pause(delay)
    raise RuntimeError(f"No validated response for {req['url']}. Resume the missing requests.")


def records(meta):
    path = path_for(meta)
    check(
        path.name == meta["file"] and sha(path) == meta["gz_sha256"] and path.stat().st_size == meta["gz_bytes"],
        path.name,
    )
    raw = gzip.decompress(path.read_bytes())
    check(hashlib.sha256(raw).hexdigest() == meta["sha256"] and len(raw) == meta["raw_bytes"], "uncompressed bytes")
    rows = parse(meta, raw)
    check(len(rows) == meta["rows"], "row count")
    return rows


def inventory(verify=False):
    gate(verify)
    if not verify:
        CACHE.mkdir(parents=True, exist_ok=True)
    old = {q["url"] for day in CALENDAR for q in requests_for(day)}
    queries = list(requests())
    check(len(queries) == len({q["url"] for q in queries} - old) == 272, "request overlap")
    items = []
    earliest = time.monotonic()
    t0 = earliest
    pilot = sha(RAW / "pilot.json")
    for i, req in enumerate(queries, 1):
        stop()
        path = path_for(req)
        info = path.with_suffix(".meta")
        if verify or info.exists():
            meta = read(info)
        else:
            check(not path.exists(), "orphaned gzip, inspect before requesting")
            pause(max(0, earliest - time.monotonic()))
            earliest = time.monotonic() + 0.5
            meta = fetch(req)
        check(
            all(meta[k] == v for k, v in req.items()) and meta["status"] == 200 and meta["pilot"] == pilot,
            "request or pilot mismatch",
        )
        check(utc(meta["requested"]) <= utc(meta["downloaded"]), "download order")
        records(meta)
        items.append(meta)
        if i % 16 == 0 or i == 1:
            size = sum(x["gz_bytes"] for x in items)
            check(size < 60_000_000, "cache budget")
            print("verified", i, "of", len(queries), size, "bytes", round(time.monotonic() - t0, 1), "s", flush=True)
    digest = save(CACHE / "index.json", encode({"rights": RIGHTS, "pilot_sha256": pilot, "items": items}), verify)
    print("inventory", digest, flush=True)
    return items


def previous_pins():
    """Only invoked after the gate. Pin journals and verify all historical cache objects in place."""
    step = NIGHT / "step-14.json"
    check(sha(step) == "adee3865a72941c29e552b37bc64fb94fd084fe54c4b66ec428f9d595d6e9a18", "step 14")
    pins = read(step)["evidence"]["hashes_relative_to_workspace"]
    checked = {step.relative_to(CODE.parent).as_posix(): sha(step)}
    index = CODE.parent / "tmp/elexon-forecast/index.json"
    manifest = OLD / "results/manifest.json"
    for p in (manifest, index, OLD / "results/protocol.md"):
        key = p.relative_to(CODE.parent).as_posix()
        check(sha(p) == pins[key], key)
        checked[key] = pins[key]
    outputs = read(manifest)["outputs_sha256"]
    for day in CALENDAR:
        key = f"results/{day}.json.gz"
        check(sha(OLD / key) == outputs[key], key)
        checked[(OLD / key).relative_to(CODE.parent).as_posix()] = outputs[key]
    items = read(index)["items"]
    check(len(items) == 512, "historical inventory")
    for r in items:
        stop()
        path = index.parent / r["file"]
        check(
            sha(path) == r["gz_sha256"]
            and hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest() == r["sha256"],
            "E240 response",
        )
    return checked


if __name__ == "__main__":
    inventory()
