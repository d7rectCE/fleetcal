"""Read a checked subset of the MIMII DG gearbox ZIP without a full download."""

import argparse
import io
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from ipaddress import IPv4Address
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SIZE = 946_394_433
CHUNK = 1 << 23
CACHE = ROOT / "input" / "ranges"
DOWNLOAD = "https://zenodo.org/records/6529888/files/gearbox.zip?download=1"
ALT = "https://zenodo.org/api/records/6529888/files/gearbox.zip/content"
HEADER = re.compile(rb"\n206 bytes (\d+)-(\d+)/(\d+)$")


def fetch(offset):
    stop = min(SIZE, offset + CHUNK)
    name = CACHE / f"{offset}.bin"
    CACHE.mkdir(parents=True, exist_ok=True)
    if name.is_file() and name.stat().st_size == stop - offset:
        return name
    temporary = name.with_suffix(".part")
    saved = temporary.stat().st_size if temporary.exists() else 0
    if saved > stop - offset:
        raise OSError(f"Invalid partial cache length: {name.name}")
    position = offset + saved
    while position < stop:
        end = stop if position == offset else min(stop, position + (1 << 20))
        data = receive(position, end)
        with temporary.open("ab") as stream:
            stream.write(data)
        position += len(data)
    temporary.replace(name)
    return name


def receive(position, end):
    address = os.environ.get("FLEETCAL_MIMII_RESOLVE")
    resolver = ["--resolve", f"zenodo.org:443:{IPv4Address(address)}"] if address else []
    for url in (ALT, DOWNLOAD, ALT):
        response = subprocess.run(
            [
                "curl.exe",
                "--ipv4",
                *resolver,
                "-fsSL",
                "--connect-timeout",
                "12",
                "--max-time",
                "28",
                "-r",
                f"{position}-{end - 1}",
                "-w",
                "\n%{http_code} %header{content-range}",
                url,
            ],
            capture_output=True,
            check=False,
        )
        match = HEADER.search(response.stdout)
        if (
            match
            and response.returncode in (0, 18, 28)
            and tuple(map(int, match.groups())) == (position, end - 1, SIZE)
            and 0 < match.start() <= end - position
        ):
            return response.stdout[: match.start()]
    if end - position > 1 << 20:
        return receive(position, min(end, position + (1 << 20)))
    raise OSError(f"MIMII range {position}–{end}: {response.stderr.decode(errors='replace')[:200]}")


class Remote(io.RawIOBase):
    position = 0

    def tell(self):
        return self.position

    def seekable(self):
        return True

    def seek(self, value, origin=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.position, io.SEEK_END: SIZE}[origin]
        self.position = base + value
        return self.position

    def read(self, size=-1):
        until = SIZE if size == -1 else min(SIZE, self.position + size)
        result = io.BytesIO()
        while self.position < until:
            first = self.position // CHUNK * CHUNK
            end = min(until, first + CHUNK)
            with fetch(first).open("rb") as stream:
                stream.seek(self.position - first)
                result.write(stream.read(end - self.position))
            self.position = end
        return result.getvalue()


def choose(archive):
    candidates = {}
    pattern = re.compile(r"section_(00|01|02)_(source|target)_(train|test)_(normal|anomaly)_")
    for item in archive.infolist():
        path = Path(item.filename)
        if path.suffix.lower() != ".wav":
            continue
        match = pattern.search(path.name)
        if match is None:
            raise ValueError(f"Unrecognized dataset name: {path.name}")
        candidates.setdefault(match.groups(), []).append(item)
    selected = []
    for key, items in sorted(candidates.items()):
        _section, domain, split, _label = key
        if split == "train" and domain == "source":
            samples = sorted(items, key=lambda x: x.filename)
            items = [samples[i * len(samples) // 192] for i in range(192)]
        selected.extend(items)
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--section", choices=("00", "01", "02"))
    args = parser.parse_args()
    with ZipFile(Remote()) as archive:
        members = choose(archive)
        if args.section:
            members = [item for item in members if f"section_{args.section}_" in Path(item.filename).name]
        if args.list:
            for entry in members[:8]:
                print(entry.filename, entry.file_size)
            print("Known selection contains", len(members), "wav files")
            return
        ranges = {
            begin
            for info in members
            for begin in range(
                info.header_offset // CHUNK * CHUNK,
                min(SIZE, info.header_offset + info.compress_size + 4096),
                CHUNK,
            )
        }
        errors = []
        with ThreadPoolExecutor(max_workers=4) as executor:
            tasks = [executor.submit(fetch, position) for position in sorted(ranges)]
            for completed, future in enumerate(as_completed(tasks), 1):
                try:
                    future.result()
                except OSError as error:
                    print(str(error), flush=True)
                    errors.append(error)
                if completed % 12 == 0 or completed == len(ranges):
                    print(f"{completed}/{len(ranges)} ranges, {len(errors)} unresolved", flush=True)
        if errors:
            raise SystemExit(1)
        out = ROOT / "input" / "audio"
        out.mkdir(parents=True, exist_ok=True)
        for info in members:
            data = archive.read(info)
            file = out / Path(info.filename).name
            temp = file.with_suffix(".part")
            temp.write_bytes(data)
            temp.replace(file)
    print(f"{len(members)} WAV files with valid member CRC", flush=True)


if __name__ == "__main__":
    main()
