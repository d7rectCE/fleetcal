"""Read-only E-H audit. Never calls a simulation or writes outside this directory."""

import csv
import difflib
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import traceback
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QUEUE = ROOT / "experiments" / "mechanism_queue"
sys.dont_write_bytecode = True
os.environ["NUMBA_CACHE_DIR"] = str(HERE / "numba_cache")
sys.path[:0] = [str(QUEUE), str(ROOT)]

import mechanism_engine as engine
import numpy as np
import run_queue as runner

VARIANTS = {
    "E": ["oracle", "ar1_gauss", "arp_gauss", "arp_t"],
    "F": ["direct_abs_t", "latent_t_then_abs", "oracle_abs"],
    "G": ["base_same_inner", "double_conservative"],
    "H": ["fitted_zero", "fitted_tol", "oracle_zero", "oracle_tol"],
}
DETECTORS = ["cusum_0.25", "winmean_168"]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_json(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def save_csv(name, rows):
    with (HERE / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)


def integers(values, low, high):
    return np.all((values >= low) & (values <= high) & (values == np.rint(values)))


def validate_payload(data, task, digest):
    g, c, r = task["group"], task["cfg"], task["reps"]
    fields = {"p", "variants", "det_names", "task", "manifest", "elapsed"}
    if g != "H":
        fields.add("estimates")
    if g == "G":
        fields.add("ties")
    require(set(data) == fields, "Unexpected/missing fields")
    for k in ("task", "manifest", "elapsed"):
        require(data[k].shape == (), f"Non-scalar {k}")
    require(str(data["task"]) == engine.canonical(task), "Task metadata")
    require(str(data["manifest"]) == digest, "Manifest metadata")
    require(data["variants"].tolist() == VARIANTS[g], "Variant labels/order")
    require(data["det_names"].tolist() == DETECTORS, "Detector labels/order")
    for key, array in data.items():
        if key not in {"task", "manifest", "variants", "det_names"}:
            require(array.dtype.kind in "fiu" and np.isfinite(array).all(), f"Nonfinite/non-numeric {key}")
    require(float(data["elapsed"]) > 0, "Nonpositive elapsed")
    p = data["p"]
    require(p.shape == (r, len(VARIANTS[g]), 2), "p shape")
    for arm in range(len(VARIANTS[g])):
        denominator = c["outer"] + 1 if g == "G" and arm == 1 else c["b"] + 1
        require(np.all((p[:, arm] >= 1 / denominator) & (p[:, arm] <= 1)), "p range")
        require(np.allclose(p[:, arm] * denominator, np.rint(p[:, arm] * denominator), atol=1e-9, rtol=0), "p grid")
    if g in "EF":
        e = data["estimates"]
        require(e.shape == (r, 6), "estimate shape")
        require(integers(e[:, 1], 0, 10), "AR order")
        require(np.all(e[:, 2] >= 0), "AR radius")
        require(integers(e[:, 3], 0, 1), "repair flag")
        require(np.array_equal(e[:, 3], e[:, 2] >= 0.999), "repair/radius inconsistency")
        require(np.all((e[:, 4] >= 2.1) & (e[:, 4] <= 200)), "df bounds")
        if g == "E":
            require(integers(e[:, 5], 0, 1), "phi clip flag")
            require(np.array_equal(e[:, 5], np.abs(e[:, 0]) > 0.995), "clip/phi inconsistency")
        else:
            require(np.all(e[:, 5] > 0), "innovation scale")
    elif g == "G":
        e, ties = data["estimates"], data["ties"]
        require(e.shape == (r, 2) and ties.shape == (r, 2), "G diagnostics shape")
        require(integers(e[:, 1], 0, c["outer"] + 1), "G clip count")
        require(np.all(e[:, 1] >= (np.abs(e[:, 0]) > 0.995)), "G original clip omitted")
        require(integers(ties, 0, c["outer"]), "G ties")
        require(np.all(ties <= np.rint(p[:, 1] * (c["outer"] + 1)) - 1), "Ties exceed outer inclusive count")
    else:
        require(np.all(p[:, 1] >= p[:, 0]) and np.all(p[:, 3] >= p[:, 2]), "Tolerance p monotonicity")


def checked_error_lengths(rate, low, high):
    """Proof-only helper: round roundoff-sized negatives; reject real interval errors."""
    a = np.asarray([rate - low, high - rate], dtype=float)
    # Wilson is formed by subtraction of numbers of order interval width/center.
    tolerance = 8 * np.finfo(float).eps * max(abs(rate), abs(low), abs(high), np.finfo(float).tiny)
    require(np.isfinite(a).all() and np.all(a >= -tolerance), "Material negative interval length")
    return np.maximum(a, 0), tolerance


def role(group, cfg, variant):
    if group != "H":
        return cfg["kind"]
    if variant.endswith("_zero"):
        return "null" if cfg["delta"] == 0 else "power"
    if cfg["delta"] < cfg["tol"]:
        return "null_interior"
    return "null_boundary" if cfg["delta"] == cfg["tol"] else "power"


def condition(group, cfg):
    if group == "G":
        signal = "signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour"
    elif group == "F":
        signal = "absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs"
    elif group == "H":
        signal = (
            "signed; finite burn=300; shift delta*observed sd_ref from first monitor hour; bootstrap tol*own sd_ref"
        )
    else:
        signal = "signed; finite burn=300; no shift"
    return f"AR1 phi=0.6; {signal}; noise={cfg['noise']}; n={cfg['n']}; H=720; B={cfg['b']}"


def recover_exporter(pinned):
    source = (QUEUE / "mechanism_summary.py").read_text(encoding="utf-8")
    start = source.index("        import matplotlib\n")
    end = source.index('\n\nif __name__ == "__main__":', start)
    # No new plotting code. All numerical calculations and Markdown stay verbatim.
    recovered = (
        source[:start]
        + "        # Audit export: plotting omitted; numerical outputs above are unchanged.\n"
        + source[end:]
    )
    path = HERE / "export_numeric.py"
    path.write_text(recovered, encoding="utf-8")
    (HERE / "export_numeric.diff").write_text(
        "".join(
            difflib.unified_diff(
                source.splitlines(True),
                recovered.splitlines(True),
                fromfile="mechanism_queue/mechanism_summary.py",
                tofile="mechanism_audit/export_numeric.py",
            )
        ),
        encoding="utf-8",
    )
    spec = importlib.util.spec_from_file_location("audit_numeric_export", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    staging = HERE / "staging"
    module.HERE = staging / "mechanism_queue"
    module.HERE.mkdir(parents=True, exist_ok=True)
    (module.HERE / "manifest.json").write_text(json.dumps(pinned), encoding="utf-8")
    for folder in engine.FOLDERS.values():
        (staging / folder).mkdir(exist_ok=True)
    module.main()
    return module


def process_snapshot():
    command = "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^python(w)?[.]exe$|^cmd[.]exe$' } | Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json -Compress"
    result = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, check=True)
    processes = json.loads(result.stdout.decode("utf-8") or "[]")
    if isinstance(processes, dict):
        processes = [processes]
    # Windows venv python.exe is a launcher parent of the base interpreter.
    auditor_pids = {os.getpid()}
    for process in processes:
        if (
            process["ProcessId"] == os.getppid()
            and "mechanism_audit" in (process["CommandLine"] or "")
            and "validate_completed.py" in (process["CommandLine"] or "")
        ):
            auditor_pids.add(process["ProcessId"])
    active_python = [
        p for p in processes if p["Name"].lower().startswith("python") and p["ProcessId"] not in auditor_pids
    ]
    queue_status = {}
    for name in ("stage1_queue", "mechanism_queue", "breadth_queue", "independent_queue"):
        status = json.loads((ROOT / "experiments" / name / "status.json").read_text(encoding="utf-8"))
        queue_status[name] = {"status": status, "pid_present": any(p["ProcessId"] == status["pid"] for p in processes)}
    snapshot = {
        "observed_at": datetime.now().astimezone().isoformat(),
        "audit_pid": os.getpid(),
        "processes": processes,
        "other_python_processes": active_python,
        "queues": queue_status,
    }
    save_json("process_snapshot.json", snapshot)
    require(not active_python, "Other Python process present; inspect liveness evidence before acceptance")
    require(not any(q["pid_present"] for q in queue_status.values()), "An old queue PID remains present")
    return snapshot


def main():
    started = datetime.now().astimezone().isoformat()
    pinned = json.loads((QUEUE / "manifest.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    require(runner.manifest() == pinned, "Registered sources/tasks/Python/versions differ")
    tasks = pinned["tasks"]
    require(len(tasks) == 9000 and sum(t["reps"] for t in tasks) == 69000, "Unexpected total budget")
    require(len({(t["group"], t["cid"], t["chunk"]) for t in tasks}) == len(tasks), "Duplicate tasks")
    with zipfile.ZipFile(QUEUE / "source_snapshot.zip") as archive:
        require(archive.testzip() is None, "Broken snapshot ZIP")
        require(set(archive.namelist()) == {p.replace("\\", "/") for p in pinned["files"]}, "Snapshot file set")
        for rel, expected in pinned["files"].items():
            require(hashlib.sha256(archive.read(rel.replace("\\", "/"))).hexdigest() == expected, rel)
    protected = [QUEUE / n for n in ("manifest.json", "source_snapshot.zip", "status.json", "progress.log")]
    protected += [ROOT / p for p in pinned["files"]]
    for folder in engine.FOLDERS.values():
        protected += list((ROOT / "experiments" / folder / "report").glob("*"))
    before = {str(p.relative_to(ROOT)): sha(p) for p in protected if p.is_file()}
    (HERE / "original_status.json").write_bytes((QUEUE / "status.json").read_bytes())
    status = json.loads((HERE / "original_status.json").read_text())
    require(
        status["manifest"] == digest and status["completed"] == 9000 and status["failed"] == 0, "Final status counts"
    )
    processes = process_snapshot()
    raw_hashes, parts, repeats = {}, Counter(), Counter()
    configs, all_data, times = {}, defaultdict(list), defaultdict(list)
    for group, folder in engine.FOLDERS.items():
        expected = {runner.result_path(t) for t in tasks if t["group"] == group}
        actual = set((ROOT / "experiments" / folder / "results").glob("*.npz"))
        require(actual == expected, f"{group}: extra or missing files")
    for index, task in enumerate(tasks):
        path = runner.result_path(task)
        runner.valid_result(path, task, digest)
        with np.load(path, allow_pickle=False) as archive:
            data = {k: archive[k] for k in archive.files}
        try:
            validate_payload(data, task, digest)
        except ValueError as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        raw_hashes[str(path.relative_to(ROOT))] = sha(path)
        g, cid = task["group"], task["cid"]
        parts[g] += 1
        repeats[g] += task["reps"]
        configs[cid] = (g, task["cfg"])
        all_data[cid].append(data)
        times[cid].append(float(data["elapsed"]))
        if (index + 1) % 1500 == 0:
            print(f"Validated {index + 1}/9000", flush=True)
    require(dict(parts) == {"E": 800, "F": 1200, "G": 5000, "H": 2000}, "Group budgets")
    require(len(configs) == 18, "Configuration count")
    exporter = recover_exporter(pinned)
    comparisons, evidence, paired_evidence, discreteness, negatives = [], [], [], [], []
    for group, folder in engine.FOLDERS.items():
        stage = HERE / "staging" / folder / "report"
        for name in ("summary.csv", "paired.csv", "diagnostics.json", "REPORT.md"):
            real = ROOT / "experiments" / folder / "report" / name
            comparisons.append(
                {
                    "path": str(real.relative_to(ROOT)),
                    "sha256": sha(real),
                    "byte_identical": real.read_bytes() == (stage / name).read_bytes(),
                }
            )
            require(comparisons[-1]["byte_identical"], f"Summary discrepancy {real}")
        with (stage / "summary.csv").open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                cid, variant, detector = row["config"], row["variant"], row["detector"]
                _, cfg = configs[cid]
                p = np.concatenate([d["p"] for d in all_data[cid]])
                v, det, q = VARIANTS[group].index(variant), DETECTORS.index(detector), float(row["q"])
                count = int(np.count_nonzero(p[:, v, det] <= q))
                require(count == int(row["count"]) and len(p) == int(row["n"]), "Independent count mismatch")
                rate, lo, hi = (float(row[k]) for k in ("rate", "ci_low", "ci_high"))
                safe, bound = checked_error_lengths(rate, lo, hi)
                require(0 <= lo <= hi <= 1, "Wilson interval range/order")
                if rate - lo < 0 or hi - rate < 0:
                    negatives.append(
                        {
                            "group": group,
                            "config": cid,
                            "variant": variant,
                            "detector": detector,
                            "q": q,
                            "n": len(p),
                            "count": count,
                            "rate": rate,
                            "ci_low": lo,
                            "ci_high": hi,
                            "raw_lower_length": rate - lo,
                            "roundoff_bound": bound,
                            "safe_lengths": safe.tolist(),
                        }
                    )
                evidence.append(
                    {
                        "group": group,
                        "condition": condition(group, cfg),
                        "role": role(group, cfg, variant),
                        **row,
                        "noise": cfg["noise"],
                        "delta": cfg.get("delta", ""),
                        "scale_change": cfg.get("scale_change", ""),
                        "tol": cfg.get("tol", 0),
                        "null_ci_above_1_5q": int(role(group, cfg, variant).startswith("null") and lo > 1.5 * q),
                    }
                )
        with (stage / "paired.csv").open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                cid = row["config"]
                _, cfg = configs[cid]
                p = np.concatenate([d["p"] for d in all_data[cid]])
                a, b = (VARIANTS[group].index(row[k]) for k in ("variant_a", "variant_b"))
                d, q = DETECTORS.index(row["detector"]), float(row["q"])
                ah, bh = p[:, a, d] <= q, p[:, b, d] <= q
                added, removed = int(np.count_nonzero(ah & ~bh)), int(np.count_nonzero(~ah & bh))
                require(
                    added == int(row["added"]) and removed == int(row["removed"]), "Independent paired count mismatch"
                )
                paired_evidence.append(
                    {
                        "group": group,
                        "condition": condition(group, cfg),
                        "configuration": engine.canonical(cfg),
                        "noise": cfg["noise"],
                        "delta": cfg.get("delta", ""),
                        "n": len(p),
                        "role_a": role(group, cfg, row["variant_a"]),
                        "role_b": role(group, cfg, row["variant_b"]),
                        "count_a": int(ah.sum()),
                        "count_b": int(bh.sum()),
                        **row,
                    }
                )
    for cid, (group, cfg) in configs.items():
        if group != "G":
            continue
        p = np.concatenate([d["p"] for d in all_data[cid]])
        ties = np.concatenate([d["ties"] for d in all_data[cid]])
        for d, detector in enumerate(DETECTORS):
            discreteness.append(
                {
                    "config": cid,
                    "kind": cfg["kind"],
                    "detector": detector,
                    "n": len(p),
                    "inner": cfg["b"],
                    "outer": cfg["outer"],
                    "inner_step": 1 / (cfg["b"] + 1),
                    "adjusted_step": 1 / (cfg["outer"] + 1),
                    "ties_mean": ties[:, d].mean(),
                    "ties_max": ties[:, d].max(),
                    "ties_fraction_outer": ties[:, d].mean() / cfg["outer"],
                    "fraction_repeats_with_ties": np.mean(ties[:, d] > 0),
                    "base_at_minimum": int(np.sum(p[:, 0, d] == 1 / (cfg["b"] + 1))),
                    "adjusted_at_minimum": int(np.sum(p[:, 1, d] == 1 / (cfg["outer"] + 1))),
                    "observed_base_min": p[:, 0, d].min(),
                    "observed_adjusted_min": p[:, 1, d].min(),
                    "task_elapsed_seconds_sum": sum(times[cid]),
                    "seconds_per_repeat_mean": np.mean(times[cid]),
                }
            )
    save_csv("evidence.csv", evidence)
    save_csv("paired_evidence.csv", paired_evidence)
    save_csv("g_discreteness.csv", discreteness)
    save_json(
        "plot_roundoff.json",
        {
            "plot_created": False,
            "negative_lengths": negatives,
            "q005_negative_count": sum(r["q"] == 0.005 for r in negatives),
            "wilson_zero_4000": list(exporter.wilson(0, 4000)),
            "rule": "Reject length < -8*eps*max(abs(rate),abs(lo),abs(hi),tiny); only then max(length,0). No abs.",
        },
    )
    log = (QUEUE / "progress.log").read_text(encoding="utf-8")
    pattern = r"^(.*?) DONE (\d+)/9000 ([EFGH]) ([0-9a-f]+) chunk=(\d+) seconds=([0-9.]+)$"
    entries = re.findall(pattern, log, re.MULTILINE)
    require(len(entries) == 9000, "Log DONE count")
    require([int(e[1]) for e in entries] == list(range(1, 9001)), "Log completion sequence")
    require(
        {(e[2], e[3], int(e[4])) for e in entries} == {(t["group"], t["cid"], t["chunk"]) for t in tasks},
        "Log task set",
    )
    start = re.search(r"^(.*?) START ", log, re.MULTILINE).group(1)
    end = re.search(r"^(.*?) END completed=9000/9000 failed=0", log, re.MULTILINE).group(1)
    wall = (
        datetime.strptime(end, "%Y-%m-%d %H:%M:%S %z") - datetime.strptime(start, "%Y-%m-%d %H:%M:%S %z")
    ).total_seconds()
    timing_rows = []
    for cid, (g, cfg) in sorted(configs.items()):
        timing_rows.append(
            {
                "group": g,
                "config": cid,
                "configuration": engine.canonical(cfg),
                "parts": len(times[cid]),
                "repeats": sum(len(d["p"]) for d in all_data[cid]),
                "elapsed_sum_seconds": sum(times[cid]),
                "elapsed_min_seconds": min(times[cid]),
                "elapsed_max_seconds": max(times[cid]),
            }
        )
    save_csv("timing_by_config.csv", timing_rows)
    timing = {
        "start_recorded": start,
        "end_recorded": end,
        "wall_seconds": wall,
        "wall_hours": wall / 3600,
        "logged_worker_seconds": sum(float(e[5]) for e in entries),
        "raw_worker_seconds": sum(sum(v) for v in times.values()),
        "groups_worker_hours": {
            g: sum(sum(times[cid]) for cid, (group, _) in configs.items() if group == g) / 3600 for g in "EFGH"
        },
        "meaning": "Sum of task wall durations, not measured CPU time or money; overlapping workers and contention included.",
        "pilot": json.loads((QUEUE / "timing.json").read_text()),
    }
    save_json("timing.json", timing)
    print("Rechecking raw/protected hashes", flush=True)
    require(all(sha(ROOT / p) == h for p, h in raw_hashes.items()), "Raw changed during audit")
    require(all(sha(ROOT / p) == h for p, h in before.items()), "Protected artifact changed during audit")
    require(runner.manifest() == pinned, "Source/environment changed during audit")
    result = {
        "outcome": "passed",
        "started": started,
        "finished": datetime.now().astimezone().isoformat(),
        "manifest": digest,
        "manifest_file_sha256": sha(QUEUE / "manifest.json"),
        "snapshot_sha256": sha(QUEUE / "source_snapshot.zip"),
        "source_files_verified": len(pinned["files"]),
        "python": pinned["python"],
        "versions": pinned["versions"],
        "parts": dict(parts),
        "repeats": dict(repeats),
        "configurations": len(configs),
        "schemas_validated": VARIANTS,
        "detectors": DETECTORS,
        "original_status": status,
        "process_observed_at": processes["observed_at"],
        "summaries": comparisons,
        "raw_unchanged_at_end": True,
        "protected_unchanged_at_end": True,
        "raw_file_sha256": raw_hashes,
        "protected_file_sha256": before,
        "evidence_rows": len(evidence),
        "paired_rows": len(paired_evidence),
        "scientific_acceptance": "pending independent review; technical pass does not close stage 1",
    }
    save_json("validation.json", result)
    print(
        json.dumps(
            {k: v for k, v in result.items() if k not in {"raw_file_sha256", "protected_file_sha256", "summaries"}},
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        save_json("validation.json", {"outcome": "failed", "traceback": traceback.format_exc()})
        raise
