"""Validate saved M-O files and regenerate summaries in a temporary directory only."""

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
QUEUE = ROOT / "experiments" / "independent_queue"
sys.path[:0] = [str(QUEUE), str(ROOT)]
import engine
import numpy as np
import run_queue as runner
import summary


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
    thresholds = {}
    for cfg in engine.bases():
        for cohort in (0, 1):
            with np.load(engine.threshold_path(dict(cfg, cohort=cohort)), allow_pickle=False) as data:
                thresholds[(cfg["base"], cohort)] = data["thresholds"]
    hashes, counts, repeats = {}, Counter(), Counter()
    for i, task in enumerate(pinned["tasks"], 1):
        path = runner.result_path(task)
        runner.valid_result(path, task, digest)
        with np.load(path, allow_pickle=False) as data:
            cfg = task["cfg"]
            if cfg["stage"] != "train":
                threshold = thresholds[(cfg["base"], cfg["cohort"])]
                assert np.array_equal(data["maxima"][..., None] >= threshold, data["hits"] < engine.H), path
            extra = data["extra_loss"]
            limits = (
                np.concatenate([extra, extra.mean(axis=1, keepdims=True)], axis=1) if cfg["group"] == "N" else extra
            )
            assert np.all(data["loss_before_alarm"] <= limits[:, None, :, None, None] + 1e-9), path
        hashes[str(path.relative_to(ROOT))] = sha(path)
        counts[task["group"]] += 1
        repeats[task["group"]] += task["reps"]
        if i % 1000 == 0:
            print(f"Validated {i}/{len(expected)}", flush=True)
    # Existing thresholds must match recomputed train maxima and exact train provenance.
    assert len(list((QUEUE / "thresholds").glob("*.npz"))) == 24
    with patch.object(runner, "valid_result", lambda *args: None):
        runner.build_thresholds(pinned["tasks"], digest, False)
    outputs = {}
    with tempfile.TemporaryDirectory(prefix="fleetcal-independent-audit-") as temporary:
        scratch = Path(temporary)
        for folder in engine.FOLDERS.values():
            (scratch / "experiments" / folder).mkdir(parents=True)
        with patch.object(engine, "ROOT", scratch), patch.object(runner, "valid_result", lambda *args: None):
            summary.main()
        for folder in engine.FOLDERS.values():
            for name in ("metrics.csv", "REPORT.md"):
                original = ROOT / "experiments" / folder / "report" / name
                rebuilt = scratch / "experiments" / folder / "report" / name
                assert original.read_bytes() == rebuilt.read_bytes(), original
                outputs[str(original.relative_to(ROOT))] = sha(original)
    result = {
        "verified": datetime.now().astimezone().isoformat(timespec="seconds"),
        "manifest": digest,
        "parts": dict(counts),
        "repeats": dict(repeats),
        "total_parts": len(expected),
        "pinned_files_and_zip": len(pinned["files"]),
        "threshold_caches_verified": 24,
        "byte_identical_summaries": outputs,
        "raw_sha256": hashes,
        "scope": "Full original validator plus maxima/hit consistency and loss bounds for all files, exact file set, source/archive hashes, independent-cohort train threshold cache/provenance, byte-identical CSV/Markdown summary rebuild in scratch. Already-completed original validations skipped during threshold/rebuild passes. No new simulations.",
    }
    (HERE / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "raw_sha256"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
