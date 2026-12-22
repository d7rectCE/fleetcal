"""Exercise the CLI on one fixed technical fleet. No calibration selection or tuning."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np


def main(cal):
    groups = [[str(i + 20 * j) for i in range(20)] for j in range(5)]
    u = np.random.default_rng(42).integers(400, size=(100, 1440))
    x = np.zeros_like(u)
    x[:, 0] = u[:, 0] < 60
    for j in range(1, 1440):
        x[:, j] = u[:, j] < (24 + 240 * x[:, j - 1] + 48 * ((j >= 863) & (np.arange(100) % 20 == 0)))
    plan = {"histories": {str(i): p.tolist() for i, p in enumerate(x[:, :720])}, "groups": groups}
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "plan.json"
        p.write_text(json.dumps(plan))
        text = "\n".join(
            json.dumps({"address": str(i), "tick": j + 1, "error": int(x[i, j + 720])})
            for j in range(720)
            for i in range(100)
        )
        r = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.annotate_small", str(p), str(cal)],
            capture_output=True,
            check=False,
            text=True,
            input=text,
        )
        assert r.returncode == 0, r.stderr[:300]
        rows = [json.loads(line) for line in r.stdout.splitlines()]
        assert len(rows) == 72000
        assert all((row["address"], row["tick"]) == (str(i % 100), i // 100 + 1) for i, row in enumerate(rows))
        assert [(z["address"], z["tick"]) for z in rows if z["candidate"]] == [
            ("0", 228),
            ("20", 243),
            ("40", 297),
            ("60", 377),
            ("80", 452),
        ]
        assert all(z["alert"] == (z["candidate"] and z["p"] <= 0.0005) for z in rows)
        alerts = [(z["address"], z["tick"], z["p"]) for z in rows if z["alert"]]
        assert len({a for a, _, _ in alerts}) == len(alerts)
        assert all(z["flags"] and z["candidate"] and z["p"] <= 0.0005 for z in rows if z["alert"])
        print(json.dumps({"technical_only": True, "rows": len(rows), "alerts": alerts}, allow_nan=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
