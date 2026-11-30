"""Read existing experiment metadata only; never launch or rewrite a calculation."""

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPERIMENTS = ROOT / "experiments"
sys.path.insert(0, str(ROOT))
FOLDERS = {
    "B": "E01B-level-confirmation",
    "C": "E01C-fleet-correction",
    "D": "E01D-slow-null-diagnostic",
    "E": "E01E-ar-estimation",
    "F": "E01F-latent-absolute",
    "G": "E01G-double-bootstrap",
    "H": "E01H-oracle-tolerance",
    "I": "E01I-detector-portfolio",
    "J": "E01J-seasonal-options",
    "K": "E01K-panel-options",
    "L": "E01L-calibrator-screen",
    "M": "E01M-robust-loss",
    "N": "E01N-two-channel",
    "O": "E01O-context-misspecification",
}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot():
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    records, errors, queues, extras = {}, [], {}, {}
    specs = []
    for name in ("E01-feasibility", "E02-calibration-robustness"):
        source = EXPERIMENTS / name / "exps.py"
        spec = importlib.util.spec_from_file_location(name.replace("-", "_"), source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        specs.append((name, module.build_tasks(), None))
    queue_names = ["stage1_queue", "mechanism_queue", "breadth_queue"]
    if (EXPERIMENTS / "independent_queue" / "manifest.json").exists():
        queue_names.append("independent_queue")
    for queue in queue_names:
        directory = EXPERIMENTS / queue
        manifest = read_json(directory / "manifest.json")
        manifest_digest = hashlib.sha256(
            json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        mismatches = [rel for rel, expected in manifest["files"].items() if digest(ROOT / rel) != expected]
        errors.extend(f"{queue}: source mismatch {rel}" for rel in mismatches)
        queues[queue] = {
            "status_before": read_json(directory / "status.json"),
            "manifest_digest": manifest_digest,
            "source_files_verified": len(manifest["files"]),
            "source_mismatches": mismatches,
        }
        specs.append((queue, manifest["tasks"], manifest_digest))
    # A fixed directory snapshot avoids treating newly committed atomic files as missing inconsistently.
    all_existing = {
        p
        for directory in EXPERIMENTS.iterdir()
        if directory.is_dir()
        for p in (directory / "results").rglob("*.npz")
        if not p.name.endswith(".tmp.npz")
    }
    expected_paths = set()
    for queue, tasks, manifest_digest in specs:
        for task in tasks:
            legacy = manifest_digest is None
            cfg = task["cfg"]
            if legacy:
                folder, cid = queue, task["id"]
                block = cfg.get("block", task["exp"])
                path = EXPERIMENTS / folder / "results" / task["exp"] / f"{cid}__c{task['chunk']:04d}.npz"
            else:
                folder, cid, block = FOLDERS[task["group"]], task["cid"], task["group"]
                path = EXPERIMENTS / folder / "results" / f"{cid}_{task['chunk']:04d}.npz"
            expected_paths.add(path)
            key = f"{folder}/{block}/{cid}"
            record = records.setdefault(
                key,
                {
                    "key": key,
                    "queue": queue,
                    "folder": folder,
                    "block": block,
                    "cid": cid,
                    "configuration": cfg,
                    "logical_key": f"{folder}/{block}/" + canonical({k: v for k, v in cfg.items() if k != "cohort"}),
                    "planned_parts": 0,
                    "planned_repeats": 0,
                    "present_parts": 0,
                    "metadata_checked_parts": 0,
                    "metadata_checked_repeats": 0,
                    "present_repeats": 0,
                    "stage": cfg.get("stage", "evaluation"),
                    "unit": "park" if block in ("e5", "fleet", "C", "K", "N") else "period",
                    "card": f"experiments/{folder}/README.md",
                    "numeric_report": f"experiments/{folder}/report/REPORT.md",
                },
            )
            record["planned_parts"] += 1
            record["planned_repeats"] += task["reps"]
            if path not in all_existing:
                continue
            record["present_parts"] += 1
            record["present_repeats"] += task["reps"]
            # Inventory every filename, inspect one representative payload per configuration.
            # Full numerical/raw-file audit is a separate operation (already done for B/C/D).
            if record["metadata_checked_parts"]:
                continue
            try:
                with np.load(path, allow_pickle=False) as data:
                    meta = json.loads(str(data["meta" if legacy else "task"]))
                    if any(meta.get(k) != v for k, v in task.items()):
                        raise ValueError("task metadata mismatch")
                    if not legacy and str(data["manifest"]) != manifest_digest:
                        raise ValueError("manifest digest mismatch")
                    if "example_result" not in record:
                        record["example_result"] = str(path.relative_to(ROOT)).replace("\\", "/")
                        record["array_shapes"] = {
                            k: list(data[k].shape) for k in data.files if k not in ("meta", "task", "manifest")
                        }
                        record["labels"] = {
                            k: data[k].tolist()
                            for k in ("det_names", "detectors", "methods", "variants", "schemes", "river_names")
                            if k in data.files
                        }
                record["metadata_checked_parts"] += 1
                record["metadata_checked_repeats"] += task["reps"]
            except Exception as error:  # noqa: BLE001 -- record every unreadable artifact
                errors.append(f"{path.relative_to(ROOT)}: {error}")
    for path in sorted(all_existing - expected_paths):
        extras[str(path.relative_to(ROOT)).replace("\\", "/")] = (
            "not in current task builders/manifests; may be auxiliary cache"
        )
    by_block = {}
    for record in records.values():
        record["status"] = (
            "complete_files"
            if record["present_parts"] == record["planned_parts"]
            else "partial"
            if record["present_parts"]
            else "pending"
        )
        key = f"{record['folder']}/{record['block']}"
        block = by_block.setdefault(
            key,
            {
                "folder": record["folder"],
                "block": record["block"],
                "unit": record["unit"],
                "logical_keys": set(),
                "seed_configurations": 0,
                **dict.fromkeys(
                    ("planned_parts", "planned_repeats", "present_parts", "present_repeats", "metadata_checked_parts"),
                    0,
                ),
                "stages": Counter(),
            },
        )
        block["logical_keys"].add(record["logical_key"])
        block["seed_configurations"] += 1
        for name in ("planned_parts", "planned_repeats", "present_parts", "present_repeats", "metadata_checked_parts"):
            block[name] += record[name]
        block["stages"][record["stage"]] += record["present_repeats"]
    for block in by_block.values():
        block["configurations"] = len(block.pop("logical_keys"))
    for queue, values in queues.items():
        values["status_after"] = read_json(EXPERIMENTS / queue / "status.json")
    result = {
        "snapshot_started": started,
        "snapshot_finished": datetime.now().astimezone().isoformat(timespec="seconds"),
        "scope": "Full expected-file inventory for E01/E02 and all registered queue manifests; one NPZ metadata/labels sample per available seed configuration. Counts use filenames and planned repetitions; complete_files is not a full payload audit or scientific acceptance. No simulations.",
        "definitions": {
            "configuration": "Parameters and scenario, with breadth seed cohorts combined; different detectors/arms stored together do not inflate this count",
            "repeat": "Period or whole park; training repeats included where stage=train",
        },
        "queues": queues,
        "blocks": list(by_block.values()),
        "configurations": list(records.values()),
        "unmapped_npz": extras,
        "errors": errors,
    }
    (HERE / "inventory.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Реестр конфигураций и файлов результатов",
        "",
        f"Снимок: {result['snapshot_started']} — {result['snapshot_finished']}.",
        "",
        result["scope"],
        "",
        "## Блоки",
        "",
        "| Блок | Конфигурации | С seed-когортами | Части готовы/план | Повторы готовы/план | Единица |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for block in by_block.values():
        lines.append(
            f"| {block['folder']}/{block['block']} | {block['configurations']} | {block['seed_configurations']} | {block['present_parts']}/{block['planned_parts']} | {block['present_repeats']}/{block['planned_repeats']} | {block['unit']} |"
        )
    lines += [
        "",
        "## Все конфигурации",
        "",
        "Параметры перечислены полностью. Это индекс, а не новые научные вердикты; различия схем/детекторов внутри файлов указаны в inventory.json.",
        "",
        "| Блок / ID | Параметры | Части | Повторы | Статус |",
        "|---|---|---:|---:|---|",
    ]
    for r in records.values():
        lines.append(
            f"| {r['folder']}/{r['block']}/{r['cid']} | `{canonical(r['configuration'])}` | {r['present_parts']}/{r['planned_parts']} | {r['present_repeats']}/{r['planned_repeats']} | {r['status']} |"
        )
    lines += [
        "",
        "## Непривязанные NPZ и ошибки",
        "",
        "```json",
        json.dumps({"unmapped_npz": extras, "errors": errors}, ensure_ascii=False, indent=2),
        "```",
        "",
    ]
    (HERE / "INVENTORY.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps({"blocks": result["blocks"], "errors": errors, "unmapped_npz": extras}, ensure_ascii=False),
        flush=True,
    )


if __name__ == "__main__":
    snapshot()
