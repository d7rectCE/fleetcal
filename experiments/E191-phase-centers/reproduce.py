"""Independent phase center estimates and conditional fixed-bank plan risks."""

import argparse
import hashlib
import io
import json
import math
import os
import platform
import runpy
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import scipy
from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
os.environ["NUMBA_DISABLE_JIT"] = "1"

E182 = HERE.parent / "E182-ar-phase"
E184 = HERE.parent / "E184-sum-ranks"
E187 = HERE.parent / "E187-symmetric-ranks"
E189 = HERE.parent / "E189-center-bias"
PRIOR = {
    E189 / "reproduce.py": "b85ff6843d53b2ad42cd7e0edbf7078374895b0af2f5f2dc3f332549ff5b2c1f",
    E189 / "results/summary.json": "b8824343d8c5de19213771fa98da308ef8b45d9919da4a133cc644cfc38cf505",
    E187 / "reproduce.py": "fddd3a5bb577b1f364389079674998379ca27bdc8ed61ff96e1b22f896aad6c5",
    E187 / "results/summary.json": "463c446c83d6c378635d3f27b64b61e4e134e54fac2e1698abd66a90efab2f3b",
    E184 / "reproduce.py": "2fe81f74303b429a3390307cd8ea551da5fb1669f56b253d494f458f0a3215e3",
    E184 / "results/summary.json": "952c6017d2002c53eb8cd8ff03e535ea97aa7229ff8affc02721c19f387097eb",
    E182 / "reproduce.py": "8d70f1b9f03609bc9ac66efe49401f2140145d0b56ae2b15b47b05f115cf8e5b",
    E182 / "results/summary.json": "1fbab297b52f4888cc8d7bed05ecd53205e00e1156a38a167b77f8d4640f9217",
}
SEEDS = (182014, 182114, 184014, 184114, 187014, 187114, 191014, 191114)
H, K, T = 720, 100, 24
STARTS = (0, 1, 361)
NAMES = tuple(f"a{i + 1}" for i in range(K))
PHI = 0.7
SIGMA = math.sqrt(1 - PHI**2)
SCALE = math.sqrt(6) * (1 - PHI) / SIGMA
BIAS = (-0.1, -0.05, 0.0, 0.05, 0.1)
SD = math.sqrt(6 / (359 * 100))
TOL = 1e-8


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def sha(path):
    data = path.read_bytes()
    if path.suffix in (".py", ".json", ".csv", ".md"):
        data = data.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        data = data.split("\n## Результат".encode(), 1)[0].rstrip() + b"\n"
    return hashlib.sha256(data).hexdigest()


def encode(x):
    return (json.dumps(x, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()


def shifted(c):
    return c[:, None]


def translated_thresholds(ref, delta):
    zero = np.broadcast_to(-delta, ref[:1].shape)
    return np.concatenate([ref, -ref - 2 * delta, zero], axis=0)


def estimate(early):
    check(early.shape == (60, 359, K), "independent early samples")
    return math.sqrt(6) * early.mean(axis=(1, 2))


def smoke(old, base, sym, common):
    old.check_count()
    rng = np.random.default_rng(191013)
    # First 60 independent panels supply one early estimate each.
    raw = rng.standard_normal((60, H, K))
    early = raw[:, 1:360]
    late = raw[:, 360:].reshape(60, 60, 6, K).sum(axis=2) / math.sqrt(6)
    residual = -estimate(early)
    query = rng.standard_normal((H, K))
    observed = {s: base.blocks(query, s, validate=True)[6] for s in STARTS}
    for b in BIAS:
        x = np.empty_like(raw)
        x[:, 0] = raw[:, 0]
        for i in range(1, H):
            x[:, i] = PHI * x[:, i - 1] + SIGMA * raw[:, i]
        x += b
        z = (x[:, 1:] - PHI * x[:, :-1]) / SIGMA
        fitted = estimate(z[:, :359])
        check(np.max(np.abs(b * SCALE - fitted - residual)) < 1e-11, "bias cancellation")
        corrected = z[:, 359:].reshape(60, 60, 6, K).sum(axis=2) / math.sqrt(6) - shifted(fitted)
        check(np.max(np.abs(corrected - late - shifted(residual))) < 1e-11, "centered bank")
        for s in STARTS:
            test = common.innovations(query, b, s)[359:].reshape(60, 6, K).sum(axis=1) / math.sqrt(6) - shifted(fitted)
            check(np.max(np.abs(test - observed[s] - shifted(residual))) < 1e-11, "centered test")
    check_grid = sym.exact_grid(60)
    scores = check_grid[0]
    check(scores[0] > scores[1] and np.sum(scores == scores[0]) == 1, "unique maximum group")
    for m in (60, 121):
        bank = np.concatenate([late, rng.standard_normal((m - 60, 60, K))]) + shifted(residual)
        checks = sym.grid_and_check(bank)
        delta = shifted(residual)
        cut = translated_thresholds(bank - delta, delta)
        check(np.max(np.abs(cut - (sym.mirror(bank) - delta))) < 1e-11, "translated thresholds")
        paths = {s: [observed[s] + shifted(residual)] for s in STARTS}
        sym.validate(paths, bank, *checks)
    print("E191 smoke OK", flush=True)


def centers(seed, bank):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 0]))
    x = np.empty((60, 359, K))
    for j in range(60):
        raw = rng.standard_normal((H, K))
        x[j] = raw[1:360]
        expected = raw[360:].reshape(60, 6, K).sum(axis=1) / math.sqrt(6)
        check(np.max(np.abs(expected - bank[j])) < 1e-11, "shared early and late inputs")
    return -estimate(x)


def compute(old, base, sym, common):
    earlier = json.loads((E187 / "results/summary.json").read_text(encoding="utf-8"))
    fitted = json.loads((E189 / "results/summary.json").read_text(encoding="utf-8"))["fit_errors"]
    series = []
    errors = {}
    hashes = {}
    _, _, slopes, prices = sym.exact_grid(60)
    weights = common.stages(slopes, prices)
    for seed in SEEDS:
        banks, paths = base.history(seed)
        bank = banks[6]
        c = centers(seed, bank)
        errors[str(seed)] = c.tolist()
        hashes[str(seed)] = hashlib.sha256(bank.tobytes()).hexdigest()
        if seed in SEEDS[:6]:
            check(hashes[str(seed)] == earlier["bank_hashes"][str(seed)], "bank identity")
            check(abs(c.mean() - fitted[str(seed)]) < 1e-11, "E189 shared center")
        delta = shifted(c)
        adjusted = {s: [a + delta for a in paths[6][s]] for s in STARTS}
        for m in (60, 121):
            ref = bank[:m]
            checks = sym.grid_and_check(ref + delta)
            direct = sym.validate(adjusted, ref + delta, *checks)
            table = checks[1]
            cutoff = translated_thresholds(ref, delta)
            cdfs = base.conditional(cutoff, table, 6, prices)
            # Compare the reduced thresholds against literal corrected scores,
            # expressed in unshifted query coordinates, including the zero row.
            alternate = base.conditional(sym.mirror(ref + delta) - delta, table, 6, prices)
            check(all(np.max(np.abs(alternate[s] - cdfs[s])) < 1.0e-11 for s in STARTS), "threshold identity")
            rate = np.max(weights * np.tile(cdfs[0], (T, 1)), axis=1)
            for s in STARTS:
                row = common.risk(old, cdfs, slopes, prices, rate, s)
                series.append(dict(seed=seed, m=m, start=s, verified_alerts=direct[str(s)], **row))
        print("Bank checked", seed, flush=True)
    conclusions = {}
    for m in (60, 121):
        for onset in STARTS[1:]:
            group = [r for r in series if r["m"] == m and r["start"] in (0, onset)]
            conclusions[f"{m},{onset}"] = common.summary_group(group)
    return {
        "series": series,
        "fit_errors": errors,
        "bank_hashes": hashes,
        "sd": SD,
        "conclusions": conclusions,
        "discrepancies": 0,
    }


def addresses(summary):
    rows = ["seed,m,onset,address,zero_previous_lower,probability"]
    for row in summary["series"]:
        if row["start"]:
            prefix = [row[k] for k in ("seed", "m", "start")]
            for i, (lo, p) in enumerate(zip(row["zero_previous_lower"], row["first_by_address"], strict=True), 1):
                rows.append(",".join(map(str, [*prefix, i, lo, p])))
    return ("\n".join(rows) + "\n").encode()


def plot(summary):
    fig = Figure(figsize=(11, 4.5), layout="constrained")
    axes = fig.subplots(1, 2)
    for ax, start in zip(axes, STARTS[1:], strict=True):
        ax.axhline(0.8, color="#222", linestyle="--", linewidth=1)
        for m, color, d in ((60, "#af4321", -0.10), (121, "#14678b", 0.10)):
            vals = [r["first_min"] for r in summary["series"] if r["m"] == m and r["start"] == start]
            ax.scatter(np.arange(len(vals)) + d, vals, color=color, label=f"m = {m}", s=36)
        ax.axvline(5.5, color="#888", linestyle=":")
        ax.set_xticks(np.arange(len(SEEDS)), SEEDS, rotation=30)
        ax.set_title(f"Начало с часа {start}")
        ax.set_xlabel("Семя опоры")
        ax.set_ylabel("Минимальная вероятность заявки")
        ax.grid(axis="y", alpha=0.22)
    axes[0].legend()
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=145)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for arg in ("smoke", "run", "verify"):
        group.add_argument("--" + arg, action="store_true")
    args = parser.parse_args()
    for path, sig in PRIOR.items():
        check(sha(path) == sig, path)
    e182 = SimpleNamespace(**runpy.run_path(str(E182 / "reproduce.py")))
    base = SimpleNamespace(**runpy.run_path(str(E184 / "reproduce.py")))
    sym = SimpleNamespace(**runpy.run_path(str(E187 / "reproduce.py")))
    common = SimpleNamespace(**runpy.run_path(str(E189 / "reproduce.py")))
    smoke(e182, base, sym, common)
    if args.smoke:
        return
    summary = compute(e182, base, sym, common)
    artifacts = {"results/summary.json": encode(summary), "report/addresses.csv": addresses(summary)}
    stat = HERE / "results/status.json"
    if args.run:
        for key, data in artifacts.items():
            dest = HERE / key
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(data)
        img = HERE / "report/minima.png"
        img.write_bytes(plot(summary))
        files = [
            Path(__file__).resolve(),
            HERE / "README.md",
            *PRIOR,
            *[
                CODE / "fleetcal" / (name + ".py")
                for name in ("detectors", "online", "phases", "panel", "fleet", "period", "ranksums", "signed_ranks")
            ],
        ]
        manifest = {
            "state": "complete",
            "hash_scope": "SHA-256 LF-normalized, README through pre-results section",
            "versions": {
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "python": platform.python_version(),
                "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
            },
            "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in files},
            "artifacts": {k: sha(HERE / k) for k in (*artifacts, "report/minima.png")},
        }
        stat.write_bytes(encode(manifest))
    saved = json.loads(stat.read_text(encoding="utf-8"))
    check(saved["state"] == "complete", "status")
    for group_name, prefix in [("sources", CODE), ("artifacts", HERE)]:
        for name, value in saved[group_name].items():
            check(sha(prefix / name) == value, name)
    for key, data in artifacts.items():
        check(data == (HERE / key).read_bytes().replace(b"\r\n", b"\n"), key)
    print("E191 0 discrepancies", {k: v["verdict"] for k, v in summary["conclusions"].items()})


if __name__ == "__main__":
    main()
