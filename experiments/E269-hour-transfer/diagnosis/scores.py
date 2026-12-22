"""Export early daily scores, check the CLI, and split Brier denominators."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import run as core


def calculate(kind, verify):
    meta = json.loads((core.OUT / f"{kind}.json").read_bytes())
    allx, grid, names, begin, start, width, f, _ = {
        "sdwpf": lambda: core.sources.wind(core.old),
        "bdg2": core.sources.buildings,
        "dwd": core.sources.stations,
    }[kind]()
    assert names == meta["names"]
    ext = core.background(allx[100:])
    end = begin + 90 * 24 * f
    stop = end + 60 * 24 * f
    hour = grid.hour.to_numpy(dtype=np.int32)
    month = grid.month.to_numpy(dtype=np.int32) - 1
    annual = kind == "dwd"
    labels = core.MODES if annual else core.MODES[:4]
    sums = np.zeros((len(labels), 60, 24))
    seen = np.zeros((60, 24), int)
    late = {"full": 0.0, "adaptive": 0.0}
    count = 0
    if annual:
        n = int(np.sum(grid.year < 2025))
        phase = grid[:n].day_of_year.to_numpy(dtype=int) - 1
        phase -= grid[:n].is_leap_year & (phase >= 59)
    for i, x in enumerate(allx[:100]):
        history = (x[:n], ext[:n], hour[:n], phase) if annual else None
        tables = core.fit_tables(x[begin:end], ext[begin:end], hour[begin:end], history)
        y = x[end:stop]
        seen += (y >= 0).reshape(60, 24, f).sum(axis=-1)
        for j, k in enumerate(labels):
            p = core.predict(tables[k], y, ext[end:stop], month[end:stop], hour[end:stop], x[end - 6 : end])
            sums[j] += np.where(y >= 0, (y - p) ** 2, 0).reshape(60, 24, f).sum(axis=-1)
        tables["adaptive"] = core.freeze(tables, meta["selection"])
        for g in range(12):
            if not meta["available"][100 * g + i]:
                continue
            cut = start + width * g
            sl = slice(cut, cut + width)
            idx = np.flatnonzero(x[sl] >= 0)[:720]
            count += len(idx)
            for k in late:
                p = core.predict(tables[k], x[sl], ext[sl], month[sl], hour[sl], x[cut - 6 : cut])
                late[k] += float(((x[sl][idx] - p[idx]) ** 2).sum())
    scores = np.where(seen >= 90 * f, sums / np.maximum(seen, 1), np.nan)
    doc = {
        "scores": {
            k: [[None if np.isnan(v) else v for v in day] for day in a] for k, a in zip(labels, scores, strict=True)
        }
    }
    file = HERE / "report" / f"{kind}-scores.json"
    data = json.dumps(doc, allow_nan=False).encode()
    if verify:
        assert file.read_bytes() == data
    else:
        file.write_bytes(data)
    outcome = json.loads(
        subprocess.check_output(
            [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.choose_hours", str(file)], cwd=core.CODE
        )
    )
    assert outcome["by_hour"] == meta["selection"]
    return {
        "all": sum(meta["nctl"]),
        "eligible": count,
        "brier_eligible": {k: v / count for k, v in late.items()},
        "sha256": core.sources.sha(file),
    }


if __name__ == "__main__":
    os.environ["UV_OFFLINE"] = "1"
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    result = {}
    for k in core.SETS:
        result[k] = calculate(k, args.verify)
        print(k, result[k], flush=True)
    file = HERE / "report" / "coverage.json"
    data = json.dumps(result, indent=2).encode()
    if args.verify:
        assert file.read_bytes() == data
    else:
        file.write_bytes(data)
