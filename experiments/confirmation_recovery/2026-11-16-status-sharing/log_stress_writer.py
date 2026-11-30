"""Separate scratch writer: frozen os.replace bookkeeping followed by JSONL append."""

import argparse
import json
import os
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
args = parser.parse_args()
directory = args.directory.resolve()
assert directory.is_relative_to(Path(__file__).resolve().parent / "scratch")
target = directory / "status.json"
progress = directory / "progress.log"


def wait(name):
    deadline = time.monotonic() + 15
    while not (directory / name).exists():
        if time.monotonic() > deadline:
            raise TimeoutError(name)
        time.sleep(0.01)


for seq in range(1, 222):
    record = {
        "completed": seq,
        "total": 221,
        "state": "complete" if seq == 221 else "computing",
        "workers": 3,
        "updated": "scratch-" + chr(0x41F) + str(seq),
        "error": None,
    }
    # Same write/replace sequence as frozen confirmation_runner.atomic_json.
    temporary = target.with_suffix(f".{os.getpid()}.tmp")
    temporary.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temporary, target)
    encoded = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    if seq == 1:
        split = encoded.index(chr(0x41F).encode("utf-8")) + 1
        with progress.open("ab", buffering=0) as stream:
            stream.write(encoded[:split])
            (directory / "half_utf8.ready").touch()
            wait("half_utf8.release")
            stream.write(encoded[split:])
            (directory / "full_json.ready").touch()
            wait("full_json.release")
            stream.write(b"\n")
    else:
        with progress.open("ab") as stream:
            stream.write(encoded + b"\n")
    time.sleep(0.005)
print(
    json.dumps(
        {
            "atomic_replacements": 221,
            "complete_json_lines_appended": 221,
            "final_completed": 221,
            "writer_winerrors": 0,
            "success": True,
        }
    )
)
