"""Reproducible source bundle. Compare 120 independent CLI outputs to NYISO."""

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
OUT = ROOT.parent / "releases/fleetcal-e277.zip"


def build():
    raw = (HERE.parent / "E276-river-score/results/nyiso.jsonl").read_bytes()
    source = [json.loads(s) for s in raw.splitlines()]
    rows = [r for r in source if r["zone"] == "WEST" and r["detector"] == "PageHinkley"][:120]
    entries = {
        "README.md": (ROOT / "docs/river-flag.md")
        .read_bytes()
        .replace(b"../experiments/E277-river-flag/README.md", b"protocol.md")
        + "\nСводка проверки находится в overview.json, журнал флагов двух серий — в flags.jsonl. Пример и ожидаемый вывод находятся в example.jsonl и expected.jsonl. Скрипты воспроизведения исследований доступны в полном репозитории.\n".encode(),
        "flags.jsonl": (HERE / "results/flags.jsonl").read_bytes(),
        "overview.json": (HERE / "report/overview.json").read_bytes(),
        "river-score.md": (ROOT / "docs/river-score.md").read_bytes(),
        "protocol.md": (HERE / "README.md")
        .read_bytes()
        .replace(b"../../docs/river-flag.md", b"README.md")
        .replace(b"../E276-river-score/README.md", b"river-score.md")
        .replace(b"[\xd0\x98\xd1\x82\xd0\xbe\xd0\xb3](report/REPORT.md).", b""),
        "requirements.txt": b"river==0.26.1\nnumpy==2.3.5\nscipy==1.18.1\nnumba==0.68.1\n",
        "fleetcal/__init__.py": b"from .river_flag import FleetCal as FleetCal\n",
        "example.jsonl": "".join(json.dumps({"x": s["input"]}) + "\n" for s in rows).encode(),
    }
    for f in ("_river_score", "river_score", "river_flag", "annotate_flag", "annotate_score"):
        path = f"fleetcal/{f}.py"
        entries[path] = (ROOT / path).read_bytes()
    with tempfile.TemporaryDirectory() as work:
        for path, body in entries.items():
            dest = Path(work) / path
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(body)
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                "-m",
                "fleetcal.annotate_flag",
                "--seed",
                "276120",
                "--flag-seed",
                str(28001 + 2 * 2**32),
                "example.jsonl",
            ],
            cwd=work,
            capture_output=True,
            check=True,
        )
        lines = proc.stdout.splitlines()
        entries["expected.jsonl"] = b"\n".join(lines) + b"\n"
        actual = [json.loads(s) for s in lines]
        if len(actual) != 120 or len(rows) != 120:
            raise ValueError("incomplete replay")
        for a, b in zip(actual, rows, strict=True):
            if not {k: v for k, v in b.items() if k not in ("zone", "input")}.items() <= a.items():
                raise ValueError("E276 mismatch")
        saved = [json.loads(s) for s in entries["flags.jsonl"].splitlines()]
        expected = [
            {k: v for k, v in row.items() if k not in ("zone", "seed")}
            for row in saved
            if row["zone"] == "WEST"
            and row["detector"] == "PageHinkley"
            and row["observations"] <= 120
            and row["seed"] == 28001
        ]
        if not expected or [row for row in actual if row["drift_detected"]] != expected:
            raise ValueError("E277 mismatch")
    buf = io.BytesIO()
    with ZipFile(buf, "w") as archive:
        for path, body in sorted(entries.items()):
            archive.writestr(ZipInfo(path, date_time=(2026, 12, 18, 0, 0, 0)), body, compress_type=ZIP_DEFLATED)
    return buf.getvalue()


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
    print(OUT.name, len(blob), hashlib.sha256(blob).hexdigest(), "120/120")
