"""Write a fixed open ZeMA example and compare the actual JSONL CLI with E274."""

import argparse
import json
import subprocess
import sys

import numpy as np
from run import HERE, ROOT, detectors, folder, load


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    saved = np.load(folder(69) / "results/paths.npz")
    targets = saved["targets_76901"]
    _, _, v = load(69)["load"]()
    loss = np.abs(v[0] - saved["forecasts_76901"][0])
    train = loss[0, 0, saved["fit_76901"]]
    normal = loss[0, 0, targets[1:]].mean(axis=1)
    stream = loss[0, 1, targets[0]]
    flags = detectors(stream, train.mean(), train.std())[3]
    data = {"horizon": 60, "minimum": 10, "quota": "1/40", "tolerance": 1, "banks": {"healthy": normal.tolist()}}
    events = [
        {"position": i, "loss": float(x), "flag": bool(f)}
        for i, (x, f) in enumerate(zip(stream, flags, strict=True), 1)
    ]
    demo = HERE / "example"
    docs = {
        "plan.json": json.dumps(data, indent=2) + "\n",
        "facts.jsonl": "".join(json.dumps(x) + "\n" for x in events),
    }
    for name, payload in docs.items():
        path = demo / name
        if args.verify:
            assert path.read_text("utf8") == payload
        else:
            demo.mkdir(exist_ok=True)
            path.write_bytes(payload.encode())
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            "-m",
            "fleetcal.annotate_mae",
            str(demo / "plan.json"),
            str(demo / "facts.jsonl"),
        ],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    saved_rows = json.loads((HERE / "results/summary.json").read_text("utf8"))["hydraulic"]
    ref = next(
        r
        for r in saved_rows
        if (r["seed"], r["sensor"], r["repeat"], r["cooling"], r["delta"], r["source"]) == (76901, 1, 0, 3, 1, "CUSUM")
    )
    assert len(rows) == 60 and [r["position"] for r in rows if r["alert"]] == [ref["ticks"][0]]
    assert next(r["position"] for r in rows if r["flag"]) == ref["raw_ticks"][0]
    print(json.dumps([rows[0], *(r for r in rows if r["alert"])]))


if __name__ == "__main__":
    main()
