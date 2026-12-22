"""E180: audit exact phase ranks with a fixed bank and a finite online plan."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import platform
import sys
import tomllib
from fractions import Fraction
from pathlib import Path

import matplotlib
import numba as nb
import numpy as np
import scipy
from matplotlib.figure import Figure
from scipy.integrate import quad
from scipy.special import ndtr, ndtri
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.detectors import WINMEAN, DetectorSpec, path_max
from fleetcal.online import DualBudgetMonitor
from fleetcal.phases import PhaseCalibration

D, R, B, K, T, M, N = 10, 5, 72, 100, 24, 60, 40000
NAMES = tuple(f"a{i + 1}" for i in range(K))
SEEDS = (180014, 180114)
FLAG = 1.645
SHIFT = 0.7
COST = math.log(2 * 8 * (T + 1 + 10) / 0.05)
BERN = math.log(4 * 8 * (T + 1 + 10) / 0.05)


def check(condition, msg):
    if not condition:
        raise AssertionError(msg)


def bank_input(data, flags):
    return np.where(data >= FLAG, data, None) if flags else data


def prepare(reference, flags):
    return PhaseCalibration(NAMES, bank_input(reference, flags), required=R, basis="independent_ranks")


def grid(c):
    # A proposal on the exact fraction must survive the public API's
    # upward rounding of p and downward rounding of the test level.
    plan = DualBudgetMonitor(NAMES, T)
    slopes = np.array([plan._slope(i) for i in range(1, T * K + 1)], dtype=np.int64)
    prices = []
    for rank in range(1, c.periods + 2):
        p = c.tail_at_rank(rank)
        up = float(p)
        if up < p:
            up = math.nextafter(up, 1.0)
        price = math.ceil(Fraction(up) * plan._units)
        if price > plan._cap:
            break
        prices.append(price)
    check(len(prices) == 4 and min(slopes) > 0, "grid")
    return slopes, np.array(prices, dtype=np.int64)


def success(probs):
    # Shape (phase, ...) in and (...) out. Count successes via the
    # Poisson-binomial recursion, avoiding subtraction of nearly equal CDFs.
    law = np.zeros((D + 1, *probs.shape[1:]))
    law[0] = 1.0
    for i, p in enumerate(probs):
        law[1 : i + 2] = law[1 : i + 2] * (1 - p) + law[: i + 1] * p
        law[0] *= 1 - p
    return law[R:].sum(axis=0).clip(0, 1)


def cdf_table(reference, flags, count):
    # For rank <= k the required threshold on the original standardized
    # block mean is the kth largest reference score, clipped at the native
    # flag threshold when using flags. Exact ties have zero normal mass.
    cutoff = np.sort(reference, axis=0)[::-1][:count].transpose(1, 2, 0)
    if flags:
        cutoff = np.maximum(cutoff, FLAG)
    null = success(ndtr(-cutoff))
    mean = np.zeros_like(cutoff)
    mean[5:, :10, :] = SHIFT * math.sqrt(B)
    changed = success(ndtr(mean - cutoff))
    for arr in (null, changed):
        check(np.all(np.diff(arr, axis=1) >= -1e-14), "nonmonotone")
    return np.maximum.accumulate(null, axis=1), np.maximum.accumulate(changed, axis=1)


def bounds(null, slopes, prices, mixed):
    # Charge each atom at the first rejection count that can afford it.
    healthy = np.ones((T, K), dtype=bool)
    if mixed:
        healthy[6:, :10] = False
    charge = np.zeros(T * K)
    atoms = np.diff(null, axis=1, prepend=0).clip(0)
    for k, cost in enumerate(prices):
        j = (cost + slopes - 1) // slopes
        charge += np.where(j <= np.arange(1, T * K + 1), np.tile(atoms[:, k], T) / j, 0.0)
    return (healthy * null[:, -1]).sum(axis=1), float(charge[healthy.ravel()].sum())


@nb.njit
def simulate(u, slopes, prices, null, changed, mixed):
    # Exact inverse transform for the finite set of ranks the plan can
    # possibly reject. Unreachable p-values need no further simulation.
    out = np.zeros((len(u), T + 12))
    for h in range(len(u)):
        issued = false = 0
        peak = 0.0
        for i in range(K * T):
            period = i // K
            a = i % K
            affected = mixed and period >= 6 and a < 10
            limit = slopes[i] * (issued + 1)
            k = len(prices) - 1
            while k >= 0 and prices[k] > limit:
                k -= 1
            if k < 0:
                continue
            prob = changed[a, k] if affected else null[a, k]
            if u[h, i] >= prob:
                continue
            issued += 1
            if affected:
                if period == 6:
                    out[h, T + a] = 1.0
                out[h, T + 10] += 1.0
            else:
                false += 1
                out[h, period] += 1.0
            peak = max(peak, false / issued)
        out[h, T + 11] = peak
    return out


def deterministic_paths(rng, flags, shift, slopes, prices, bank, c):
    # Cross-check 2400 real controller calls per path against the grid.
    plan = DualBudgetMonitor(NAMES, T)
    threshold = np.sort(bank, axis=0)[::-1][: len(prices)]
    issued = 0
    for t in range(T):
        x = rng.standard_normal((K, D, B))
        if t >= 6:
            x[:10, 5:] += shift
        z = x.mean(axis=-1).T * math.sqrt(B)
        for j in (0, 10, 99):
            raw = path_max(x[j], [DetectorSpec(WINMEAN, B)]) * math.sqrt(B)
            check(np.allclose(raw.ravel(), z[:, j], rtol=0, atol=2e-13), "WINMEAN")
        p = c.p_values(bank_input(z, flags))
        decisions = plan.close(t + 1, p)
        passed = z > threshold
        if flags:
            passed &= z >= FLAG
        eligible = passed.sum(axis=1) >= R
        for a, row in enumerate(decisions):
            pos = t * K + a
            k = int(np.searchsorted(prices, slopes[pos] * (1 + issued), side="right"))
            accept = bool(k and eligible[k - 1, a])
            check(accept == row.alert, ("decision", pos, k, p[NAMES[a]]))
            issued += int(accept)
    return issued


def check_kernel(c, slopes, prices, null, changed, mixed):
    # Force both rejections and abstentions. Compare every aggregate to
    # the standard controller, including misleadingly late false alarms.
    u = np.full((1, T * K), 0.99)
    u[0, ::73] = 0.0
    u[0, 2::117] = 1e-6
    actual = simulate(u, slopes, prices, null, changed, mixed)[0]
    expected = np.zeros_like(actual)
    plan = DualBudgetMonitor(NAMES, T)
    false = 0
    for t in range(T):
        test = {}
        for a, name in enumerate(NAMES):
            arr = changed if mixed and t >= 6 and a < 10 else null
            k = int(np.searchsorted(arr[a], u[0, t * K + a], side="right"))
            test[name] = c.tail_at_rank(k + 1) if k < len(prices) else Fraction(1)
        for a, d in enumerate(plan.close(t + 1, test)):
            if not d.alert:
                continue
            if mixed and t >= 6 and a < 10:
                if t == 6:
                    expected[T + a] = 1.0
                expected[T + 10] += 1.0
            else:
                expected[t] += 1
                false += 1
            expected[-1] = max(expected[-1], false / d.cumulative_alerts)
    check(np.array_equal(actual, expected), "kernel vs reference")


def smoke():
    rng = np.random.default_rng(180013)
    bank = rng.normal(size=(M, D, K))
    c = prepare(bank, False)
    slopes, prices = grid(c)
    check(sum(prices <= slopes[0]) == 2, "first grid")
    for mode in ("empirical", "exchangeable_phases"):
        safe = PhaseCalibration(NAMES, bank, required=R, basis=mode)
        check(safe.tail_at_rank(1) == Fraction(2, 61), "robust")
    for flags, shift in ((False, 0.0), (False, SHIFT), (True, SHIFT)):
        calibration = prepare(bank, flags)
        issued = deterministic_paths(rng, flags, shift, slopes, prices, bank, calibration)
        check(shift == 0.0 or issued > 0, "inactive")
        table = cdf_table(bank, flags, len(prices))
        check_kernel(calibration, slopes, prices, *table, shift > 0)
        stats = simulate(rng.random((3, T * K)), slopes, prices, *table, True)
        check(stats.shape == (3, T + 12), "shape")
    # Arbitrary agreement of ranks is allowed only on the conservative branch.
    check(np.allclose(success(np.full(D, 0.2)), binom.sf(4, 10, 0.2), atol=1e-14), "binomial")
    check(success(np.zeros(D)) == 0.0 and success(np.ones(D)) == 1.0, "endpoints")


def matched():
    first = DualBudgetMonitor(NAMES, T).close(1, dict.fromkeys(NAMES, 1.0))[0].level
    # The upper tails have the same continuous-null mass at the first
    # online position for m=60 and m=121. This is not a fixed-bank claim.
    output = {}
    for m in (60, 121):
        k = max(j for j in range(1, m + 2) if binom.sf(R - 1, D, j / (m + 1)) <= first)
        check(Fraction(k, m + 1) == Fraction(2, 61), "unequal size")
        result = {"cut_rank": k, "level": first, "probabilities": {}}
        for drift in (0.0, 0.25, 0.5, 0.7):
            shift = drift * math.sqrt(B)

            def through_test(z, mean=shift, size=m, r=k):
                return math.exp(-((z - mean) ** 2) / 2) / math.sqrt(2 * math.pi) * binom.cdf(r - 1, size, ndtr(-z))

            def through_bank(x, mean=shift, size=m, r=k):
                return beta.pdf(x, r, size + 1 - r) * ndtr(mean + ndtri(x))

            q = quad(through_test, -14, 20, epsabs=2e-12, epsrel=2e-12)[0]
            other = quad(through_bank, 0.0, 1.0, epsabs=2e-12, epsrel=2e-12, limit=250)[0]
            check(abs(q - other) < 1e-9, ("power integral", m, drift, q, other))
            result["probabilities"][str(drift)] = float(success(np.array([k / (m + 1)] * 5 + [q] * 5)))
        output[str(m)] = result
    short = output["60"]["probabilities"]
    long = output["121"]["probabilities"]
    check(abs(short["0.0"] - long["0.0"]) < 1e-12, "equal unconditional level")
    output["passed"] = short["0.7"] >= 0.8 and short["0.7"] - long["0.7"] >= -0.05
    return output


def measure(reference, flags, mixed, seed, rng):
    c = prepare(reference, flags)
    slopes, prices = grid(c)
    null, changed = cdf_table(reference, flags, len(prices))
    vmax, sup = bounds(null, slopes, prices, mixed)
    a = np.vstack(
        [simulate(rng.random((min(512, N - i), K * T)), slopes, prices, null, changed, mixed) for i in range(0, N, 512)]
    )
    v = a[:, :T]
    means = v.mean(axis=0)
    width = np.sqrt(2 * v.var(axis=0, ddof=1) * BERN / N) + (7 * K * BERN) / (3 * (N - 1))
    v_upper = vmax + 1.0e-8
    peak = a[:, T + 11].mean()
    half = math.sqrt(COST / (2 * N))
    first = a[:, T : T + 10].mean(axis=0)
    lower = (first - half).clip(0, 1)
    upper = (first + half).clip(0, 1)
    # Within each series all inference on the generated histories is conditional
    # on the independently sampled bank. No pooling of the two series.
    record = {
        "seed": seed,
        "scope": "flags" if flags else "all",
        "mixed": mixed,
        "EV_ceiling": v_upper.tolist(),
        "sup_ceiling": sup + 1.0e-8,
        "observed_EV": means.tolist(),
        "EV_lower": (means - width).clip(0, K).tolist(),
        "EV_upper": (means + width).clip(0, K).tolist(),
        "observed_sup": float(peak),
        "sup_interval": [max(0.0, float(peak - half)), min(1.0, float(peak + half))],
        "risk_pass": bool(v_upper.max() <= 0.05 and sup + 1.0e-8 <= 0.05),
        "simulation_consistent": bool(np.all(means - width <= v_upper) and peak - half <= sup + 1.0e-8),
    }
    if mixed:
        record.update(
            first_by_address=first.tolist(),
            first_lower=lower.tolist(),
            first_upper=upper.tolist(),
            first_average=float(first.mean()),
            recall=float(a[:, T + 10].mean() / 180),
            power_pass=bool(min(lower) >= 0.80 and lower.mean() >= 0.80),
        )
    return record


def evaluate():
    rows = []
    for seed in SEEDS:
        streams = np.random.SeedSequence(seed).spawn(5)
        reference = np.random.default_rng(streams[0]).normal(size=(M, D, K))
        for flags in (False, True):
            for mixed in (False, True):
                rows.append(
                    measure(reference, flags, mixed, seed, np.random.default_rng(streams[1 + 2 * flags + mixed]))
                )
    power = matched()
    c = prepare(reference, False)
    levels = [float(c.tail_at_rank(k)) for k in range(1, 6)]
    first = power["60"]["level"]
    clone = sum(c.tail_at_rank(k) <= first for k in range(1, M + 2)) / (M + 1)
    check(clone == 2 / 61 and clone > first and 1 / 61 > 0.0005 and 2 / 61 > 0.0005, "negative control")
    passed = {
        scope: all(
            r["risk_pass"] and r.get("power_pass", True) and r["simulation_consistent"]
            for r in rows
            if r["scope"] == scope
        )
        for scope in ("all", "flags")
    }
    return {
        "runs": rows,
        "matched": power,
        "levels": levels,
        "clone_type_I": clone,
        "N": N,
        "passed": passed,
        "primary_pass": passed["all"] and power["passed"],
        "discrepancies": 0,
    }


def plot(summary):
    fig = Figure(figsize=(11, 4.1), layout="constrained")
    risk, comp = fig.subplots(1, 2)
    labels = []
    for i, r in enumerate(summary["runs"]):
        labels.append(
            f"{'Флаги' if r['scope'] == 'flags' else 'Баллы'} · {r['seed']} · {'смесь' if r['mixed'] else 'нуль'}"
        )
        risk.scatter(
            100 * max(r["EV_ceiling"]), i - 0.11, color="#07725c", s=27, label="100 × E[V]" if i == 0 else None
        )
        risk.scatter(
            100 * r["sup_ceiling"],
            i + 0.11,
            color="#304f97",
            marker="s",
            s=22,
            label="100 × SupFDR" if i == 0 else None,
        )
    risk.axvline(5, ls="--", color="#ae442a")
    risk.set_yticks(range(8), labels, fontsize=8)
    risk.set(xlim=(0, 5.6), ylim=(-0.6, 8.9), title="Верхние границы по заданному закону")
    risk.legend(fontsize=8, frameon=False, ncols=2, loc="upper left")
    for pos, m, color in ((-0.18, "60", "#07725c"), (0.18, "121", "#304f97")):
        x = np.arange(3) + pos
        y = [100 * summary["matched"][m]["probabilities"][s] for s in ("0.25", "0.5", "0.7")]
        bars = comp.bar(x, y, 0.34, color=color, label=f"m = {m}")
        comp.bar_label(bars, fmt="%.2f", fontsize=8)
    comp.set_xticks(range(3), ["+0,25", "+0,50", "+0,70"])
    comp.set(ylim=(0, 120), title="Первая позиция при равном риске", ylabel="Обнаружено к 720 ч, %")
    comp.legend(frameon=False, loc="upper left", fontsize=8, ncols=2)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=140)
    return buf.getvalue()


def encode(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    for opt in ("smoke", "run", "verify"):
        mode.add_argument("--" + opt, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        print("3 scheduled cases matched WINMEAN and DualBudgetMonitor")
        return
    summary = evaluate()
    data = {"results/summary.json": encode(summary), "report/check.png": plot(summary)}
    sources = [
        Path(__file__).resolve(),
        HERE / "README.md",
        *(CODE / "fleetcal" / (module + ".py") for module in ("detectors", "online", "panel", "phases")),
    ]
    manifest = {
        "state": "complete",
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "numba": nb.__version__,
            "matplotlib": matplotlib.__version__,
            "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
        },
        "sources": {
            str(p.relative_to(CODE).as_posix()): sha(
                p.read_bytes().replace(b"\r\n", b"\n").split("\n## Результат".encode())[0].rstrip()
            )
            for p in sources
        },
        "hash_scope": "SHA-256, LF, trailing whitespace removed, README protocol before result section",
        "artifacts": {k: sha(v) for k, v in data.items()},
    }
    data["results/status.json"] = encode(manifest)
    for name, value in data.items():
        path = HERE / name
        if args.run:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(value)
        actual = path.read_bytes()
        if path.suffix == ".json":
            actual = actual.replace(b"\r\n", b"\n")
        check(actual == value, ("artifact", name))
    print("E180 complete", summary["passed"], summary["matched"])


if __name__ == "__main__":
    main()
