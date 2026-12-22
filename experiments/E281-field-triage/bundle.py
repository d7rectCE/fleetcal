"""Package the diagnostic CLI and verify an isolated Colchester replay."""

import argparse
import hashlib
import io
import json
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT.parent / "releases/fleetcal-e281.zip"
sys.path.insert(0, str(ROOT))


def build():
    e = runpy.run_path(str(HERE / "run.py"))
    old = e["old"]
    cfg = old["SITES"]["Colchester"]
    summary = json.loads((HERE / "results/summary.json").read_bytes())
    with ZipFile(e["E09"] / "input/field.zip") as src:
        frame, sha = old["load"](src, cfg["normal"])
    if sha != summary["csv"][cfg["normal"]]:
        raise ValueError("source changed")
    profile = old["Profile"](old["take"](frame, cfg["fit"]), "outdoor")
    day = old["take"](frame, cfg["test"]).iloc[:144]
    x = (profile.errors(day) / profile.scale)[:, 0]
    start = pd.Timestamp(summary["sites"]["Colchester"]["reference"]["cooling_split"]["start"])
    entries = {
        "README.md": (ROOT / "docs/field-readiness.md").read_bytes(),
        "reference.jsonl": (HERE / "results/Colchester-cooling_split.jsonl").read_bytes(),
        "day.jsonl": b"".join(
            e["encoded"]({"time": int((t - start).total_seconds()), "x": float(v)})
            for t, v in zip(day.index, x, strict=True)
        ),
        "overview.json": (HERE / "report/overview.json").read_bytes(),
        "river-score.md": (
            "# Скор River и поправка за период\n\n## Как читать запись"
            + (ROOT / "docs/river-score.md").read_text("utf8").split("## Как читать запись", 1)[1]
        ).encode(),
        "requirements.txt": b"river==0.26.1\nnumpy==2.3.5\nscipy==1.18.1\nnumba==0.68.1\n",
        "fleetcal/__init__.py": b"from .river_flag import FleetCal as FleetCal\n",
        "river-flag.md": (
            "# Значимость предупреждения\n\n"
            + (ROOT / "docs/river-flag.md").read_text("utf8").split("## Какой вопрос")[1].split("\n", 1)[1]
        ).encode(),
        "source.txt": b"LBNL, FDD Data Sets RTU, field data, Colchester, Site2_Unfaulted.csv. Outdoor profile residuals, cooling split.\nhttps://fdddata.lbl.gov/data/Simulated_LBNL_FDD_Data_Sets_RTU/LBNL_FDD_Data_Sets_RTU.pdf\nSHA-256 CSV "
        + sha.encode()
        + b"\n",
    }
    for name in ("_river_score", "river_score", "river_flag", "annotate_score", "readiness", "review_flag"):
        key = f"fleetcal/{name}.py"
        entries[key] = (ROOT / key).read_bytes()
    with tempfile.TemporaryDirectory() as folder:
        for name, blob in entries.items():
            path = Path(folder) / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(blob)
        cmd = [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            "-m",
            "fleetcal.review_flag",
            "reference.jsonl",
            "day.jsonl",
            "--step",
            "600",
            "--cycle",
            "144",
            "--horizon",
            "144",
            "--streams",
            "2",
            "--periods",
            "30",
            "--seed",
            "28100",
        ]
        proc = subprocess.run(cmd, cwd=folder, check=True, capture_output=True)
        lines = proc.stdout.splitlines()
        entries["expected.jsonl"] = b"\n".join(lines) + b"\n"
        plan, *events = map(json.loads, lines)
        if len(events) != 144 or plan["quota"] != "1/1200" or plan["reference"]["status"] != "incompatible":
            raise ValueError("invalid plan")
        saved = [
            json.loads(line)
            for line in (HERE / "results/Colchester-28101-normal-flags.jsonl").read_bytes().splitlines()
        ]
        actual = [(row["observations"], row["score"], row["review"]) for row in events if row["drift_detected"]]
        target = [
            (row["observations"], row["score"], row["triage"])
            for row in saved
            if row["channel"] == "cooling_split" and row["date"] == "2021-06-01"
        ]
        if actual != target or not target or any(row["suppress"] for row in events):
            raise ValueError("River replay mismatch")
        print(plan, actual)
    out = io.BytesIO()
    with ZipFile(out, "w") as z:
        for name, body in sorted(entries.items()):
            z.writestr(ZipInfo(name, date_time=(2026, 12, 18, 0, 0, 0)), body, compress_type=ZIP_DEFLATED)
    return out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    blob = build()
    if args.verify:
        if OUT.read_bytes() != blob:
            raise ValueError("ZIP mismatch")
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_bytes(blob)
    print(OUT.name, len(blob), hashlib.sha256(blob).hexdigest())
