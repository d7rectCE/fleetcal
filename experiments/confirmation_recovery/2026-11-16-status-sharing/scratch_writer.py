"""Atomic replacement only within this recovery's scratch directory; no experiment imports."""

import argparse
import json
import os
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--path", type=Path, required=True)
parser.add_argument("--writes", type=int, default=1)
parser.add_argument("--start", type=int, default=1)
args = parser.parse_args()
scratch = Path(__file__).resolve().parent / "scratch"
assert args.path.resolve().is_relative_to(scratch.resolve())
assert 1 <= args.writes <= 200
temporary = args.path.with_suffix(f".{os.getpid()}.tmp")
try:
    for seq in range(args.start, args.start + args.writes):
        temporary.write_text(
            json.dumps(
                {
                    "seq": seq,
                    "state": "computing",
                    "completed": seq,
                    "total": 2400,
                    "workers": 3,
                    "updated": "scratch-only",
                }
            ),
            encoding="utf-8",
        )
        os.replace(temporary, args.path)
        if args.writes > 1:
            time.sleep(0.005)
    print(json.dumps({"writes": args.writes, "last_seq": seq, "success": True}))
except OSError as error:
    print(
        json.dumps(
            {"success": False, "winerror": error.winerror, "errno": error.errno, "exception": type(error).__name__}
        )
    )
    sys.exit(3)
finally:
    if temporary.exists():
        temporary.unlink()
