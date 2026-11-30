"""Replay the frozen scenario-library threshold on held-out SCADA residuals."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
E03 = ROOT.parent / "E03-scada-residuals" / "results"
ENVELOPE = ROOT.parent / "E04H-scenario-envelope"
sys.path.insert(0, str(ENVELOPE))

from envelope import TAU, H, N, observed_paths

Q = 0.005


def replay(path, threshold):
    frame = pd.read_csv(path, usecols=["target_year", "r_healthy_soft", "healthy_soft"])
    residual = frame["r_healthy_soft"].where(frame["healthy_soft"])
    ref = residual.loc[frame["target_year"].eq(2020)].iloc[:N].to_numpy()
    available = np.isfinite(ref)
    ordered = np.sort(np.abs(ref[available]))
    future = residual.loc[frame["target_year"].eq(2022)].to_numpy()
    if len(future) != 8760 or len(ref) != N or len(ordered) < 256 or ordered.std() == 0:
        raise ValueError(f"Ineligible chronological support: {path.name}")
    center = np.nanmedian(ref)
    for period, start in enumerate(range(0, len(future) - H + 1, H)):
        original = future[start : start + H]
        for mode in ("historical", "scale"):
            current = original.copy()
            if mode == "scale":
                current[TAU:] = center + 1.5 * (current[TAU:] - center)
            successes = np.flatnonzero(observed_paths(ordered, current)[:, 0] > threshold)
            yield {
                "farm": path.name.split("_")[0],
                "turbine": path.name.removesuffix(".csv.gz"),
                "period": period,
                "mode": mode,
                "first": int(successes[0]) if len(successes) else H,
                "obs": int(np.isfinite(original).sum()),
                "reference_obs": len(ordered),
            }


def main():
    threshold_path = ENVELOPE / "results" / "envelope" / "thresholds.csv"
    table = pd.read_csv(threshold_path)
    threshold = float(table.loc[np.isclose(table["q"], Q, rtol=0, atol=1e-15), "rank"].iloc[0])
    paths = sorted(E03.glob("Kelmarsh_*.csv.gz")) + sorted(E03.glob("Penmanshiel_*.csv.gz"))[:10]
    if len(paths) != 16:
        raise ValueError("Frozen replay fleet selection changed")
    records = pd.DataFrame(entry for path in paths for entry in replay(path, threshold))
    results = ROOT / "results"
    records.to_csv(results / "scada-holdout.csv", index=False)
    manifest = {
        "threshold": threshold,
        "q": Q,
        "code": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "threshold_source": hashlib.sha256(threshold_path.read_bytes()).hexdigest(),
        "files": {file.name: hashlib.sha256(file.read_bytes()).hexdigest() for file in paths},
    }
    (results / "scada-holdout.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    selected = records.loc[records["mode"].eq("historical")].copy()
    selected["flag"] = selected["first"] < H
    improved = records.loc[records["mode"].eq("scale")].copy()
    improved["timely"] = improved["first"].between(TAU, H - 1)
    print(selected.groupby("farm").agg(flag=("flag", "sum"), obs=("obs", "mean")).to_string())
    print(improved.groupby("farm")["timely"].agg(["sum", "count"]).to_string())


if __name__ == "__main__":
    main()
