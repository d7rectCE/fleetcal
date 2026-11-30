"""Verify canonical MetroPT byte ranges and extract predeclared incident intervals."""

import argparse
import hashlib
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

INPUT = Path(__file__).resolve().parent / "input"
SIZE = 1_646_201_046
URLS = (
    "https://zenodo.org/records/7766691/files/dataset_train.csv?download=1",
    "https://zenodo.org/records/6854240/files/dataset_train.csv?download=1",
)
PART = 256 * 1024
DATA_LIMIT = 5 * 1024**2


def fetch(bounds):
    begin, end = bounds
    key = f"{begin}-{end}"
    root = INPUT / "ranges"
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{key}.bin"
    manifest = root / f"{key}.json"
    size = end - begin + 1
    expected = f"bytes {begin}-{end}/{SIZE}"
    if path.exists() and manifest.exists():
        saved = json.loads(manifest.read_text(encoding="utf-8"))
        content = path.read_bytes()
        if (
            len(content) == size
            and saved["content_range"] == expected
            and saved["sha256"] == hashlib.sha256(content).hexdigest()
        ):
            return content, saved
    errors = []
    with TemporaryDirectory() as folder:
        header = Path(folder) / "headers"
        for endpoint in URLS:
            url = f"{endpoint}&span={key}"
            completed = subprocess.run(
                [
                    "curl",
                    "--fail",
                    "--silent",
                    "--show-error",
                    "--location",
                    "--range",
                    key,
                    "--max-filesize",
                    str(size),
                    "--max-time",
                    "45",
                    "--connect-timeout",
                    "15",
                    "--dump-header",
                    str(header),
                    url,
                ],
                capture_output=True,
                check=False,
            )
            if completed.returncode:
                errors.append(f"{endpoint}: curl {completed.returncode}")
                continue
            content = completed.stdout
            headers = header.read_text(encoding="latin-1")
            ranges = re.findall(r"^content-range:\s*([^\r\n]+)", headers, re.MULTILINE | re.IGNORECASE)
            if len(content) != size or not ranges or ranges[-1].strip().lower() != expected:
                errors.append(f"{endpoint}: inconsistent Content-Range or response length")
                continue
            statement = {"url": url, "content_range": expected, "sha256": hashlib.sha256(content).hexdigest()}
            path.write_bytes(content)
            manifest.write_text(json.dumps(statement, indent=2) + "\n", encoding="utf-8")
            return content, statement
    raise RuntimeError(f"failed to retrieve {key}: " + "; ".join(errors))


def records(payload):
    rows = payload.split(b"\n")[1:-1]
    stamps = [row[:19].decode("ascii") for row in rows]
    if not rows or len(stamps[0]) != 19:
        raise ValueError("no complete rows in verified response")
    time = pd.DatetimeIndex(pd.to_datetime(stamps, format="%Y-%m-%d %H:%M:%S"))
    if not time.is_monotonic_increasing or time.has_duplicates:
        raise ValueError("response timestamp sequence is nonmonotone or repeated")
    return rows, time


def interval(event):
    from replay import event_blocks

    begin, end = event_blocks()[event - 1]
    return begin - pd.Timedelta(seconds=140), end


def collect(event, begin, end):
    offsets = [(left, min(left + PART - 1, end)) for left in range(begin, end + 1, PART)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        parts = list(pool.map(fetch, offsets))
    output, time = records(b"".join(data for data, _ in parts))
    a, b = interval(event)
    print(f"event {event}: enclosing reply timestamps {time[0]} .. {time[-1]}", flush=True)
    if time[0] >= a or time[-1] < b:
        raise ValueError(f"range needs observations outside the scheduled interval {a} .. {b}")
    mask = (time >= a) & (time < b)
    payload = b"".join(row + b"\n" for row, keep in zip(output, mask, strict=True) if keep)
    path = INPUT / f"incident-{event}.csv"
    path.write_bytes(payload)
    meta = {
        "event": event,
        "start": a.isoformat(),
        "stop": b.isoformat(),
        "left_bracket": time[0].isoformat(),
        "right_bracket": time[-1].isoformat(),
        "observations": int(mask.sum()),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "parts": [statement for _, statement in parts],
    }
    path.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"event {event}: {int(mask.sum()):,} observations checked and archived", flush=True)


def verify_slice(event, begin, end):
    path = INPUT / f"incident-{event}.csv"
    meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    if (
        meta["start"] != begin.isoformat()
        or meta["stop"] != end.isoformat()
        or pd.Timestamp(meta["left_bracket"]) >= begin
        or pd.Timestamp(meta["right_bracket"]) < end
        or hashlib.sha256(path.read_bytes()).hexdigest() != meta["sha256"]
    ):
        raise ValueError(f"missing or corrupt acquisition for incident {event}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--probe", type=int, help="only inspect timestamps near one byte offset")
    actions.add_argument("--event", type=int, choices=(1, 2, 3), help="extract the fixed interval for one event")
    parser.add_argument("--bytes", nargs=2, type=int, metavar=("FIRST", "LAST"))
    args = parser.parse_args()
    if args.probe is not None:
        if args.bytes or not 0 <= args.probe < SIZE - 4095:
            parser.error("--probe requires a 4096-byte span inside the published object")
        payload, _ = fetch((args.probe, args.probe + 4095))
        _, time = records(payload)
        print(f"{args.probe}: {time[0]} .. {time[-1]}", flush=True)
        return
    if (
        not args.bytes
        or not 0 <= args.bytes[0] < args.bytes[1] < SIZE
        or args.bytes[1] - args.bytes[0] + 1 > DATA_LIMIT
    ):
        parser.error("an event must be enclosed by a valid byte interval of at most 5 MiB")
    collect(args.event, *args.bytes)


if __name__ == "__main__":
    main()
