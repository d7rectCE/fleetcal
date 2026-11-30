"""Read selected records from the pinned CARE v6 ZIP using verified byte ranges."""

import argparse
import io
import re
import subprocess
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://zenodo.org/api/records/15846963/files/CARE_To_Compare.zip/content"
SIZE = 5_503_439_673
BLOCK = 1 << 23
RANGE = re.compile(rb"\n206 bytes (\d+)-(\d+)/(\d+)$")


class RemoteZip(io.RawIOBase):
    def __init__(self):
        self.position = 0
        self.cache = ROOT / "input" / f"care-ranges-{BLOCK}"
        self.cache.mkdir(parents=True, exist_ok=True)

    def tell(self):
        return self.position

    def seekable(self):
        return True

    def readable(self):
        return True

    def seek(self, offset, whence=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.position, io.SEEK_END: SIZE}[whence]
        self.position = max(0, base + offset)
        return self.position

    def read(self, size=-1):
        stop = SIZE if size == -1 else min(SIZE, self.position + size)
        content = io.BytesIO()
        while self.position < stop:
            start = self.position // BLOCK * BLOCK
            end = min(start + BLOCK, SIZE) - 1
            block = self.ensure_range(start)
            with block.open("rb") as stream:
                stream.seek(self.position - start)
                yield_count = min(stop - self.position, end + 1 - self.position)
                data = stream.read(yield_count)
            self.position += len(data)
            content.write(data)
        return content.getvalue()

    def ensure_range(self, start):
        end = min(start + BLOCK, SIZE) - 1
        block = self.cache / f"{start}.bin"
        if not block.exists() or block.stat().st_size != end - start + 1:
            fetch(start, end, block)
        return block


def fetch(start, end, block):
    public = "https://zenodo.org/records/15846963/files/CARE_To_Compare.zip?download=1"
    for link in (URL, public, URL):
        attempt = subprocess.run(
            [
                "curl.exe",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--range",
                f"{start}-{end}",
                "--connect-timeout",
                "12",
                "--max-time",
                "85",
                "--write-out",
                "\n%{http_code} %header{content-range}",
                link,
            ],
            capture_output=True,
            check=False,
        )
        bounds = RANGE.search(attempt.stdout)
        if attempt.returncode == 0 and bounds and tuple(map(int, bounds.groups())) == (start, end, SIZE):
            if bounds.start() != end - start + 1:
                raise OSError("CARE response length disagrees with Content-Range")
            part = block.with_suffix(".part")
            part.write_bytes(attempt.stdout[: bounds.start()])
            part.replace(block)
            return
    raise OSError(f"Unable to verify CARE bytes {start}–{end}: {attempt.stderr.decode(errors='replace')}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("members", nargs="*")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    remote = RemoteZip()
    with zipfile.ZipFile(remote) as archive:
        if not args.members:
            for item in archive.infolist():
                print(f"{item.filename}\t{item.file_size}\t{item.compress_size}\t{item.CRC:08x}")
            return
        entries = [archive.getinfo(name) for name in args.members]
        if args.workers > 1:
            ranges = {
                begin
                for info in entries
                for begin in range(
                    info.header_offset // BLOCK * BLOCK,
                    min(SIZE, info.header_offset + info.compress_size + 4096),
                    BLOCK,
                )
            }
            with ThreadPoolExecutor(max_workers=args.workers) as executor:
                for _ in executor.map(remote.ensure_range, sorted(ranges)):
                    pass
        for info in entries:
            name = info.filename
            if info.is_dir():
                raise ValueError(f"Select a file: {name}")
            relative = Path(name).relative_to("CARE_To_Compare")
            target = ROOT / "input" / "care" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            # ZipFile.read verifies the member CRC from the central directory.
            data = archive.read(info)
            part = target.with_suffix(target.suffix + ".part")
            part.write_bytes(data)
            part.replace(target)
            print(target.name, info.file_size, f"{info.CRC:08x}", flush=True)


if __name__ == "__main__":
    main()
