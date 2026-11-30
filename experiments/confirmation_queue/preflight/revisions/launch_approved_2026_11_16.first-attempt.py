"""Launch approved E01P as an independent Windows process, without changing its snapshot."""

import datetime
import hashlib
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
EXPECTED = "01b5701ddc2b66c00016bd0691fda17370f5b95464ad228a86a92180294076eb"


def main():
    if os.name != "nt":
        raise RuntimeError("This launcher requires Windows detached-process semantics")
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    encoded = json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if hashlib.sha256(encoded).hexdigest() != EXPECTED:
        raise RuntimeError("Reviewed manifest digest changed; launch refused")
    approval = json.loads((HERE / "approval.json").read_text(encoding="utf-8"))
    if approval.get("authorized") is not True or approval.get("manifest") != EXPECTED:
        raise RuntimeError("Exact coordinator approval is missing")
    receipt_path = HERE / "launch_2026-11-16.json"
    if receipt_path.exists() or (HERE / "status.json").exists():
        raise RuntimeError("A launch receipt/status already exists; inspect instead of relaunching")
    command = [
        str(CODE / ".venv" / "Scripts" / "python.exe"),
        "-B",
        "-X",
        "utf8",
        str(HERE / "confirmation_runner.py"),
        "--run",
        "--workers",
        "3",
        "--approval-file",
        str(HERE / "approval.json"),
    ]
    environment = os.environ.copy()
    for key in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMBA_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    ):
        environment[key] = "1"
    environment["PYTHONUTF8"] = "1"
    with (
        (HERE / "launch_2026-11-16.stdout.log").open("xb") as stdout,
        (HERE / "launch_2026-11-16.stderr.log").open("xb") as stderr,
    ):
        process = subprocess.Popen(
            command,
            cwd=str(CODE),
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=stdout,
            stderr=stderr,
            creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
            close_fds=True,
        )
    receipt = {
        "started": datetime.datetime.now().astimezone().isoformat(),
        "pid": process.pid,
        "manifest": EXPECTED,
        "command": command,
        "workers": 3,
        "threads_per_worker": 1,
        "detached": True,
        "status": "spawned; inspect runner status for computation startup",
        "stdout": "launch_2026-11-16.stdout.log",
        "stderr": "launch_2026-11-16.stderr.log",
    }
    with receipt_path.open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, ensure_ascii=False, indent=2)
    print(json.dumps(receipt, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
