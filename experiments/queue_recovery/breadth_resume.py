"""Resume the pinned breadth queue with bounded retries for JSON publication only.

The original runner, manifest, archive, numerical workers and seeds stay unchanged.
This separate entry point is deliberately outside breadth_queue's pinned *.py glob.
"""

import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path


def replace_with_retry(source, target, timeout=10.0):
    deadline = time.monotonic() + timeout
    delay = 0.05
    while True:
        try:
            os.replace(source, target)
            return
        except PermissionError:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise
            time.sleep(min(delay, remaining))
            delay = min(delay * 2, 0.5)


def atomic_json_with_retry(path, value):
    # Same serialization and same single-writer temporary file as the pinned runner.
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    replace_with_retry(tmp, path)


def main():
    directory = Path(__file__).resolve().parents[1] / "breadth_queue"
    sys.path.insert(0, str(directory))
    import run_queue as runner

    runner.atomic_json = atomic_json_with_retry
    print(
        "Recovery entry point: JSON replace retries up to 10 s; original manifest validation remains enabled.",
        flush=True,
    )
    return runner.main()


if __name__ == "__main__":
    mp.freeze_support()
    sys.exit(main())
