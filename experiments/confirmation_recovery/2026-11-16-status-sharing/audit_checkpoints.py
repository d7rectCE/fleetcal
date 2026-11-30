"""Read-only audit of frozen P checkpoints; writes only this recovery directory."""

import argparse
import hashlib
import json
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QUEUE = ROOT / "experiments/confirmation_queue"
VIEWER = ROOT / "experiments/confirmation_viewer"
EXPECTED = "01b5701ddc2b66c00016bd0691fda17370f5b95464ad228a86a92180294076eb"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def frozen_state():
    manifest = json.loads((QUEUE / "manifest.json").read_text(encoding="utf-8"))
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(canonical.encode()).hexdigest() == EXPECTED
    files = {rel: digest(ROOT / rel) for rel in manifest["files"]}
    assert files == manifest["files"] and len(files) == 18
    with zipfile.ZipFile(QUEUE / "source_snapshot.zip") as archive:
        assert archive.testzip() is None and set(archive.namelist()) == set(files)
        for rel, sha in files.items():
            assert hashlib.sha256(archive.read(rel)).hexdigest() == sha
    for name in ["manifest.json", "source_snapshot.zip", "approval.json", "status.json", "progress.log"]:
        files["experiments/confirmation_queue/" + name] = digest(QUEUE / name)
    return manifest, files


def begin():
    assert not (HERE / "before.json").exists(), "Preserve existing recovery evidence; do not overwrite"
    manifest, frozen = frozen_state()
    archive = HERE / "evidence"
    archive.mkdir(exist_ok=False)
    records = {}
    paths = [
        QUEUE / "status.json",
        QUEUE / "progress.log",
        *sorted(QUEUE.glob("launch_2026-11-16*")),
        VIEWER / "watch.ps1",
        VIEWER / "watch.cmd",
    ]
    for path in paths:
        target = archive / ("viewer_" + path.name if path.parent == VIEWER else path.name)
        data = path.read_bytes()
        target.write_bytes(data)
        assert target.read_bytes() == data
        records[path.relative_to(ROOT).as_posix()] = {
            "archived": target.relative_to(HERE).as_posix(),
            "sha256": digest(path),
            "bytes": len(data),
            "mtime_utc": datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat(),
        }
    save(
        "before.json",
        {
            "captured_local": datetime.now().astimezone().isoformat(),
            "manifest_digest": EXPECTED,
            "frozen_hashes": frozen,
            "archived_evidence": records,
        },
    )
    sys.path.insert(0, str(QUEUE))
    import confirmation_runner as runner

    def forbidden(*args, **kwargs):
        raise AssertionError("Simulation/run/prepare is forbidden during recovery")

    runner.run = runner.prepare = runner.worker = runner.engine.run_task = forbidden
    runner.verify_snapshot(manifest)
    status = json.loads((QUEUE / "status.json").read_text(encoding="utf-8"))
    assert status["state"] == "failed" and status["completed"] == 458 and status["pid"] == 68036
    planned = {runner.result_path(t): t for t in manifest["tasks"]}
    assert len(planned) == 2400
    present = set(runner.EXPERIMENT.joinpath("results").glob("*.npz"))
    assert len(present) == 458 and not present.difference(planned), "Unexpected/extra checkpoint count"
    mapping, hashes, errors = [], {}, []
    for path, task in planned.items():
        entry = {"path": path.relative_to(ROOT).as_posix(), "task": task, "present": path in present}
        if path in present:
            sha = digest(path)
            try:
                runner.valid_result(path, task, EXPECTED)
                assert task["reps"] == 10
                assert digest(path) == sha
                entry["valid"] = True
            except Exception as error:  # noqa: BLE001 - record every invalid file, then fail the audit
                entry["valid"] = False
                errors.append({"path": entry["path"], "error": repr(error)})
            entry["sha256"] = sha
            hashes[entry["path"]] = sha
        mapping.append(entry)
    save("task_map.json", mapping)
    save("checkpoint_hashes.json", hashes)
    result = {
        "checked_local": datetime.now().astimezone().isoformat(),
        "planned": len(planned),
        "present": len(present),
        "valid": len(present) - len(errors),
        "present_repeats": sum(t["reps"] for p, t in planned.items() if p in present),
        "expected_pending_not_corruption": len(planned) - len(present),
        "errors": errors,
        "validator": "frozen confirmation_runner.valid_result",
        "simulation_calls": 0,
        "manifest_digest": EXPECTED,
        "pinned_sources": len(manifest["files"]),
        "NOT_RESUMED": True,
    }
    save("checkpoint_validation.json", result)
    print(json.dumps(result, indent=2))
    assert not errors, "Invalid checkpoint: recovery blocked"


def end():
    before = json.loads((HERE / "before.json").read_text(encoding="utf-8"))
    _, current = frozen_state()
    assert current == before["frozen_hashes"], "Frozen/source/live-status/approval/log changed"
    old = json.loads((HERE / "checkpoint_hashes.json").read_text(encoding="utf-8"))
    actual = {
        p.relative_to(ROOT).as_posix(): digest(p)
        for p in (ROOT / "experiments/E01P-latent-calibration/results").glob("*.npz")
    }
    assert actual == old, "Checkpoints changed or new/missing raw"
    for rel, entry in before["archived_evidence"].items():
        assert digest(HERE / entry["archived"]) == entry["sha256"], rel
    result = {
        "checked_local": datetime.now().astimezone().isoformat(),
        "all_458_raw_unchanged": True,
        "pinned_sources_unchanged": 18,
        "archive_approval_manifest_status_progress_unchanged": True,
        "frozen_hashes": current,
        "manifest_digest": EXPECTED,
        "new_raw": 0,
        "NOT_RESUMED": True,
    }
    save("final_integrity.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "frozen_hashes"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["begin", "end"])
    args = parser.parse_args()
    begin() if args.phase == "begin" else end()
