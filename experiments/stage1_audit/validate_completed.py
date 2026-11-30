"""Read-only validation of finished B/C/D; regenerate summaries in a temporary directory."""

import csv
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "experiments" / "stage1_queue"
sys.path[:0] = [str(ROOT), str(QUEUE)]
import engine
import run_queue
import summarize


def main():
    pinned = json.loads((QUEUE / "manifest.json").read_text(encoding="utf-8"))
    assert run_queue.manifest() == pinned, "Current source/environment differs from pinned manifest"
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    with zipfile.ZipFile(QUEUE / "source_snapshot.zip") as archive:
        assert archive.testzip() is None
        for rel, expected in pinned["files"].items():
            assert hashlib.sha256(archive.read(rel.replace("\\", "/"))).hexdigest() == expected
    files, counts, tolerance = {}, {}, {}
    for task in pinned["tasks"]:
        path = run_queue.result_path(task)
        run_queue.valid_result(path, task, digest)
        files[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        group, cfg, reps = task["group"], task["cfg"], task["reps"]
        counts[group] = counts.get(group, 0) + reps
        with np.load(path, allow_pickle=False) as data:
            p = data["p"]
            shape = {
                "B": (reps, 5),
                "C": (reps, 2 if cfg["kind"] == "paired" else 1, 2, cfg.get("k"), 2),
                "D": (reps, 2, 2),
            }[group]
            assert p.shape == shape, path
            assert np.all((p >= 1 / (cfg["b"] + 1)) & (p <= 1)), path
            assert np.allclose(p * (cfg["b"] + 1), np.rint(p * (cfg["b"] + 1)), atol=1e-9, rtol=0), path
            for key in data.files:
                a = data[key]
                if np.issubdtype(a.dtype, np.number):
                    assert np.isfinite(a).all(), (path, key)
            if cfg["kind"] == "power":
                hit, tau = data["hits"], data["tau"]
                assert hit.shape == (reps, 3, 5) and tau.shape == (reps,)
                assert np.all((hit >= 0) & (hit <= 720))
                assert np.all((tau >= 72) & (tau <= 360))
                for j, q in enumerate(engine.LEVELS):
                    assert np.array_equal(hit[:, j] < 720, p <= q), path
            if cfg["kind"] == "tolerance":
                pt = data["p_tolerance"]
                assert pt.shape == p.shape and np.all(pt >= p), path
                assert np.all((pt >= 1 / (cfg["b"] + 1)) & (pt <= 1)), path
                key = (cfg["noise"], cfg["delta"])
                tolerance.setdefault(key, []).append((p.copy(), pt.copy()))
    for group, folder in engine.FOLDERS.items():
        actual = set((ROOT / "experiments" / folder / "results").glob("*.npz"))
        expected = {run_queue.result_path(t) for t in pinned["tasks"] if t["group"] == group}
        assert actual == expected, (group, "Extra or missing results")
    compared = []
    with tempfile.TemporaryDirectory(prefix="fleetcal_summary_check_") as directory:
        temp = Path(directory)
        summary_here = temp / "stage1_queue"
        summary_here.mkdir()
        (summary_here / "manifest.json").write_text(json.dumps(pinned), encoding="utf-8")
        for folder in engine.FOLDERS.values():
            (temp / folder).mkdir()
        original = summarize.HERE
        summarize.HERE = summary_here
        try:
            summarize.main()
        finally:
            summarize.HERE = original
        for folder in engine.FOLDERS.values():
            for name in ("REPORT.md", "summary.csv"):
                real = ROOT / "experiments" / folder / "report" / name
                assert real.read_bytes() == (temp / folder / "report" / name).read_bytes(), real
                compared.append(str(real.relative_to(ROOT)))
    destination = Path(__file__).resolve().parent
    rows = []
    for (noise, delta), parts in sorted(tolerance.items()):
        p = np.concatenate([v[0] for v in parts])
        pt = np.concatenate([v[1] for v in parts])
        for q in engine.LEVELS:
            for d, spec in enumerate(engine.SPECS):
                base, tol = p[:, d] <= q, pt[:, d] <= q
                lost = base & ~tol
                lo, hi = summarize.wilson(int(lost.sum()), len(lost))
                rows.append(
                    {
                        "noise": noise,
                        "delta": delta,
                        "q": q,
                        "detector": spec.name,
                        "n": len(p),
                        "rate_without": base.mean(),
                        "rate_with": tol.mean(),
                        "loss": lost.mean(),
                        "loss_ci_low": lo,
                        "loss_ci_high": hi,
                    }
                )
    with (destination / "tolerance_paired.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    report = {
        "manifest": digest,
        "parts": len(files),
        "repeats": counts,
        "source_and_archive_match": True,
        "extra_or_missing_files": 0,
        "invalid_values": 0,
        "pvalue_crossing_mismatches": 0,
        "summaries_byte_identical": compared,
        "raw_file_sha256": files,
    }
    (destination / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "raw_file_sha256"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
