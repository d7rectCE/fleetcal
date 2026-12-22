"""Build and test the local standard-library demo without installing dependencies."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
RELEASE = CODE.parent / "releases/fleetcal-e283.pyz"


def build():
    files = {
        "__main__.py": (HERE / "portable.py").read_bytes(),
        "demo.py": (HERE / "demo.py").read_bytes(),
        "fleetcal/__init__.py": b"",
    }
    saved = (HERE / "results/manifest.json").read_bytes()
    files["results/manifest.json"] = saved
    for name, expected in json.loads(saved)["outputs"].items():
        if name == "banks.json":
            continue
        data = (HERE / "results" / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == expected
        files["results/" + name] = data
    old = json.loads((HERE.parent / "E275-open-flag/results/summary.json").read_bytes())
    for key in ("open_mae", "mae_tolerance", "annotate_mae"):
        name = f"fleetcal/{key}.py"
        files[name] = (CODE / name).read_bytes()
        assert hashlib.sha256(files[name]).hexdigest() == old["inputs"][name]
    for name in ("facts.jsonl", "plan.json"):
        files["zema/" + name] = (HERE.parent / "E274-november-mae/example" / name).read_bytes()
    files["SOURCES.txt"] = (
        """Local research demonstration. Derived alarm records with normalized scores, no online delivery.
Wind: Kelmarsh and Penmanshiel, Greenbyte / ENGIE, archived telemetry and logs as in E88/E107.
https://zenodo.org/records/16807551 and https://zenodo.org/records/16807304
HVAC: field RTU F3 data, Granderson et al., https://doi.org/10.1038/s41597-023-02197-w
ZeMA: TS1 errors and CUSUM flags derived from N. Helwig, E. Pignanelli, A. Schütze (2015),
Condition monitoring of hydraulic systems, UCI, https://doi.org/10.24432/C5CW21
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
See code/experiments/E283-fleet-priority/report/REPORT.md in the project for limitations.
"""
    ).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for k, v in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(k, (2026, 12, 18, 0, 0, 0)), v, compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


def check(payload):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "demo.pyz"
        path.write_bytes(payload)

        def read(*args):
            return json.loads(
                subprocess.check_output([sys.executable, "-I", "-B", "-S", "-X", "utf8", str(path), *args], cwd=tmp)
            )

        assert read()["wind_total"]["hits"]["rank"] == 37.5
        assert "target_events" not in read("2024-01-31")
        assert list(read("2024-01-31", "--reveal")["target_events"]) == ["Kelmarsh-4"]
        for key in ("28101", "28102"):
            date = json.loads((HERE / "results" / f"{key}.jsonl").read_bytes().splitlines()[0])["date"]
            assert read(date, "--archive", key)["archive"] == key
        timeline = read("zema")["timeline"]
        assert [t["position"] for t in timeline] == [1, 10, 60]
        assert timeline[1]["p_period"] == "1/40" and timeline[1]["first_flag"] == 1 and timeline[1]["alert"]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    a = parser.parse_args()
    data = build()
    check(data)
    if a.verify or RELEASE.exists():
        assert data == RELEASE.read_bytes()
    else:
        RELEASE.write_bytes(data)
    print(RELEASE.name, len(data), hashlib.sha256(data).hexdigest())
