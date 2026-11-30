"""Validate saved I-L files and regenerate summaries in a temporary directory only."""

import hashlib
import json
import sys
import tempfile
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QUEUE = ROOT / "experiments" / "breadth_queue"
sys.path[:0] = [str(QUEUE), str(ROOT)]
import breadth_engine as engine
import breadth_summary as summary
import run_queue as runner


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    pinned = json.loads((QUEUE / "manifest.json").read_text(encoding="utf-8"))
    assert runner.manifest() == pinned
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    with zipfile.ZipFile(QUEUE / "source_snapshot.zip") as archive:
        for rel, expected in pinned["files"].items():
            assert hashlib.sha256(archive.read(rel.replace("\\", "/"))).hexdigest() == expected, rel
    expected = {runner.result_path(t) for t in pinned["tasks"]}
    actual = {
        p for folder in engine.FOLDERS.values() for p in (ROOT / "experiments" / folder / "results").glob("*.npz")
    }
    assert actual == expected, (expected - actual, actual - expected)
    hashes, counts, repeats = {}, Counter(), Counter()
    for i, task in enumerate(pinned["tasks"], 1):
        path = runner.result_path(task)
        runner.valid_result(path, task, digest)
        hashes[str(path.relative_to(ROOT))] = sha(path)
        counts[task["group"]] += 1
        repeats[task["group"]] += task["reps"]
        if i % 1000 == 0:
            print(f"Validated {i}/{len(expected)}", flush=True)
    # Existing thresholds must match recomputed train maxima and exact train provenance.
    assert len(list((QUEUE / "thresholds").glob("*.npz"))) == 30
    runner.build_thresholds(pinned["tasks"], digest, False)
    outputs = {}
    with tempfile.TemporaryDirectory(prefix="fleetcal-breadth-audit-") as temporary:
        scratch = Path(temporary)
        for folder in engine.FOLDERS.values():
            (scratch / "experiments" / folder).mkdir(parents=True)
        with patch.object(engine, "ROOT", scratch):
            summary.main()
        for folder in engine.FOLDERS.values():
            for name in ("metrics.csv", "REPORT.md"):
                original = ROOT / "experiments" / folder / "report" / name
                rebuilt = scratch / "experiments" / folder / "report" / name
                assert original.read_bytes() == rebuilt.read_bytes(), original
                outputs[str(original.relative_to(ROOT))] = sha(original)
    pre = json.loads((ROOT / "experiments" / "queue_recovery" / "pre_resume.json").read_text(encoding="utf-8"))
    assert all(hashes[rel] == value for rel, value in pre["saved_sha256"].items())
    result = {
        "verified": datetime.now().astimezone().isoformat(timespec="seconds"),
        "manifest": digest,
        "parts": dict(counts),
        "repeats": dict(repeats),
        "total_parts": len(expected),
        "pinned_files_and_zip": len(pinned["files"]),
        "threshold_caches_verified": 30,
        "pre_recovery_parts_unchanged": len(pre["saved_sha256"]),
        "byte_identical_summaries": outputs,
        "raw_sha256": hashes,
        "scope": "Full original validator, file set, source/archive hashes, train threshold cache/provenance, identical summary rebuild. No new simulations.",
    }
    (HERE / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "raw_sha256"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
