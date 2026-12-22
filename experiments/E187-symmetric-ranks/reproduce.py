"""Signed-rank calibration under a prespecified symmetric innovation law."""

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
from scipy.integrate import quad
from scipy.special import betainc, ndtr, ndtri
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
os.environ["NUMBA_DISABLE_JIT"] = "1"
from fleetcal.online import DualBudgetMonitor
from fleetcal.signed_ranks import SymmetricRankCalibration

E182 = HERE.parent / "E182-ar-phase"
E184 = HERE.parent / "E184-sum-ranks"
PRIOR = {
    E184 / "reproduce.py": "2fe81f74303b429a3390307cd8ea551da5fb1669f56b253d494f458f0a3215e3",
    E184 / "results/summary.json": "952c6017d2002c53eb8cd8ff03e535ea97aa7229ff8affc02721c19f387097eb",
    E182 / "reproduce.py": "8d70f1b9f03609bc9ac66efe49401f2140145d0b56ae2b15b47b05f115cf8e5b",
    E182 / "results/summary.json": "1fbab297b52f4888cc8d7bed05ecd53205e00e1156a38a167b77f8d4640f9217",
}
SEEDS = (182014, 182114, 184014, 184114, 187014, 187114)
H, K, T = 720, 100, 24
STARTS = (0, 1, 361)
NAMES = tuple(f"a{i + 1}" for i in range(K))
WINDOWS = (6,)
BINS = 122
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
    c = SymmetricRankCalibration(NAMES, reference, bins=BINS, basis="independent_symmetric_ranks")
    check(c.periods == m and c.blocks == d and c.bins == BINS, "symmetric dimensions")
    scores, tails, slopes, prices = exact_grid(d)
    table = np.repeat(scores, 2 * (m + 1) // BINS)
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
    absolute = np.abs(reference)
    for start, paths in data.items():
        plan = DualBudgetMonitor(NAMES, T)
        emitted = 0
        for t, path in enumerate(paths):
            actual = cal.p_values(path)
            ranks = np.where(
                path > 0,
                1 + (absolute >= path).sum(axis=0),
                2 * (len(reference) + 1) - (absolute > np.abs(path)).sum(axis=0),
            )
            direct = table[ranks - 1].sum(axis=0)
            for a, item in enumerate(plan.close(t + 1, actual)):
                offset = highest - int(direct[a])
                check(actual[NAMES[a]] == tails[offset], "rank sum")
                limit = slopes[t * K + a] * (emitted + 1)
                accept = offset < len(prices) and prices[offset] <= limit
                check(item.alert == accept, "direct decision")
                emitted += int(item.alert)
        counts[str(start)] = emitted
    return counts


def mirror(reference):
    return np.concatenate([reference, -reference, np.zeros_like(reference[:1])], axis=0)


@lru_cache(maxsize=256)
def rank_probability(m, r, mu):
    n = m + 1
    if r == n:
        return ndtr(mu), 0.0
    if r > n:
        p, err = rank_probability(m, 2 * n - r, -mu)
        return 1 - p, err
    check(1 <= r <= m, "rank probability")

    def on_test(z):
        return math.exp(-((z - mu) ** 2) / 2) / math.sqrt(2 * math.pi) * betainc(m - r + 1, r, 1 - 2 * ndtr(-z))

    def on_bank(x):
        return beta.pdf(x, r, n - r) * ndtr(mu + ndtri(x / 2))

    q1 = quad(on_test, 0.0, 20.0, epsabs=1e-12, epsrel=1e-12, limit=250)[0]
    q2 = quad(on_bank, 0.0, 1.0, epsabs=1e-12, epsrel=1e-12, limit=250)[0]
    check(abs(q1 - q2) < 1e-9, ("integrals", m, r, mu, q1, q2))
    return q1, abs(q2 - q1)


def matching(base, window):
    d = 360 // window
    scores, tails, slopes, prices = exact_grid(d)
    pos = int(np.searchsorted(prices, slopes[0], side="right")) - 1
    out = {"first_probability": float(tails[pos]), "exact": str(tails[pos]), "minimum_sum": int(scores.max() * d - pos)}
    for m in (60, 121):
        table = np.repeat(scores, 2 * (m + 1) // BINS)
        boundaries = np.flatnonzero(np.diff(table)) + 1
        check(all(np.diff(boundaries) > 0), "integer masses")
        distinct = sorted({float(x) for s in STARTS for x in base.shifts(window, s)})
        phase = {}
        errors = []
        for mu in distinct:
            integrals = [rank_probability(m, int(r), mu) for r in boundaries]
            errors.extend(x[1] for x in integrals)
            phase[mu] = base.from_cumulative(table, np.array([x[0] for x in integrals]))
        power = {}
        for start in STARTS:
            p = np.stack([phase[float(x)] for x in base.shifts(window, start)])
            power[str(start)] = float(base.convolve(p)[pos])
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


def smoke(e182, base):
    rng = np.random.default_rng(187013)
    noise = rng.standard_normal((H, K))
    cases = {s: base.blocks(noise, s, validate=True) for s in STARTS}
    e182.check_count()
    for window in WINDOWS:
        d = 360 // window
        for m in (60, 121):
            reference = rng.standard_normal((m, d, K))
            cal, table, tails, slopes, prices = grid_and_check(reference)
            validate({s: [cases[s][window]] for s in STARTS}, reference, cal, table, tails, slopes, prices)
            base.conditional(mirror(reference), table, window, prices)
            ties = rng.integers(-2, 3, (m, d, K)).astype(float)
            cal, table, tails, slopes, prices = grid_and_check(ties)
            paths = [np.full((d, K), v) for v in [-3.0, -1.0, 0.0, 1.0, 3.0]]
            validate({0: paths}, ties, cal, table, tails, slopes, prices)
    print("E187 smoke OK", flush=True)


def compute(e182, base):
    older = json.loads((E184 / "results/summary.json").read_text(encoding="utf-8"))
    seen = {(x["seed"], x["m"], x["start"]): x for x in older["series"] if x["method"] == "sum6"}
    matches = {str(w): matching(base, w) for w in WINDOWS}
    series = []
    hashes = {}
    for seed in SEEDS:
        banks, paths = base.history(seed)
        hashes[str(seed)] = hashlib.sha256(banks[6].tobytes()).hexdigest()
        if seed in SEEDS[:4]:
            check(hashes[str(seed)] == older["bank_hashes"][str(seed)]["6"], "E184 bank")
        for m in (60, 121):
            ref = banks[6][:m]
            for method in ("signed6", "sum6"):
                signed = method == "signed6"
                setup = grid_and_check if signed else base.grid_and_check
                verify = validate if signed else base.validate
                cal, table, tails, slopes, prices = setup(ref)
                direct = verify(paths[6], ref, cal, table, tails, slopes, prices)
                cdfs = base.conditional(mirror(ref) if signed else ref, table, 6, prices)
                for start in STARTS:
                    result = e182.evaluate(cdfs[0], cdfs[start], slopes, prices, start)
                    record = dict(
                        seed=seed, m=m, method=method, start=start, verified_alerts=direct[str(start)], **result
                    )
                    if seed in SEEDS[:4] and not signed:
                        check(record == seen[(seed, m, start)], ("E184 replay", seed, m, start))
                    series.append(record)
        print("Bank checked", seed, flush=True)
    conclusions = []
    for window in WINDOWS:
        for start in STARTS[1:]:
            relevant = [r for r in series if r["method"] == f"signed{window}" and r["start"] in (0, start)]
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
        "shifts": {str(w): {str(t): base.shifts(w, t).tolist() for t in STARTS} for w in WINDOWS},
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
    methods = {"signed6": "Зеркальные ранги", "sum6": "Обычные ранги"}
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
                ax.scatter(x[:4], [i + delta] * 4, color=color, marker="o", s=27, label=f"{m}, E184" if not i else None)
                ax.scatter(
                    x[4:], [i + delta] * 2, color=color, marker="x", s=38, label=f"{m}, новые" if not i else None
                )
        ax.set_xlim(0.70, 1.0)
        ax.set_yticks(range(2), list(methods.values()))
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
    base = SimpleNamespace(**runpy.run_path(str(E184 / "reproduce.py")))
    smoke(e182, base)
    if args.smoke:
        return
    summary = compute(e182, base)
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
    print("E187 0 discrepancies", summary["conclusions"])


if __name__ == "__main__":
    main()
