"""Read-only E01P revision checks, apart from this directory's evidence outputs; no simulations."""

import difflib
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUEUE = HERE.parent
ROOT = QUEUE.parents[1]
sys.path.insert(0, str(QUEUE))
import confirmation_runner as runner


def main():
    archive_dir = HERE / "revisions" / "before-budget-amendment-2026-11-16"
    old = json.loads((archive_dir / "manifest.json").read_text(encoding="utf-8"))
    current = json.loads((QUEUE / "manifest.json").read_text(encoding="utf-8"))
    runner.verify_snapshot(current)
    checks = {}
    checks["previous_manifest_digest"] = runner.manifest_digest(old)
    checks["manifest_digest"] = runner.manifest_digest(current)
    checks["source_snapshot_sha256"] = runner.file_hash(QUEUE / "source_snapshot.zip")
    checks["previous_snapshot_sha256"] = runner.file_hash(archive_dir / "source_snapshot.zip")
    runner.require(
        checks["previous_manifest_digest"] == "24d5acd5742ea2349bbcc49712b04d0c823e461d8da952ca55fec7215f994e61",
        "Unexpected previous manifest",
    )
    runner.require(
        checks["previous_snapshot_sha256"] == "3fe96e074ead55ff0350ac64c75b1cb1789763fe4354d587effd369c32e1a32e",
        "Previous archive changed",
    )
    excluded = {"files", "full_wall_budget_hours", "duration_policy", "duration_policy_amended"}
    runner.require(
        {k: v for k, v in old.items() if k not in excluded} == {k: v for k, v in current.items() if k not in excluded},
        "Non-policy manifest fields changed",
    )
    checks["all_nonpolicy_manifest_fields_unchanged"] = True
    runner.require("full_wall_budget_hours" not in current, "Obsolete hard budget retained")
    runner.require(current["duration_policy"] == "forecast_only_no_hard_deadline", "Wrong duration policy")
    pilot_path = HERE / "pilot.json"
    pilot = json.loads(pilot_path.read_text(encoding="utf-8"))
    runner.require(pilot["compute_hashes"] == runner.compute_hashes(), "Pilot compute sources changed")
    runner.require(pilot["completed"] is True, "Pilot incomplete")
    checks["pilot_compute_hashes_current"] = True
    checks["pilot_sha256"] = runner.file_hash(pilot_path)
    checks["pilot_repeated"] = False
    checks["duration_forecasts_hours"] = {
        "central": pilot["predicted_wall_hours_central"],
        "engineering_allowance": pilot["predicted_wall_hours_upper"],
        "workers": pilot["workers"],
        "guaranteed_upper_bound": False,
        "launch_gate": False,
    }
    protected = json.loads((HERE / "budget_revision_before.json").read_text(encoding="utf-8"))
    changed = [rel for rel, digest in protected.items() if runner.file_hash(ROOT.parent / rel) != digest]
    checks["protected_files_checked"] = len(protected)
    checks["protected_files_changed"] = changed
    runner.require(not changed, "Protected file changed")
    changed_sources = []
    diff = []
    with zipfile.ZipFile(archive_dir / "source_snapshot.zip") as old_zip:
        runner.require(old_zip.testzip() is None, "Previous ZIP CRC failed")
        for rel in sorted(set(old["files"]) | set(current["files"])):
            if old["files"].get(rel) == current["files"].get(rel):
                continue
            changed_sources.append(rel)
            before = old_zip.read(rel).decode("utf-8").splitlines(keepends=True) if rel in old["files"] else []
            after = (ROOT / rel).read_text(encoding="utf-8").splitlines(keepends=True)
            diff.extend(difflib.unified_diff(before, after, fromfile="previous/" + rel, tofile="current/" + rel))
    (HERE / "budget_revision_sources.diff").write_text("".join(diff), encoding="utf-8")
    checks["changed_or_added_pinned_sources"] = changed_sources
    tests = json.loads((HERE / "budget_gate_tests_execution.json").read_text(encoding="utf-8"))
    runner.require(tests["exit_code"] == 0 and tests["new_simulations"] is False, "Gate tests failed")
    checks["gate_tests_exit_code"] = tests["exit_code"]
    checks["evaluation_results_exist"] = (runner.EXPERIMENT / "results").exists()
    checks["approval_exists"] = (QUEUE / "full_launch_approval.json").exists()
    checks["run_status_exists"] = (QUEUE / "status.json").exists()
    runner.require(
        not any(checks[k] for k in ("evaluation_results_exist", "approval_exists", "run_status_exists")),
        "Full-run artifact or approval unexpectedly present",
    )
    checks["independent_prelaunch_review"] = "pending"
    checks["full_run_started"] = False
    checks["validation_passed"] = True
    runner.atomic_json(HERE / "budget_revision_checks.json", checks)
    print(json.dumps(checks, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
