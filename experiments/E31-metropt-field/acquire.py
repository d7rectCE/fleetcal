"""Download and verify the published MetroPT v1 CSV, resuming partial transfers."""

import argparse
import hashlib
import subprocess
from pathlib import Path

INPUT = Path(__file__).resolve().parent / "input"
SOURCE = "https://zenodo.org/records/6854240/files/dataset_train.csv?download=1"
CSV = INPUT / "dataset_train.csv"
SIZE = 1_646_201_046
MD5 = "83c713c0f8a6c2f24418cca999b2a8eb"


def verify(path):
    if path.stat().st_size != SIZE:
        raise ValueError(f"unexpected size for {path.name}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "md5").hexdigest() != MD5:
            raise ValueError(f"unexpected published checksum for {path.name}")


def download(attempts):
    part = CSV.with_suffix(".csv.part")
    for _ in range(attempts):
        length = part.stat().st_size if part.exists() else 0
        if length >= SIZE:
            break
        print(f"Zenodo: requesting bytes from {length:,} of {SIZE:,}", flush=True)
        result = subprocess.run(
            [
                "curl",
                "--silent",
                "--show-error",
                "--fail",
                "--location",
                "--continue-at",
                "-",
                "--connect-timeout",
                "30",
                "--speed-limit",
                "4096",
                "--speed-time",
                "90",
                "--max-time",
                "1200",
                "--output",
                str(part),
                SOURCE,
            ],
            check=False,
        )
        if result.returncode not in (0, 5, 6, 7, 18, 28, 35, 52, 55, 56):
            raise RuntimeError(f"Zenodo transfer exited with curl status {result.returncode}")
    if not part.exists() or part.stat().st_size < SIZE:
        raise RuntimeError("Zenodo transfer is incomplete; rerunning resumes the saved bytes")
    verify(part)
    part.replace(CSV)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempts", type=int, default=5)
    args = parser.parse_args()
    if args.attempts < 1:
        parser.error("--attempts must be positive")
    INPUT.mkdir(parents=True, exist_ok=True)
    if CSV.exists():
        verify(CSV)
    else:
        download(args.attempts)
    print(f"MetroPT v1: {SIZE:,} bytes, published MD5 verified", flush=True)


if __name__ == "__main__":
    main()
