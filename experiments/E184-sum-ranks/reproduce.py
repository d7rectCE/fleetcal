"""Conditional risk of one discrete normal-score sum per address and period."""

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
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import scipy
from matplotlib.figure import Figure
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
os.environ["NUMBA_DISABLE_JIT"] = "1"
from fleetcal.detectors import WINMEAN, DetectorSpec, path_max
from fleetcal.online import DualBudgetMonitor
from fleetcal.ranksums import SumRankCalibration

E182 = HERE.parent / "E182-ar-phase"
PRIOR = {
    E182 / "reproduce.py": "8d70f1b9f03609bc9ac66efe49401f2140145d0b56ae2b15b47b05f115cf8e5b",
    E182 / "results/summary.json": "1fbab297b52f4888cc8d7bed05ecd53205e00e1156a38a167b77f8d4640f9217",
}
SEEDS = (182014, 182114, 184014, 184114)
H, K, T = 720, 100, 24
DELTA, PHI = 0.7, 0.7
SIGMA = math.sqrt(1 - PHI**2)
STARTS = (0, 1, 361)
NAMES = tuple(f"a{i + 1}" for i in range(K))
WINDOWS = (6, 72)
BINS = 61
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


def shifts(window, start):
    mu = np.zeros(360)
    if start:
        mu[:] = DELTA * (1 - PHI) / SIGMA
        if start == 361:
            mu[0] = DELTA / SIGMA
    return mu.reshape(-1, window).sum(axis=1) / math.sqrt(window)


def blocks(noise, start=0, *, validate=False):
    x = np.empty_like(noise)
    x[0] = noise[0]
    for i in range(1, H):
        x[i] = PHI * x[i - 1] + SIGMA * noise[i]
    if start:
        x[start - 1 :, :10] += DELTA
    z = np.empty_like(x)
    z[0] = x[0]
    z[1:] = (x[1:] - PHI * x[:-1]) / SIGMA
    out = {}
    for window in WINDOWS:
        # Keep the entire sequence only for the E182 controls.
        scores = z.reshape(-1, window, K).sum(axis=1) / math.sqrt(window)
        half = 360 // window
        expected = noise[360:].reshape(half, window, K).sum(axis=1) / math.sqrt(window)
        expected[:, :10] += shifts(window, start)[:, None]
        check(np.max(np.abs(scores[half:] - expected)) < 1e-11, "AR innovation transform")
        if validate:
            for j in (0, 9, 10, 99):
                native = path_max(z[:, j].reshape(-1, window), [DetectorSpec(WINMEAN, window)]).ravel() * math.sqrt(
                    window
                )
                check(np.max(np.abs(native - scores[:, j])) < 1e-11, "WINMEAN")
        out[window] = scores[half:]
        if window == 72:
            out["control"] = scores
    return out


@lru_cache(maxsize=2)
def exact_grid(d):
    # Evaluate the integer polynomial at a binary base larger than any
    # coefficient, then unpack its digits independently of the package.
    scores = np.rint(-4 * ndtri((np.arange(BINS) + 0.5) / BINS)).astype(int)
    high = int(scores.max())
    width = high - int(scores.min())
    den = BINS**d
    bits = den.bit_length()
    polynomial = sum(1 << (bits * (high - int(point))) for point in scores)
    value = polynomial**d
    mask = (1 << bits) - 1
    count = 0
    tails = []
    for i in range(width * d + 1):
        count += (value >> (bits * i)) & mask
        tails.append(Fraction(count, den))
    check(count == den, "tail counts")
    plan = DualBudgetMonitor(NAMES, T)
    slopes = np.array([plan._slope(i) for i in range(1, T * K + 1)], dtype=np.int64)
    prices = []
    for p in tails:
        up = float(p)
        if up < p:
            up = math.nextafter(up, 1.0)
        cost = math.ceil(Fraction(up) * plan._units)
        if cost > plan._cap:
            break
        prices.append(cost)
    prices = np.array(prices, dtype=np.int64)
    check(len(prices) > 0 and np.all(np.diff(prices) >= 0), "step schedule")
    return scores, tails, slopes, prices


def grid_and_check(reference):
    m, d, _ = reference.shape
    c = SumRankCalibration(NAMES, reference, bins=BINS, basis="independent_ranks")
    scores, tails, slopes, prices = exact_grid(d)
    table = np.repeat(scores, (m + 1) // BINS)
    check(all(c.score_at_rank(r) == x for r, x in enumerate(table, 1)), "phase points")
    high = int(scores.max()) * d
    check(all(c.tail_at_score(high - i) == x for i, x in enumerate(tails)), "exact discrete law")
    cut = int(np.searchsorted(prices, slopes[0], side="right"))
    check(0 < cut < len(prices), "first reachable")
    for idx, accept in ((cut - 1, True), (cut, False)):
        plan = DualBudgetMonitor(NAMES, T)
        check(plan.close(1, dict.fromkeys(NAMES, tails[idx]))[0].alert == accept, "boundary")
    return c, table, tails, slopes, prices


def validate(data, reference, cal, table, tails, slopes, prices):
    highest = int(table.max()) * cal.blocks
    counts = {}
    for start, paths in data.items():
        plan = DualBudgetMonitor(NAMES, T)
        emitted = 0
        for t, path in enumerate(paths):
            actual = cal.p_values(path)
            direct = table[(reference >= path).sum(axis=0)].sum(axis=0)
            for a, item in enumerate(plan.close(t + 1, actual)):
                offset = highest - int(direct[a])
                check(actual[NAMES[a]] == tails[offset], "rank sum")
                limit = slopes[t * K + a] * (emitted + 1)
                accept = offset < len(prices) and prices[offset] <= limit
                check(item.alert == accept, "direct decision")
                emitted += int(item.alert)
        counts[str(start)] = emitted
    return counts


def convolve(p):
    # Each input row is a probability vector for the shortfall from the
    # largest integer score. Sum from the left to avoid 1-CDF cancellation.
    check(np.min(p) >= -1e-12 and np.max(np.abs(p.sum(axis=1) - 1)) < 1e-11, "block pmf")
    mass = np.ones(1)
    for row in p:
        mass = np.convolve(mass, row.clip(0, 1))
    check(abs(1 - mass.sum()) < 1e-11, "sum pmf")
    return np.cumsum(mass).clip(0, 1)


def from_cumulative(table, probs):
    levels = table[np.r_[np.flatnonzero(np.diff(table)), len(table) - 1]]
    mass = np.diff(probs, axis=-1, prepend=0.0, append=1.0)
    out = np.zeros((*mass.shape[:-1], int(levels[0] - levels[-1]) + 1))
    out[..., levels[0] - levels] = mass
    return out


def conditional(reference, table, window, prices):
    boundaries = np.flatnonzero(np.diff(table))
    cutoff = np.sort(reference, axis=0)[::-1][boundaries].transpose(2, 1, 0)
    laws = {}
    for start in STARTS:
        mean = shifts(window, start)
        scores = cutoff[:10] if start else cutoff
        probabilities = ndtr(mean[None, :, None] - scores)
        mass = from_cumulative(table, probabilities)
        laws[start] = np.stack([convolve(row)[: len(prices)] for row in mass])
    return laws


def matching(e182, window):
    d = 360 // window
    scores, tails, slopes, prices = exact_grid(d)
    pos = int(np.searchsorted(prices, slopes[0], side="right")) - 1
    out = {"first_probability": float(tails[pos]), "exact": str(tails[pos]), "minimum_sum": int(scores.max() * d - pos)}
    for m in (60, 121):
        table = np.repeat(scores, (m + 1) // BINS)
        boundaries = np.flatnonzero(np.diff(table)) + 1
        check(all(np.diff(boundaries) > 0), "integer masses")
        distinct = sorted({float(x) for s in STARTS for x in shifts(window, s)})
        phase = {}
        errors = []
        for mu in distinct:
            integrals = [e182.integrals(m, int(r), mu) for r in boundaries]
            errors.extend(x[1] for x in integrals)
            phase[mu] = from_cumulative(table, np.array([x[0] for x in integrals]))
        power = {}
        for start in STARTS:
            p = np.stack([phase[float(x)] for x in shifts(window, start)])
            power[str(start)] = float(convolve(p)[pos])
        check(abs(power["0"] - float(tails[pos])) < 1e-12, "equal marginal probability")
        out[str(m)] = {"power": power, "max_error": max(errors)}
    for start in STARTS[1:]:
        a = out["60"]["power"][str(start)]
        loss = out["121"]["power"][str(start)] - a
        out[f"onset{start}"] = {
            "loss": loss,
            "pass": a - TOL >= 0.8 and loss + TOL <= 0.05,
            "fail": a + TOL < 0.8 or loss - TOL > 0.05,
        }
    return out


def smoke(e182):
    rng = np.random.default_rng(184013)
    noise = rng.standard_normal((H, K))
    cases = {s: blocks(noise, s, validate=True) for s in STARTS}
    e182.check_count()
    for window in WINDOWS:
        d = 360 // window
        for m in (60, 121):
            reference = rng.standard_normal((m, d, K))
            cal, table, tails, slopes, prices = grid_and_check(reference)
            validate({s: [cases[s][window]] for s in STARTS}, reference, cal, table, tails, slopes, prices)
            conditional(reference, table, window, prices)
    print("E184 smoke OK")


def history(seed):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 0]))
    items = [blocks(rng.standard_normal((H, K)), validate=i in (0, 59, 120)) for i in range(121)]
    banks = {k: np.stack([item[k] for item in items]) for k in (*WINDOWS, "control")}
    rng = np.random.default_rng(np.random.SeedSequence([seed, 1]))
    paths = {k: {s: [] for s in STARTS} for k in banks}
    for t in range(T):
        noise = rng.standard_normal((H, K))
        for s in STARTS:
            value = blocks(noise, s if t >= 6 else 0, validate=True)
            for k in paths:
                paths[k][s].append(value[k])
    return banks, paths


def compute(e182):
    older = json.loads((E182 / "results/summary.json").read_text(encoding="utf-8"))
    seen = {(x["seed"], x["m"], x["required"], x["start"]): x for x in older["series"]}
    matches = {str(w): matching(e182, w) for w in WINDOWS}
    series = []
    hashes = {}
    for seed in SEEDS:
        banks, paths = history(seed)
        hashes[str(seed)] = {str(k): hashlib.sha256(v.tobytes()).hexdigest() for k, v in banks.items()}
        if seed in SEEDS[:2]:
            check(hashes[str(seed)]["control"] == older["bank_hashes"][str(seed)], "E182 bank")
        for m in (60, 121):
            old = banks["control"][:m]
            ordered = np.sort(old, axis=0)[::-1]
            for k in (5, 7):
                slopes, prices = e182.grid(m, k)
                direct = e182.validate(old, paths["control"], k, slopes, prices)
                thresholds = ordered[: len(prices)].transpose(1, 2, 0)
                cdfs = {s: e182.cdf(thresholds, k, s) for s in STARTS}
                for start in STARTS:
                    result = e182.evaluate(cdfs[0], cdfs[start], slopes, prices, start)
                    record = dict(seed=seed, m=m, required=k, start=start, verified_alerts=direct[str(start)], **result)
                    if seed in SEEDS[:2]:
                        check(record == seen[(seed, m, k, start)], ("E182 replay", seed, m, k, start))
                    series.append({"method": f"order{k}", **record})
            for window in WINDOWS:
                ref = banks[window][:m]
                cal, table, tails, slopes, prices = grid_and_check(ref)
                direct = validate(paths[window], ref, cal, table, tails, slopes, prices)
                cdfs = conditional(ref, table, window, prices)
                for start in STARTS:
                    result = e182.evaluate(cdfs[0], cdfs[start], slopes, prices, start)
                    series.append(
                        dict(
                            seed=seed,
                            m=m,
                            method=f"sum{window}",
                            start=start,
                            verified_alerts=direct[str(start)],
                            **result,
                        )
                    )
        print("Bank checked", seed, flush=True)
    conclusions = []
    for window in WINDOWS:
        for start in STARTS[1:]:
            relevant = [r for r in series if r["method"] == f"sum{window}" and r["start"] in (0, start)]
            powers = [r for r in relevant if r["start"]]
            power = all(x["power_pass"] for x in powers)
            risk = all(x["risk_pass"] for x in relevant)
            target = matches[str(window)][f"onset{start}"]
            failed = (
                any(x["power_fail"] for x in powers)
                or target["fail"]
                or any(max(x["EV"]) - TOL > 0.05 for x in relevant)
            )
            verdict = "pass" if risk and power and target["pass"] else "fail" if failed else "unresolved"
            conclusions.append(
                {
                    "window": window,
                    "start": start,
                    "power_pass": power,
                    "risk_pass": risk,
                    "matched_pass": target["pass"],
                    "verdict": verdict,
                }
            )
    return {
        "series": series,
        "matches": matches,
        "conclusions": conclusions,
        "discrepancies": 0,
        "bank_hashes": hashes,
        "shifts": {str(w): {str(t): shifts(w, t).tolist() for t in STARTS} for w in WINDOWS},
    }


def addresses(summary):
    rows = ["seed,method,m,onset,address,zero_previous_lower,probability"]
    for row in summary["series"]:
        if row["start"]:
            prefix = [row[k] for k in ("seed", "method", "m", "start")]
            for i, (lo, p) in enumerate(zip(row["zero_previous_lower"], row["first_by_address"], strict=True), 1):
                rows.append(",".join(map(str, [*prefix, i, lo, p])))
    return ("\n".join(rows) + "\n").encode()


def plot(summary):
    fig = Figure(figsize=(10.5, 5), layout="constrained")
    axes = fig.subplots(1, 2, sharex=True, sharey=True)
    methods = {
        "sum6": "Сумма 60 × 6 ч",
        "sum72": "Сумма 5 × 72 ч",
        "order5": "5 из 10, по 72 ч",
        "order7": "7 из 10, по 72 ч",
    }
    for ax, start in zip(axes, STARTS[1:], strict=True):
        ax.set_title(f"Начало с часа {start}")
        ax.axvline(0.8, color="#222", linestyle="--", linewidth=1)
        for i, method in enumerate(methods):
            for m, delta, color in [(60, -0.12, "#af4321"), (121, 0.12, "#14678b")]:
                x = [
                    row["first_min"]
                    for row in summary["series"]
                    if row["start"] == start and row["m"] == m and row["method"] == method
                ]
                ax.plot([min(x), max(x)], [i + delta] * 2, color=color)
                ax.scatter(x[:2], [i + delta] * 2, color=color, marker="o", s=27, label=f"{m}, E182" if not i else None)
                ax.scatter(
                    x[2:], [i + delta] * 2, color=color, marker="x", s=38, label=f"{m}, новые" if not i else None
                )
        ax.set_xlim(-0.02, 1.02)
        ax.set_yticks(range(4), list(methods.values()))
        ax.grid(axis="x", alpha=0.22)
        ax.set_xlabel("Минимальная вероятность заявки")
    axes[0].invert_yaxis()
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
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
    smoke(e182)
    if args.smoke:
        return
    summary = compute(e182)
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
                for name in ("detectors", "online", "phases", "panel", "fleet", "period", "ranksums")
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
    print("E184 0 discrepancies", summary["conclusions"])


if __name__ == "__main__":
    main()
