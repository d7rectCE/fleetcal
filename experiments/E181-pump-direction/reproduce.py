"""Prespecified signed flow deficit on the untouched E179 pump split."""

import argparse
import importlib.util
import io
import json
import platform
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(CODE))
from fleetcal.detectors import CUSUM, _path_max_row

BASE = HERE.parent / "E179-real-null-audit"
SPEC = importlib.util.spec_from_file_location("e179", BASE / "reproduce.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
check = audit.check
PUMP_SHA = "c8112d1ee731fca66c12da4db36e8430c9df9dab06b8cd203f5e126663f43667"
NAMES = {"cusum": "CUSUM", "mean": "Среднее", "ph": "PH"}
GROUPS = {"normal": slice(0, 304), "weak": slice(304, 584), "strong": slice(584, 864)}
CONFIGS = {"fixed60": "Макс. 60", "rank60": "Ранг 60", "fixed125": "Макс. 125", "rank125": "Ранг 125"}


def directional(z):
    path = np.empty_like(z, dtype=float)
    current = np.zeros(len(z))
    for t in range(z.shape[1]):
        current = np.maximum(0.0, current + z[:, t] - 0.25)
        path[:, t] = current
    maximum = getattr(_path_max_row, "py_func", _path_max_row)
    out = np.empty(1)
    for row, expected in zip(z, path.max(axis=1), strict=True):
        maximum(row, np.array([CUSUM]), np.array([0.25]), out)
        check(out[0] == expected, "CUSUM recurrence")
    return path


def summary(times):
    return {name: audit.summary(times[indices]) for name, indices in GROUPS.items()}


def hindsight(path):
    maxima = path.max(axis=(1, 2))
    check(maxima.shape == (864,) and np.all(np.isfinite(maxima)), "complete finite paths")
    threshold = float(np.sort(maxima[:304])[-16])
    passed = path[:, :, 0] > threshold
    times = np.where(passed.any(axis=1), passed.argmax(axis=1) + 1, 0)[:, None]
    result = summary(times)
    candidates = np.r_[-np.inf, np.unique(maxima)]
    accepted = maxima[:, None] > candidates[None, :]
    budget = accepted[:304].sum(axis=0) <= 15
    for name in ("weak", "strong"):
        best = int(accepted[GROUPS[name]].sum(axis=0)[budget].max())
        check(result[name]["found"] == best, ("ceiling", name))
    check(np.min(candidates[budget]) == threshold and result["normal"]["found"] <= 15, "best threshold")
    return {"threshold": threshold, "tested": len(candidates), **result}


def smoke():
    test = np.array([[0.0, 0.0, 0.0], [1.0, 1.0, 0.0], [-1.0, -1.0, -1.0]])
    check(np.array_equal(directional(test), [[0.0, 0.0, 0.0], [0.75, 1.5, 1.25], [0.0, 0.0, 0.0]]), "direction")
    a = np.ones((864, 60, 1))
    a[:14, 0] = 2
    a[304:584, -1] = 2
    a[584:, 29] = 3
    x = hindsight(a)
    check(x["normal"]["found"] == 14 and x["strong"]["by30"] == 280 and x["weak"]["by30"] == 0, "ties")
    times, ranks, _ = audit.decisions(("FS1",), np.ones((60, 1)), a[[0, 14, 304]], True)
    check(times[:, 0].tolist() == [1, 0, 60] and ranks.tolist() == [1, 61, 1], "strict")
    print("E181 smoke passed")


def read_inputs():
    payload = (BASE / "results/pump.json").read_bytes().replace(b"\r\n", b"\n")
    check(audit.digest(payload) == PUMP_SHA and audit.digest(audit.ZIP.read_bytes()) == audit.ZIP_SHA, "inputs")
    old = json.loads(payload)
    with ZipFile(audit.ZIP) as z:
        data = z.read("profile.txt")
        check(audit.digest(data) == audit.PROFILE_SHA, "profile")
        profile = np.loadtxt(io.BytesIO(data), dtype=int)
        with z.open("FS1.txt") as f:
            raw = np.loadtxt(f)
    check(raw.shape == (2205, 600) and np.isfinite(raw).all(), "FS1")
    measured = raw.reshape(2205, 60, 10).mean(axis=-1)
    fit, bank, test = audit.roles(profile, "pump")
    for group, indices in [("fit", fit), ("bank", bank), ("audit", test)]:
        check(old[group] == indices.tolist(), group)
    forecast = np.median(measured[fit], axis=0)
    scale = max(0.1, float(np.median(np.abs(measured[fit] - forecast))))
    check(forecast[:, None].tolist() == old["training"]["forecast"] and [scale] == old["training"]["scale"], "fit")
    deficit = forecast - measured[np.r_[bank, test]]
    cusum = directional(deficit / scale)
    endpoint = np.full_like(cusum, -np.inf)
    endpoint[:, -1] = deficit.mean(axis=1)
    ph = np.stack([audit.native(row) for row in np.abs(deficit) / scale])
    flags = [[int(i), int(t + 1), 0, float(ph[i, t])] for i, t in np.argwhere(np.isfinite(ph))]
    check(flags == old["native_events_bank_then_audit"], "native PH")
    return old, {"cusum": cusum[:, :, None], "mean": endpoint[:, :, None], "ph": ph[:, :, None]}


def compute():
    old, paths = read_inputs()
    details = {"fit": old["fit"], "bank": old["bank"], "audit": old["audit"], "records": {}, "scores": {}}
    stats = {"strategies": {}, "ceilings": {}, "grid": {}, "inspection": {}}
    native = audit.baseline(paths["ph"][125:])["native_first"]
    check(native.tolist() == old["records"]["native_first"]["times"], "baseline PH")
    stats["baseline"] = summary(native)
    for kind, values in paths.items():
        ref = values[:125].max(axis=1)
        query = values[125:]
        stats["ceilings"][kind] = hindsight(query)
        details["scores"][kind] = values.max(axis=1)[:, 0].tolist()
        for config in CONFIGS:
            fixed = config.startswith("fixed")
            m = 60 if config.endswith("60") else 125
            key = f"{kind}_{config}"
            times, ranks, diag = audit.decisions(("FS1",), ref[-m:], query, fixed)
            details["records"][key] = {"times": times.tolist(), "ranks": ranks.tolist()}
            if kind == "ph":
                check(details["records"][key] == old["records"][key], "PH replay")
            stats["strategies"][key] = {"calibration": diag, **summary(times)}
            if fixed:
                stats["grid"][kind + str(m)] = audit.score_grid(ranks[:304], m)
            else:
                check(ranks.tolist() == details["records"][f"{kind}_fixed{m}"]["ranks"], "same grid")
            if key == "cusum_fixed60":
                for seed in [181001, 181002]:
                    indices = np.random.Generator(np.random.PCG64(seed)).choice(304, 152, replace=False)
                    found = int(np.count_nonzero(times[indices]))
                    stats["inspection"][str(seed)] = {
                        "sampled": 152,
                        "observed": found,
                        "total_interval": audit.inspect_interval(304, 152, found),
                    }
    target = stats["strategies"]["cusum_fixed60"]
    checks = {
        "active": target["calibration"]["ready"],
        "budget": target["normal"]["found"] <= 15,
        "sensitivity": target["strong"]["found"] >= 168,
    }
    stats["checks"] = checks
    stats["passed"] = all(checks.values())
    stats["whole_grid"] = stats["grid"]["cusum60"]["first_violation"] is None
    return stats, details


def plot(stats):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(11, 6), layout="constrained")
    axes = fig.subplots(1, 2, sharey=True)
    colors = ["#064967", "#167960", "#794522"]
    keys = [f"{name}_{config}" for name in NAMES for config in CONFIGS]
    labels = [f"{label} · {cfg}" for label in NAMES.values() for cfg in CONFIGS.values()]
    positions = np.array([i * 5 + j for i in range(3) for j in range(4)])
    counts = [stats["strategies"][k]["normal"]["found"] for k in keys]
    fig.suptitle(f"FS1 · максимум ложных назначений среди показанных правил — {max(counts)}/304")
    for ax, group, title in zip(
        axes, ("strong", "weak"), ("Сильная утечка, из 280", "Слабая утечка, из 280"), strict=True
    ):
        data = [stats["strategies"][k][group]["found"] for k in keys]
        if group == "strong":
            ax.axvline(168, ls="--", color="#a24416")
        ax.barh(positions, data, color=np.repeat(colors, 4), height=0.66)
        ax.set_yticks(positions, labels)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_xlim(0, 320)
        ax.set_title(title, fontsize=12)
        for pos, n in zip(positions, data, strict=True):
            ax.text(n + 3, pos, str(n), va="center", fontsize=10)
    axes[0].invert_yaxis()
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=130)
    return b.getvalue()


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for name in ("smoke", "run", "verify"):
        group.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        return
    stats, details = compute()
    data = {
        "results/summary.json": audit.encode(stats, pretty=True),
        "results/records.json": audit.encode(details),
        "report/flow.png": plot(stats),
    }
    files = [
        Path(__file__).resolve(),
        BASE / "reproduce.py",
        *[CODE / "fleetcal" / f"{name}.py" for name in ("detectors", "panel", "fleet", "period")],
    ]
    manifest = {
        "state": "complete",
        "inputs": {"zip": audit.ZIP_SHA, "profile": audit.PROFILE_SHA, "E179_pump": PUMP_SHA},
        "sources": {
            file.relative_to(CODE).as_posix(): audit.digest(file.read_bytes().replace(b"\r\n", b"\n")) for file in files
        },
        "versions": {
            "python": platform.python_version(),
            "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
            **{p: version(p) for p in ("river", "numpy", "scipy", "matplotlib")},
        },
        "artifacts": {name: audit.digest(value) for name, value in data.items()},
    }
    path = HERE / "results/status.json"
    if args.run:
        for name, value in data.items():
            dest = HERE / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(value)
        path.write_bytes(audit.encode(manifest, pretty=True))
    check(json.loads(path.read_text(encoding="utf-8")) == manifest, "manifest")
    for name, value in data.items():
        saved = (HERE / name).read_bytes()
        if name.endswith(".json"):
            saved = saved.replace(b"\r\n", b"\n")
        check(value == saved, name)
    print("E181 verified", stats["checks"], stats["whole_grid"])


if __name__ == "__main__":
    main()
