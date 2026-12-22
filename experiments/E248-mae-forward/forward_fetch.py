"""Sequential, resumable public BMRS GETs. No operator data or credentials."""

import gzip
import hashlib
import http.client
import json
import time
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, build_opener

from forward_gate import gate
from forward_grid import CACHE, DAY, RAW, deadline, stop
from schedule import RIGHTS, check, encode, iso, read, save, sha, utc


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def parse(req, body):
    data = json.loads(body, parse_float=Decimal)["data"]
    check(isinstance(data, list), "missing data array")
    start = utc(req["date"] + "T00:00Z")
    for r in data:
        check(r["dataset"] == req["dataset"] and start <= utc(r["publishTime"]) <= start + DAY, "dataset or UTC date")
        utc(r["startTime"])
    return data


def records(meta):
    path = CACHE / meta["file"]
    check(sha(path) == meta["gz_sha256"] and path.stat().st_size == meta["gz_bytes"], "compressed body")
    raw = gzip.decompress(path.read_bytes())
    check(hashlib.sha256(raw).hexdigest() == meta["sha256"] and len(raw) == meta["raw_bytes"], "raw body")
    data = parse(meta, raw)
    check(len(data) == meta["rows"], "record count")
    return data


def wait(seconds):
    end = time.monotonic() + seconds
    while (rest := end - time.monotonic()) > 0:
        deadline()
        time.sleep(min(rest, 2))


def delay(attempt, header):
    base = min(120, 2**attempt)
    if header:
        try:
            return max(
                base,
                int(header)
                if header.isdecimal()
                else (parsedate_to_datetime(header) - datetime.now(UTC)).total_seconds(),
            )
        except (ValueError, TypeError, OverflowError):
            pass
    return base


def fetch(req, dest, info, opener):
    attempts = []
    for j in range(1, 10):
        deadline()
        start = datetime.now(UTC)
        header = None
        try:
            with opener.open(req["url"], timeout=45) as response:
                check(response.status == 200 and response.url == req["url"], "HTTP status or URL")
                raw = response.read(12_000_001)
                received = datetime.now(UTC)
                stamp = response.headers.get("Date")
            check(len(raw) <= 12_000_000, "oversized response")
            data = parse(req, raw)
        except HTTPError as exc:
            with exc:
                if exc.code not in (408, 425, 429, 500, 502, 503, 504):
                    raise
                message = f"HTTP {exc.code}"
                header = exc.headers.get("Retry-After")
        except (URLError, OSError, http.client.HTTPException, ValueError, KeyError) as exc:
            message = f"{type(exc).__name__}: {exc}"
        else:
            body = gzip.compress(raw, compresslevel=5, mtime=0)
            meta = {
                **req,
                "rights": RIGHTS,
                "requested": iso(start),
                "downloaded": iso(received),
                "duration_us": (received - start) // timedelta(microseconds=1),
                "http_date": stamp,
                "status": 200,
                "attempts_before_success": attempts,
                "rows": len(data),
                "file": dest.name,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "raw_bytes": len(raw),
                "gz_bytes": len(body),
                "gz_sha256": hashlib.sha256(body).hexdigest(),
                "pilot": sha(RAW / "pilot.json"),
            }
            # Fully write both temporary files before promoting either.
            tmp = dest.with_suffix(".pending")
            tmpmeta = info.with_suffix(".pending-meta")
            tmp.write_bytes(body)
            tmpmeta.write_bytes(encode(meta))
            tmp.replace(dest)
            tmpmeta.replace(info)
            return meta
        pause = delay(j, header)
        attempts.append({"requested": iso(start), "error": message, "pause_s": pause})
        print(dest.name, message, pause, flush=True)
        if j < 9:
            wait(pause)
    failure = {"request": req, "attempts": attempts, "ended": iso(datetime.now(UTC))}
    (CACHE / ("failure-" + dest.stem + ".json")).write_bytes(encode(failure))
    raise RuntimeError(f"No response for {dest.name}, retry missing files only")


def inventory(verify=False):
    queries = gate(verify)
    if not verify:
        CACHE.mkdir(parents=True, exist_ok=True)
    opener = None
    items = []
    earliest = t0 = time.monotonic()
    size = 0
    pin = sha(RAW / "pilot.json")
    for i, req in enumerate(queries, 1):
        stop()
        dest = CACHE / (req["dataset"] + "-" + req["date"] + ".json.gz")
        info = dest.with_suffix(".meta")
        if verify or info.exists():
            meta = read(info)
        elif dest.exists():
            pending = info.with_suffix(".pending-meta")
            meta = read(pending)
            check(meta["gz_sha256"] == sha(dest), "incomplete write")
            pending.replace(info)
        else:
            wait(max(0, earliest - time.monotonic()))
            if opener is None:
                opener = build_opener(NoRedirect())
            earliest = time.monotonic() + 0.5
            meta = fetch(req, dest, info, opener)
        check(
            all(meta[k] == v for k, v in req.items())
            and meta["status"] == 200
            and meta["pilot"] == pin
            and meta["file"] == dest.name
            and meta["rights"] == RIGHTS,
            "request or pilot mismatch",
        )
        check(utc(meta["requested"]) <= utc(meta["downloaded"]), "download order")
        check(
            meta["duration_us"] == (utc(meta["downloaded"]) - utc(meta["requested"])) // timedelta(microseconds=1),
            "duration",
        )
        check(info.read_bytes() == encode(meta), "metadata mismatch")
        records(meta)
        items.append(meta)
        size += meta["gz_bytes"]
        check(size < 55_000_000, "cache budget")
        if i % 16 == 0 or i == 1:
            print("verified", i, "of", len(queries), size, "bytes", round(time.monotonic() - t0, 1), "s", flush=True)
    digest = save(CACHE / "index.json", encode({"rights": RIGHTS, "pilot_sha256": pin, "items": items}), verify)
    print("inventory", digest, flush=True)
    return items


if __name__ == "__main__":
    inventory()
