"""Acquire and hash the official UCI 322 ZIP locally. No extraction to disk."""

import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "tmp" / "uci-322"
ARCHIVE = DATA / "uci-322.zip"
PIN = DATA / "sources.json"
URL = "https://archive.ics.uci.edu/static/public/322/gas+sensor+array+under+dynamic+gas+mixtures.zip"
NAMES = ("ethylene_CO.txt", "ethylene_methane.txt")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(path):
    result = {"archive": digest(path), "url": URL, "files": {}}
    with ZipFile(path) as z:
        for name in NAMES:
            candidates = [m for m in z.infolist() if Path(m.filename).name.lower() == name.lower()]
            if len(candidates) != 1:
                raise ValueError(f"{name}: ambiguous UCI archive: {z.namelist()[:10]}")
            item = candidates[0]
            if not 400_000_000 < item.file_size < 800_000_000:
                raise ValueError("unexpected data size")
            with z.open(item) as raw:
                filehash = hashlib.file_digest(raw, "sha256").hexdigest()
            result["files"][name] = {
                "member": item.filename,
                "sha256": filehash,
                "crc": item.CRC,
                "size": item.file_size,
            }
    return result


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    if not ARCHIVE.exists():
        with tempfile.TemporaryDirectory(dir=DATA) as d:
            target = Path(d) / "input.zip"
            with urlopen(URL, timeout=150) as r, target.open("xb") as file:
                shutil.copyfileobj(r, file, 1 << 20)
            print(json.dumps({"bytes": target.stat().st_size}), flush=True)
            data = manifest(target)
            target.rename(ARCHIVE)
    else:
        data = manifest(ARCHIVE)
    if not PIN.exists():
        with PIN.open("x", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
    if data != json.loads(PIN.read_bytes()):
        raise ValueError("UCI data drift")
    print(json.dumps(data))


if __name__ == "__main__":
    main()
