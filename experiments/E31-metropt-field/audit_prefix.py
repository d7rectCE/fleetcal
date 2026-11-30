"""Diagnostic coverage only, using a frozen byte prefix of the published CSV."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from telemetry import RESULTS, bin_telemetry, coverage_audit


def snapshot(source, destination, limit):
    digest = hashlib.sha256()
    remaining = limit
    with source.open("rb") as origin, destination.open("w+b") as output:
        while remaining:
            data = origin.read(min(1024**2, remaining))
            if not data:
                raise ValueError("the requested byte prefix is not yet present")
            digest.update(data)
            output.write(data)
            remaining -= len(data)
        tail = data.rfind(b"\n")
        if tail < 0:
            raise ValueError("cannot locate the final complete CSV row")
        output.truncate(limit - len(data) + tail + 1)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--bytes", type=int, required=True)
    args = parser.parse_args()
    if args.bytes < 1024:
        parser.error("--bytes must include a complete header and rows")
    output = RESULTS / "prefix"
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as scratch:
        prefix = Path(scratch) / "prefix.csv"
        digest = snapshot(args.csv, prefix, args.bytes)
        values, commands, metadata = bin_telemetry(prefix)
    metadata.pop("md5")
    metadata.update(prefix_bytes=args.bytes, prefix_sha256=digest, score_evaluated=False)
    (output / "telemetry.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    np.savez(output / "telemetry-10s.npz", means=values, mode=commands)
    coverage_audit(values, commands).to_csv(output / "coverage.csv", index=False)
    print(f"Diagnostic prefix only: {metadata['rows']:,} rows through {metadata['last']}")


if __name__ == "__main__":
    main()
