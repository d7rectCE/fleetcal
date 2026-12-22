"""Uniform bias stress for shared-center AR innovations and symmetric scores."""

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
from scipy.special import ndtri

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
os.environ["NUMBA_DISABLE_JIT"] = "1"
from fleetcal.online import DualBudgetMonitor

E182 = HERE.parent / "E182-ar-phase"
E184 = HERE.parent / "E184-sum-ranks"
E187 = HERE.parent / "E187-symmetric-ranks"
PRIOR = {
    E187 / "reproduce.py": "fddd3a5bb577b1f364389079674998379ca27bdc8ed61ff96e1b22f896aad6c5",
    E187 / "results/summary.json": "463c446c83d6c378635d3f27b64b61e4e134e54fac2e1698abd66a90efab2f3b",
    E184 / "reproduce.py": "2fe81f74303b429a3390307cd8ea551da5fb1669f56b253d494f458f0a3215e3",
    E184 / "results/summary.json": "952c6017d2002c53eb8cd8ff03e535ea97aa7229ff8affc02721c19f387097eb",
    E182 / "reproduce.py": "8d70f1b9f03609bc9ac66efe49401f2140145d0b56ae2b15b47b05f115cf8e5b",
    E182 / "results/summary.json": "1fbab297b52f4888cc8d7bed05ecd53205e00e1156a38a167b77f8d4640f9217",
}
SEEDS = (182014, 182114, 184014, 184114, 187014, 187114)
H, K, T = 720, 100, 24
STARTS = (0, 1, 361)
NAMES = tuple(f"a{i + 1}" for i in range(K))
PHI = 0.7
SIGMA = math.sqrt(1 - PHI**2)
SCALE = math.sqrt(6) * (1 - PHI) / SIGMA
BIAS = (-0.1, -0.05, 0.0, 0.05, 0.1)
RADIUS = float(ndtri(0.995) * math.sqrt(6 / (359 * 100 * 60)))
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


def innovations(noise, bias, start):
    x = np.empty_like(noise)
    x[0] = noise[0]
    for i in range(1, H):
        x[i] = PHI * x[i - 1] + SIGMA * noise[i]
    x += bias
    if start:
        x[start - 1 :, :10] += 0.7
    return (x[1:] - PHI * x[:-1]) / SIGMA


def centers(seed, bank):
    # Recreate the same first 60 panels. Hours 2..360 alone estimate location.
    rng = np.random.default_rng(np.random.SeedSequence([seed, 0]))
    total = 0.0
    for i in range(60):
        noise = rng.standard_normal((H, K))
        total += noise[1:360].sum()
        check(
            np.max(np.abs(noise[360:].reshape(60, 6, K).sum(axis=1) / math.sqrt(6) - bank[i])) < 1e-11,
            "early sample paired with later bank",
        )
    return -math.sqrt(6) * total / (359 * 100 * 60)


def offsets(residual):
    return {**{str(b): b * SCALE for b in BIAS}, "minus": -RADIUS, "plus": RADIUS, "fitted": residual}


def threshold_bank(ref, c):
    return np.concatenate([ref, -ref - 2 * c, np.full_like(ref[:1], -c)], axis=0)


def smoke(old, base, sym):
    old.check_count()
    rng = np.random.default_rng(189013)
    noise = rng.standard_normal((H, K))
    cases = {s: base.blocks(noise, s, validate=True)[6] for s in STARTS}
    for b in BIAS:
        # Estimate only from a reference under the null. The verification
        # path can already carry a level shift during the first half.
        reference = innovations(noise, b, 0)[:359]
        check(np.max(np.abs(reference - noise[1:360] - b * SCALE / math.sqrt(6))) < 1e-11, "center estimation")
        for onset in STARTS:
            u = innovations(noise, b, onset)
            late = u[359:].reshape(60, 6, K).sum(axis=1) / math.sqrt(6)
            check(np.max(np.abs(late - cases[onset] - b * SCALE)) < 1e-11, "translation of raw path")
            corrected = late - reference.mean() * math.sqrt(6)
            check(
                np.max(np.abs(corrected - cases[onset] + noise[1:360].mean() * math.sqrt(6))) < 1e-11,
                "centering invariant",
            )
    for m in (60, 121):
        ref = rng.standard_normal((m, 60, K))
        for signed in (True, False):
            last = None
            previous = None
            setup = sym.grid_and_check if signed else base.grid_and_check
            for c in sorted(offsets(0.0).values()):
                cal, table, tails, slopes, prices = setup(ref + c)
                original = threshold_bank(ref, c) if signed else ref
                plan = DualBudgetMonitor(NAMES, T)
                emitted = 0
                pts = []
                events = []
                for period, s in enumerate(STARTS, 1):
                    path = cases[s]
                    direct = table[(original >= path).sum(axis=0)].sum(axis=0)
                    actual = cal.p_values(path + c)
                    for a, item in enumerate(plan.close(period, actual)):
                        diff = int(table.max() * 60 - direct[a])
                        check(actual[NAMES[a]] == tails[diff], "shifted rank")
                        limit = slopes[(period - 1) * K + a] * (emitted + 1)
                        check(item.alert == (diff < len(prices) and prices[diff] <= limit), "shifted decision")
                        emitted += int(item.alert)
                        events.append(item.alert)
                    pts.extend(direct)
                pts = np.array(pts)
                events = np.array(events)
                if last is not None:
                    check(np.all(pts >= last) and np.all(events >= previous), "monotonicity")
                    if not signed:
                        check(np.array_equal(pts, last) and np.array_equal(events, previous), "ordinary invariance")
                last, previous = pts, events
    print("E189 smoke OK", flush=True)


def stages(slopes, prices):
    # The maximum of h(j)/j occurs at a jump of h. A repeated stage uses
    # the last attainable cdf value, which is also its largest one.
    j = (prices[None, :] + slopes[:, None] - 1) // slopes[:, None]
    return np.where(j <= np.arange(1, K * T + 1)[:, None], 1.0 / j, 0.0)


def risk(old, cdfs, slopes, prices, rate, start):
    result = old.evaluate(cdfs[0], cdfs[start], slopes, prices, start)
    healthy = np.ones((T, K), bool)
    if start:
        healthy[6:, :10] = False
    zero = np.searchsorted(prices, slopes, side="right")
    null = np.column_stack([np.zeros(K), cdfs[0]])
    first = null[np.arange(K * T) % K, zero]
    if start:
        changed = np.column_stack([np.zeros(10), cdfs[start]])
        affected = ~healthy.ravel()
        first[affected] = changed[np.flatnonzero(affected) % K, zero[affected]]
    prev = np.cumprod(np.r_[1.0, 1.0 - first[:-1]])
    lower = float((prev * first)[healthy.ravel()].sum())
    if not start:
        check(abs(lower - (1 - np.prod(1.0 - first))) < 1e-10, "full null probability")
    upper = float(rate[healthy.ravel()].sum())
    check(lower <= result["sup_upper"] + TOL and lower <= upper + TOL, "FDP bracket")
    result.update(sup_lower=max(0.0, lower - TOL), sup_uniform=upper + TOL, first_false=lower)
    result["sup_upper"] = min(result["sup_upper"], upper + TOL, 1.0, 1.0 if start else lower + TOL)
    result["risk_pass"] = bool(result["EV_upper"] <= 0.05 and result["sup_upper"] <= 0.05)
    return result


def summary_group(series):
    upper = max(r["EV_upper"] for r in series)
    sup = max(r["sup_upper"] for r in series)
    low = max(r["sup_lower"] for r in series)
    power = min(r["first_min"] for r in series if r["start"])
    ok = upper <= 0.05 and sup <= 0.05 and power - TOL >= 0.8
    failed = upper - 2 * TOL > 0.05 or low > 0.05 or power + TOL < 0.8
    return {
        "EV": upper,
        "sup_upper": sup,
        "sup_lower": low,
        "minimum": power,
        "verdict": "pass" if ok else "fail" if failed else "unresolved",
    }


def compute(old, base, sym):
    prior = json.loads((E187 / "results/summary.json").read_text(encoding="utf-8"))
    seen = {(r["seed"], r["m"], r["method"], r["start"]): r for r in prior["series"]}
    series = []
    fitted = {}
    grids = {}
    for name, obj, bins in (("sum6", base, 61), ("signed6", sym, 122)):
        scores, _, slopes, prices = obj.exact_grid(60)
        grids[name] = scores, slopes, prices, stages(slopes, prices), bins
    for seed in SEEDS:
        bank = base.history(seed)[0][6]
        check(hashlib.sha256(bank.tobytes()).hexdigest() == prior["bank_hashes"][str(seed)], "E187 bank")
        residual = centers(seed, bank)
        fitted[str(seed)] = residual
        for m in (60, 121):
            ref = bank[:m]
            for name, (scores, slopes, prices, weights, bins) in grids.items():
                signed = name == "signed6"
                cases = offsets(residual) if signed else {"invariant": 0.0}
                table = np.repeat(scores, (m + 1) * (2 if signed else 1) // bins)
                previous = {}
                for label, c in sorted(cases.items(), key=lambda x: x[1]):
                    cut = threshold_bank(ref, c) if signed else ref
                    cdfs = base.conditional(cut, table, 6, prices)
                    rate = np.max(weights * np.tile(cdfs[0], (T, 1)), axis=1)
                    for start in STARTS:
                        record = risk(old, cdfs, slopes, prices, rate, start)
                        if c == 0.0:
                            source = seen[seed, m, name, start]
                            for key in ("EV", "EV_upper", "sup_count", "sup_envelope", "EV_envelope"):
                                check(record[key] == source[key], ("E187 replay", seed, m, start, key))
                            if start:
                                check(record["first_by_address"] == source["first_by_address"], "power replay")
                        if start in previous:
                            prev = previous[start]
                            check(np.min(np.array(record["EV"]) - prev["EV"]) >= -TOL, "EV monotonicity")
                            check(prev["sup_uniform"] <= record["sup_uniform"] + TOL, "FDP bound monotonicity")
                            if start:
                                check(
                                    np.min(np.array(record["first_by_address"]) - prev["first_by_address"]) >= -TOL,
                                    "power monotonicity",
                                )
                        previous[start] = record
                        series.append(dict(seed=seed, m=m, method=name, offset=label, c=c, start=start, **record))
        print("Bank checked", seed, flush=True)
    conclusions = {}
    for label in [*(str(b) for b in BIAS), "fitted", "uniform", "invariant"]:
        for m in (60, 121):
            for onset in STARTS[1:]:
                labels = {"minus", "plus"} if label == "uniform" else {label}
                group = [r for r in series if r["m"] == m and r["start"] in (0, onset) and r["offset"] in labels]
                summary = summary_group(group)
                if label == "uniform":
                    # The count-based FDP estimate itself need not be monotone.
                    bound = max(r["sup_uniform"] for r in group if r["offset"] == "plus")
                    if bound > 0.05 and summary["verdict"] == "pass":
                        summary["verdict"] = "unresolved"
                    summary["sup_upper"] = bound
                conclusions[f"{label},{m},{onset}"] = summary
    return {
        "series": series,
        "fit_errors": fitted,
        "radius": RADIUS,
        "radius_raw": RADIUS / SCALE,
        "scale": SCALE,
        "conclusions": conclusions,
        "discrepancies": 0,
    }


def addresses(summary):
    rows = ["seed,method,m,offset,phase_bias,onset,address,zero_previous_lower,probability"]
    for row in summary["series"]:
        if row["start"]:
            prefix = [row[k] for k in ("seed", "method", "m", "offset", "c", "start")]
            for i, (lo, p) in enumerate(zip(row["zero_previous_lower"], row["first_by_address"], strict=True), 1):
                rows.append(",".join(map(str, [*prefix, i, lo, p])))
    return ("\n".join(rows) + "\n").encode()


def plot(summary):
    fig = Figure(figsize=(11, 4.2), layout="constrained")
    axes = fig.subplots(1, 3)
    for ax, metric, title in zip(
        axes, ("EV", "sup_upper", "minimum"), ("Максимум E[V]", "Границы SupFDR", "Минимум мощности"), strict=True
    ):
        ax.axhline(0.8 if metric == "minimum" else 0.05, color="#222", linestyle="--", linewidth=1)
        for m, color in ((60, "#af4321"), (121, "#14678b")):
            vals = [summary["conclusions"][f"{b},{m},361"] for b in BIAS]
            ax.plot(BIAS, [x[metric] for x in vals], marker="o", color=color, label=f"m = {m}")
            if metric == "sup_upper":
                ax.plot(BIAS, [x["sup_lower"] for x in vals], marker="x", color=color, linestyle=":")
        ax.set_title(title)
        ax.set_xticks(BIAS)
        ax.set_xlabel("Ошибка центра в уровнях")
        ax.grid(alpha=0.22)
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
    smoke(e182, base, sym)
    if args.smoke:
        return
    summary = compute(e182, base, sym)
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
    print("E189 0 discrepancies", {k: v["verdict"] for k, v in summary["conclusions"].items()})


if __name__ == "__main__":
    main()
