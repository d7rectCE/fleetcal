"""Download the pinned SCADA inputs from the original Zenodo deposits."""

import argparse
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
CHUNK_SIZE = 16 * 1024 * 1024


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "md5").hexdigest()


def download(record, name, size, checksum, *, directory=None):
    directory = ROOT / "data" if directory is None else directory
    directory.mkdir(exist_ok=True)
    target = directory / name
    if target.exists() and target.stat().st_size == size and digest(target) == checksum:
        return "verified"

    part = target.with_suffix(".zip.part")
    if part.exists() and part.stat().st_size == size and digest(part) == checksum:
        part.replace(target)
        return "recovered"

    urls = (
        f"https://zenodo.org/api/records/{record}/files/{quote(name)}/content",
        f"https://zenodo.org/records/{record}/files/{quote(name)}?download=1",
    )
    if part.exists() and part.stat().st_size >= size:
        part.unlink()
    piece = target.with_suffix(".zip.piece")
    with part.open("ab") as stream:
        start = stream.tell()
        while start < size:
            stop = min(start + CHUNK_SIZE, size)
            for url in (*urls, *urls):
                completed = subprocess.run(
                    [
                        "curl.exe",
                        "--fail",
                        "--silent",
                        "--show-error",
                        "--location",
                        "--connect-timeout",
                        "20",
                        "--max-time",
                        "120",
                        "--range",
                        f"{start}-{stop - 1}",
                        "--write-out",
                        "%{http_code} %header{content-range}",
                        "--output",
                        str(piece),
                        url,
                    ],
                    capture_output=True,
                    check=False,
                )
                expected = f"206 bytes {start}-{stop - 1}/{size}".encode()
                if completed.returncode == 0 and completed.stdout == expected and piece.stat().st_size == stop - start:
                    break
            else:
                raise RuntimeError(f"{name}: cannot retrieve byte range {start}..{stop - 1}")
            with piece.open("rb") as data:
                shutil.copyfileobj(data, stream)
            stream.flush()
            start = stop
            if start < size and start % (128 * 1024 * 1024) == 0:
                print(f"{name}: {start}/{size} bytes", flush=True)

    if digest(part) != checksum:
        raise RuntimeError(f"{name}: downloaded bytes do not match the pinned checksum")
    part.replace(target)
    piece.unlink()
    return "downloaded"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--years", nargs="+", default=["2019", "2020", "2021", "2022"])
    args = parser.parse_args()
    sources = json.loads((ROOT / "archives.json").read_text(encoding="utf-8"))
    downloads = [
        (farm["record"], *entry) for year in args.years for farm in sources.values() for entry in farm["files"][year]
    ]
    errors = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        jobs = {executor.submit(download, *entry): entry[1] for entry in downloads}
        for future in as_completed(jobs):
            name = jobs[future]
            try:
                print(name, future.result(), flush=True)
            except (OSError, RuntimeError) as error:
                print(name, error, flush=True)
                errors.append(name)
    if errors:
        raise SystemExit(f"Failed archives: {', '.join(errors)}")


if __name__ == "__main__":
    main()
