"""Bounded integration of the REAL external viewer and a separate scratch bookkeeping writer."""

import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VIEWER = ROOT / "experiments/confirmation_viewer"
WATCH = VIEWER / "watch.ps1"
CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW


def wait_until(condition, limit=10):
    deadline = time.monotonic() + limit
    while not condition():
        if time.monotonic() > deadline:
            raise TimeoutError("scratch integration condition")
        time.sleep(0.02)


def main():
    directory = HERE / "scratch" / "append-log-integration"
    directory.mkdir(exist_ok=False)
    results = {
        "started_local": datetime.now().astimezone().isoformat(),
        "variant": "append-only-log",
        "NOT_RESUMED": True,
        "sharedelete_status_control": "FAILED; preserved separately",
    }
    # Production has no atomic-status path, fallback, process spawning, or write APIs.
    production = "\n".join(p.read_text(encoding="utf-8") for p in VIEWER.glob("*.ps1"))
    assert "status.json" not in production.lower() and "StatusPath" not in production
    assert all(
        word not in production for word in ["Start-Process", "Stop-Process", "WriteAllText", "FileMode]::Create"]
    )
    cmd = (VIEWER / "watch.cmd").read_bytes()
    assert cmd.isascii() and b'"%~dp0watch.ps1"' in cmd
    assert cmd == (HERE / "evidence/viewer_watch.cmd").read_bytes()
    results["static"] = {
        "no_production_atomic_status_read": True,
        "no_compute_or_process_control": True,
        "cmd_ascii_and_quoted_unchanged": True,
    }
    receipt = directory / "receipt.json"
    receipt.write_text(json.dumps({"started": datetime.now().astimezone().isoformat()}), encoding="utf-8")
    progress = directory / "progress.log"
    history = [
        {"completed": seq, "total": 221, "state": "computing", "workers": 3, "updated": "history"}
        for seq in [-2, -1, 0]
    ]
    progress.write_text("".join(json.dumps(r) + "\n" for r in history), encoding="utf-8")
    stdout = HERE / "log_viewer.stdout.log"
    stderr = HERE / "log_viewer.stderr.log"
    command = [
        "powershell.exe",
        "-NoLogo",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(WATCH),
        "-LogPath",
        str(progress),
        "-ReceiptPath",
        str(receipt),
        "-PollMilliseconds",
        "5",
    ]
    writer = None
    with stdout.open("wb") as out, stderr.open("wb") as err:
        viewer = subprocess.Popen(command, stdout=out, stderr=err, creationflags=CREATE_NO_WINDOW)
        try:
            wait_until(lambda: "chunks 0/221" in stdout.read_text(encoding="utf-8"))
            assert "chunks -" not in stdout.read_text(encoding="utf-8")
            writer = subprocess.Popen(
                [sys.executable, "-B", "-X", "utf8", str(HERE / "log_stress_writer.py"), str(directory)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=CREATE_NO_WINDOW,
            )
            for phase in ["half_utf8", "full_json"]:
                wait_until(lambda phase=phase: (directory / f"{phase}.ready").exists())
                time.sleep(0.15)
                displayed = stdout.read_text(encoding="utf-8")
                assert "chunks 1/221" not in displayed and "Viewer read warning" not in displayed
                assert viewer.poll() is None
                (directory / f"{phase}.release").touch()
            wo, we = writer.communicate(timeout=20)
            (HERE / "log_writer.stdout.log").write_bytes(wo)
            (HERE / "log_writer.stderr.log").write_bytes(we)
            assert writer.returncode == 0, we.decode("utf-8", errors="replace")
            assert viewer.wait(timeout=10) == 0
        finally:
            for process in [writer, viewer]:
                if process is not None and process.poll() is None:
                    process.kill()
                    process.wait()
    displayed = stdout.read_text(encoding="utf-8")
    counts = [int(v) for v in re.findall(r"chunks (\d+)/221", displayed)]
    assert counts == list(range(222)), counts
    assert "Viewer read warning" not in displayed and not stderr.read_bytes()
    assert "scratch-" + chr(0x41F) + "1" in displayed and "\ufffd" not in displayed
    assert "h (rough, this viewer session)" in displayed
    atomic = json.loads((directory / "status.json").read_text(encoding="utf-8"))
    logged = [json.loads(line) for line in progress.read_text(encoding="utf-8").splitlines()]
    assert atomic["completed"] == logged[-1]["completed"] == counts[-1] == 221
    results["integration"] = {
        "writer": json.loads(wo),
        "viewer_exit": viewer.returncode,
        "viewer_records": len(counts),
        "initial_history_suppressed": True,
        "split_utf8_held_until_newline": True,
        "complete_json_without_newline_deferred": True,
        "parse_errors": 0,
        "final_counts_agree": 221,
        "rough_eta_displayed": True,
    }
    once = []
    for state in ["computing", "failed", "complete"]:
        fixture = directory / (state + ".log")
        row = {
            "completed": 458,
            "total": 2400,
            "workers": 3,
            "state": state,
            "updated": "fixture",
            "error": "expected failure fixture" if state == "failed" else None,
        }
        fixture.write_text(json.dumps(history[0]) + "\n" + json.dumps(row) + "\n", encoding="utf-8")
        call = [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(WATCH),
            "-Once",
            "-LogPath",
            str(fixture),
            "-ReceiptPath",
            str(receipt),
        ]
        r = subprocess.run(call, capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW, check=False)
        text = r.stdout.decode("utf-8")
        (HERE / f"once_{state}.stdout.log").write_bytes(r.stdout)
        assert r.returncode == 0 and not r.stderr
        assert text.count("chunks ") == 1 and "chunks 458/2400" in text
        assert "Viewer read warning" not in text
        once.append({"state": state, "exit_code": r.returncode, "last_record_only": True})
    results["once"] = once
    results["viewer_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in VIEWER.glob("*") if p.is_file()
    }
    results["finished_local"] = datetime.now().astimezone().isoformat()
    results["PASS"] = True
    (HERE / "log_viewer_validation.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
