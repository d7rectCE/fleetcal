"""Build a small reproducible source ZIP and exercise the CLI outside the repository."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT.parent / "releases" / "fleetcal-e276.zip"


def build():
    raw = (HERE / "results/nyiso.jsonl").read_bytes()
    log = [json.loads(s) for s in raw.splitlines()]
    example = [s for s in log if s["zone"] == "WEST" and s["detector"] == "PageHinkley"][:120]
    entries = {
        "README.md": (ROOT / "docs/river-score.md").read_bytes(),
        "fleetcal/__init__.py": b"from .river_score import FleetCal as FleetCal\n",
        "requirements.txt": b"river==0.26.1\nnumpy==2.3.5\nscipy==1.18.1\nnumba==0.68.1\n",
        "example.jsonl": "".join(json.dumps({"x": s["input"]}) + "\n" for s in example).encode(),
        "expected.jsonl": "".join(
            json.dumps({k: v for k, v in s.items() if k not in ("zone", "input")}) + "\n" for s in example
        ).encode(),
        "nyiso.jsonl": raw,
    }
    for f in ("_river_score", "river_score", "annotate_score"):
        path = f"fleetcal/{f}.py"
        entries[path] = (ROOT / path).read_bytes()
    buf = io.BytesIO()
    with ZipFile(buf, "w") as archive:
        for path, body in sorted(entries.items()):
            archive.writestr(ZipInfo(path, date_time=(2026, 12, 18, 0, 0, 0)), body, compress_type=ZIP_DEFLATED)
    return buf.getvalue()


def check(blob):
    with tempfile.TemporaryDirectory() as work, ZipFile(io.BytesIO(blob)) as archive:
        archive.extractall(work)
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                "-m",
                "fleetcal.annotate_score",
                "--detector",
                "ph",
                "--horizon",
                "720",
                "--seed",
                "276120",
                "example.jsonl",
            ],
            cwd=work,
            capture_output=True,
            check=True,
        )
        if proc.stdout.splitlines() != archive.read("expected.jsonl").splitlines():
            raise ValueError("PH replay mismatch")
        if len(proc.stdout.splitlines()) != 120:
            raise ValueError("incomplete replay")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    blob = build()
    check(blob)
    if args.verify:
        if OUT.read_bytes() != blob:
            raise ValueError("ZIP mismatch")
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_bytes(blob)
    print(OUT.name, len(blob), hashlib.sha256(blob).hexdigest(), "120/120")
