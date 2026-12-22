"""Conditional risk and exact detection probabilities on the Gaussian AR phase model."""

import argparse
import hashlib
import io
import json
import math
import os
import platform
import sys
import tomllib
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
import scipy
from matplotlib.figure import Figure
from scipy.integrate import quad
from scipy.special import betainc, ndtr, ndtri
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
# Run the detector on short validation paths without writing a JIT cache.
os.environ["NUMBA_DISABLE_JIT"] = "1"
from fleetcal.detectors import WINMEAN, DetectorSpec, path_max
from fleetcal.online import DualBudgetMonitor
from fleetcal.phases import PhaseCalibration

H, B, D, K, T = 720, 72, 10, 100, 24
PHI, DELTA = 0.7, 0.7
SIGMA = math.sqrt(1 - PHI**2)
SEEDS = (182014, 182114)
ADDRESSES = tuple(f"a{i + 1}" for i in range(K))
TOL = 1e-8
STARTS = (0, 1, 361)


def check(test, context):
    if not test:
        raise AssertionError(context)


def tail(r, m, k):
    n = m + 1
    return Fraction(sum(math.comb(D, j) * r**j * (n - r) ** (D - j) for j in range(k, D + 1)), n**D)


def grid(m, k):
    plan = DualBudgetMonitor(ADDRESSES, T)
    slopes = np.array([plan._slope(i) for i in range(1, T * K + 1)], dtype=np.int64)
    prices = []
    for r in range(1, m + 2):
        p = tail(r, m, k)
        up = float(p)
        if up < p:
            up = math.nextafter(up, 1.0)
        cost = math.ceil(Fraction(up) * plan._units)
        if cost > plan._cap:
            break
        prices.append(cost)
    check(prices and min(slopes) > 0, "no numerical levels")
    return slopes, np.array(prices, dtype=np.int64)


def means(start):
    mu = np.zeros(H)
    if start:
        mu[start - 1] = DELTA if start == 1 else DELTA / SIGMA
        mu[start:] = DELTA * (1 - PHI) / SIGMA
    return mu.reshape(D, B).sum(axis=1) / math.sqrt(B)


def scores(noise, start=0, *, validate=False):
    # Hours first. Independent innovations from the start of each new period.
    x = np.empty_like(noise)
    x[0] = noise[0]
    for i in range(1, H):
        x[i] = PHI * x[i - 1] + SIGMA * noise[i]
    if start:
        x[start - 1 :, :10] += DELTA
    z = np.empty_like(noise)
    z[0] = x[0]
    z[1:] = (x[1:] - PHI * x[:-1]) / SIGMA
    actual = z.reshape(D, B, K).sum(axis=1) / math.sqrt(B)
    expected = noise.reshape(D, B, K).sum(axis=1) / math.sqrt(B)
    expected[:, :10] += means(start)[:, None]
    check(np.max(np.abs(actual - expected)) < 1e-11, "AR whitening")
    if validate:
        for j in (0, 9, 10, 99):
            raw = path_max(z[:, j].reshape(D, B), [DetectorSpec(WINMEAN, B)]).ravel() * math.sqrt(B)
            check(np.max(np.abs(raw - actual[:, j])) < 1e-11, "native WINMEAN")
    return actual


def prob(q, k):
    """Poisson-binomial tail for independent phases, avoiding cancellation."""
    a = np.zeros((D + 1, *q.shape[1:]))
    a[0] = 1.0
    for i, x in enumerate(q):
        a[1 : i + 2] = a[: i + 1] * x + a[1 : i + 2] * (1 - x)
        a[0] *= 1 - x
    return a[k:].sum(axis=0).clip(0, 1)


def cdf(cut, k, start):
    p = prob(ndtr(means(start)[:, None, None] - cut), k)
    check(np.all(np.diff(p, axis=1) >= -1e-14), "non-monotone cdf")
    return np.maximum.accumulate(p, axis=1)


def table_bounds(null, slopes, prices, mixed):
    healthy = np.ones((T, K), bool)
    if mixed:
        healthy[6:, :10] = False
    costs = np.zeros(K * T)
    atoms = np.diff(null, axis=1, prepend=0.0)
    for col, price in enumerate(prices):
        stage = (price + slopes - 1) // slopes
        costs += np.where(stage <= np.arange(1, K * T + 1), np.tile(atoms[:, col], T) / stage, 0)
    return (healthy * null[:, -1]).sum(axis=1), float(costs[healthy.ravel()].sum())


def evolve(n, hazards):
    """Integrate over the previous count without discarding unlikely paths."""
    weights = np.zeros(n + 1)
    weights[0] = 1
    levels = np.arange(1, n + 1)
    hit = np.zeros(n)
    cost = np.zeros(n)
    for i in range(n):
        live = weights[: i + 1]
        j = levels[: i + 1]
        moved = live * hazards(i, j)
        hit[i] = moved.sum()
        cost[i] = (moved / j).sum()
        live -= moved
        weights[1 : i + 2] += moved
        check(abs(weights[: i + 2].sum() - 1) < 1e-11 and live.min() >= -1e-15, "bad probability mass")
    check(abs(weights[1:] @ levels - hit.sum()) < 1e-10, "mean count")
    return hit, cost


def check_count():
    # Exhaust all 32 ways to issue or abstain in a five-test toy sequence.
    def hazard(i, j):
        return (i + 2 * j) / (3 * (i + 2))

    hit, cost = evolve(5, hazard)
    a = np.zeros(5)
    b = np.zeros(5)
    for path in product([0, 1], repeat=5):
        j = 1 + np.cumsum(path) - np.array(path)
        q = hazard(np.arange(5), j)
        chance = np.prod(np.where(path, q, 1 - q))
        a += chance * np.array(path)
        b += chance * np.array(path) / j
    np.testing.assert_allclose(a, hit, rtol=0, atol=1e-14)
    np.testing.assert_allclose(b, cost, rtol=0, atol=1e-14)


def evaluate(null, changed, slopes, prices, start):
    healthy = np.ones((T, K), bool)
    if start:
        healthy[6:, :10] = False
    f = np.tile(null, (T, 1))
    if start:
        f[~healthy.ravel()] = np.tile(changed[:10], (T - 6, 1))
    f = np.column_stack([np.zeros(T * K), f])

    def hazard(i, j):
        return f[i, np.searchsorted(prices, slopes[i] * j, side="right")]

    hits, cost = evolve(K * T, hazard)
    ev = (healthy * hits.reshape(T, K)).sum(axis=1)
    charge = cost[healthy.ravel()].sum()
    ceiling, sup = table_bounds(null, slopes, prices, start != 0)
    check(np.all(ev <= ceiling + TOL) and charge <= sup + TOL, "fixed-bank ceilings")
    sup_limit = float(min(charge, sup) + TOL)
    risk_pass = bool(max(ev) + TOL <= 0.05 and sup_limit <= 0.05)
    result = {
        "EV": ev.tolist(),
        "EV_envelope": ceiling.tolist(),
        "EV_upper": float(ev.max() + TOL),
        "sup_envelope": sup,
        "sup_count": float(charge),
        "sup_upper": sup_limit,
        "risk_pass": risk_pass,
    }
    if start:
        pos = np.arange(6 * K, 6 * K + 10)
        before = np.searchsorted(prices, slopes[pos], side="right")
        lower = f[pos, before]
        exact = hits[pos]
        check(np.all(exact + 1e-12 >= lower), "invalid safe power")
        result.update(
            ranks_if_no_alerts=before.tolist(),
            zero_previous_lower=np.maximum(lower - TOL, 0).tolist(),
            first_by_address=exact.tolist(),
            first_min=float(exact.min()),
            power_pass=bool(min(exact) - TOL >= 0.8),
            power_fail=bool(min(exact) + TOL < 0.8),
        )
    return result


def validate(reference, test, k, slopes, prices):
    # One direct history per onset, with full reference and all 2400 tests.
    m = len(reference)
    cal = PhaseCalibration(ADDRESSES, reference, required=k, basis="independent_ranks")
    check(all(cal.tail_at_rank(r) == tail(r, m, k) for r in range(1, m + 2)), "rank formula")
    totals = {}
    for start, paths in test.items():
        plan = DualBudgetMonitor(ADDRESSES, T)
        issued = 0
        for period, z in enumerate(paths):
            ranks = 1 + (reference >= z).sum(axis=0)
            order = np.sort(ranks, axis=0)[k - 1]
            values = cal.p_values(z)
            for a, r in enumerate(order):
                check(values[ADDRESSES[a]] == tail(int(r), m, k), "phase rank")
            for a, item in enumerate(plan.close(period + 1, values)):
                i = period * K + a
                rmax = np.searchsorted(prices, slopes[i] * (issued + 1), side="right")
                check((order[a] <= rmax) == item.alert, ("plan", a, i))
                issued += int(item.alert)
        totals[str(start)] = issued
    return totals


def integrals(m, r, mu):
    def on_test(z):
        return math.exp(-((z - mu) ** 2) / 2) / math.sqrt(2 * math.pi) * betainc(m - r + 1, r, ndtr(z))

    def on_bank(x):
        return beta.pdf(x, r, m + 1 - r) * ndtr(mu + ndtri(x))

    q1 = quad(on_test, -14, 20, epsrel=1e-12, epsabs=1e-12, limit=250)[0]
    q2 = quad(on_bank, 0.0, 1.0, epsrel=1e-12, epsabs=1e-12, limit=250)[0]
    check(abs(q1 - q2) < 1e-9, ("integrals", m, r, mu, q1, q2))
    return q1, abs(q2 - q1)


def match(k):
    first = DualBudgetMonitor(ADDRESSES, T).close(1, dict.fromkeys(ADDRESSES, 1))[0].level
    cap = {m: sum(tail(i, m, k) <= first for i in range(1, m + 2)) for m in (60, 121)}
    base = cap[60]
    check(base >= 1 and cap[121] >= 2 * base, "matching rank")
    ans = {}
    for m in (60, 121):
        rank = base if m == 60 else base * 2
        shifts = sorted({float(x) for start in STARTS for x in means(start)})
        values = {x: integrals(m, rank, x) for x in shifts}
        power = {str(start): float(prob(np.array([values[x][0] for x in means(start)]), k)) for start in STARTS}
        check(abs(power["0"] - float(tail(rank, m, k))) < 1e-12, "equal marginal false rate")
        ans[str(m)] = {
            "unrestricted_rank": cap[m],
            "unrestricted_null": float(tail(cap[m], m, k)),
            "rank": rank,
            "power": power,
            "phase_integrals": [[mu, *values[mu]] for mu in shifts],
        }
    check(tail(base, 60, k) == tail(2 * base, 121, k), "unequal risk")
    for start in STARTS[1:]:
        a = ans["60"]["power"][str(start)]
        loss = ans["121"]["power"][str(start)] - a
        ans[f"onset{start}"] = {
            "loss": loss,
            "pass": a - TOL >= 0.8 and loss + TOL <= 0.05,
            "fail": a + TOL < 0.8 or loss - TOL > 0.05,
        }
    return ans


def smoke():
    check_count()
    rng = np.random.default_rng(182013)
    noise = rng.standard_normal((H, K))
    data = {s: [scores(noise, s, validate=True)] for s in STARTS}
    ref = rng.standard_normal((121, D, K))
    for k in (5, 7):
        for m in (60, 121):
            slopes, prices = grid(m, k)
            validate(ref[:m], data, k, slopes, prices)
            # Directly bracket the largest rank accepted on the very first test.
            first = int(sum(prices <= slopes[0]))
            for r in (first, first + 1):
                plan = DualBudgetMonitor(ADDRESSES, T)
                res = plan.close(1, dict.fromkeys(ADDRESSES, tail(r, m, k)))
                check(res[0].alert == (r == first), "edge")
            replicates = np.full(D, first / (m + 1))
            check(abs(prob(replicates, k) - float(tail(first, m, k))) < 1e-14, "tail recursion")
    print("E182 smoke OK")


def evaluate_all():
    matched = {str(k): match(k) for k in (5, 7)}
    stats = []
    hashes = {}
    for seed in SEEDS:
        rng = np.random.default_rng(np.random.SeedSequence([seed, 0]))
        ref = np.stack([scores(rng.standard_normal((H, K)), validate=i in (0, 59, 120)) for i in range(121)])
        hashes[str(seed)] = hashlib.sha256(ref.tobytes()).hexdigest()
        rng = np.random.default_rng(np.random.SeedSequence([seed, 1]))
        test = {start: [] for start in STARTS}
        for t in range(T):
            z = rng.standard_normal((H, K))
            for start in STARTS:
                test[start].append(scores(z, start if t >= 6 else 0, validate=True))
        for m in (60, 121):
            ref_m = ref[:m]
            ordered = np.sort(ref_m, axis=0)[::-1]
            for k in (5, 7):
                slopes, prices = grid(m, k)
                direct = validate(ref_m, test, k, slopes, prices)
                cut = ordered[: len(prices)].transpose(1, 2, 0)
                cdfs = {s: cdf(cut, k, s) for s in STARTS}
                for start in STARTS:
                    result = evaluate(cdfs[0], cdfs[start], slopes, prices, start)
                    stats.append(
                        dict(seed=seed, m=m, required=k, start=start, verified_alerts=direct[str(start)], **result)
                    )
    conclusions = []
    for k in (5, 7):
        for start in STARTS[1:]:
            relevant = [r for r in stats if r["required"] == k and r["start"] in (0, start)]
            powers = [r for r in relevant if r["start"]]
            power = all(r["power_pass"] for r in powers)
            risk = all(r["risk_pass"] for r in relevant)
            target = matched[str(k)][f"onset{start}"]
            failed = any(r["power_fail"] for r in powers) or target["fail"]
            verdict = "pass" if risk and power and target["pass"] else "fail" if failed else "unresolved"
            conclusions.append(
                {
                    "required": k,
                    "start": start,
                    "power_pass": power,
                    "risk_pass": risk,
                    "matched_pass": target["pass"],
                    "verdict": verdict,
                }
            )
    return {
        "series": stats,
        "matches": matched,
        "conclusions": conclusions,
        "discrepancies": 0,
        "bank_hashes": hashes,
        "block_shifts": {str(t): means(t).tolist() for t in STARTS},
    }


def plot(summary):
    fig = Figure(figsize=(10.5, 5), layout="constrained")
    axes = fig.subplots(1, 2, sharex=True, sharey=True)
    for ax, start in zip(axes, STARTS[1:], strict=True):
        ax.set_title(f"Сдвиг с часа {start}")
        ax.axhline(0.8, color="#222", linestyle="--", linewidth=1)
        for k, m, color in [(5, 60, "#b84627"), (5, 121, "#de9326"), (7, 60, "#126b54"), (7, 121, "#295da5")]:
            x = [
                r["first_by_address"]
                for r in summary["series"]
                if r["required"] == k and r["m"] == m and r["start"] == start
            ]
            for idx, serie in enumerate(x):
                ax.scatter(
                    np.arange(1, 11) + (idx - 0.5) * 0.24,
                    serie,
                    color=color,
                    marker=("o", "x")[idx],
                    s=22,
                    label=f"{k} из 10, m = {m}" if not idx else None,
                )
        ax.set_ylim(-0.03, 1.04)
        ax.grid(axis="y", alpha=0.22)
        ax.set_xticks(np.arange(1, 11))
        ax.set_xlabel("Адрес")
    axes[0].set_ylabel("Вероятность заявки на закрытии периода 7")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=145)
    return output.getvalue()


def digest(path):
    data = path.read_bytes()
    if path.suffix in (".py", ".json", ".md", ".csv"):
        data = data.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        data = data.split("\n## Результат".encode(), 1)[0].rstrip() + b"\n"
    return hashlib.sha256(data).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()


def addresses(summary):
    rows = ["seed,m,required,onset,address,zero_previous_rank,zero_previous_lower,probability"]
    for row in summary["series"]:
        if not row["start"]:
            continue
        prefix = [row[f] for f in ("seed", "m", "required", "start")]
        for i in range(10):
            fields = [row[f][i] for f in ("ranks_if_no_alerts", "zero_previous_lower", "first_by_address")]
            rows.append(",".join(map(str, [*prefix, i + 1, *fields])))
    return ("\n".join(rows) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for arg in ("smoke", "run", "verify"):
        group.add_argument("--" + arg, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    summary = evaluate_all()
    raw = encode(summary)
    stat = HERE / "results/status.json"
    target = HERE / "results/summary.json"
    table = HERE / "report/addresses.csv"
    if args.run:
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(raw)
        (HERE / "report").mkdir(exist_ok=True)
        img = HERE / "report/addresses.png"
        img.write_bytes(plot(summary))
        table.write_bytes(addresses(summary))
        files = [
            Path(__file__).resolve(),
            HERE / "README.md",
            *[
                CODE / "fleetcal" / (name + ".py")
                for name in ("detectors", "online", "phases", "panel", "fleet", "period")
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
            "sources": {p.relative_to(CODE).as_posix(): digest(p) for p in files},
            "artifacts": {p.relative_to(HERE).as_posix(): digest(p) for p in (img, target, table)},
        }
        stat.write_bytes(encode(manifest))
    saved = json.loads(stat.read_text(encoding="utf-8"))
    check(saved["state"] == "complete", "status")
    for group_name, prefix in [("sources", CODE), ("artifacts", HERE)]:
        for name, sha in saved[group_name].items():
            check(digest(prefix / name) == sha, name)
    check(raw == target.read_bytes().replace(b"\r\n", b"\n"), "exact repeat")
    check(addresses(summary) == table.read_bytes().replace(b"\r\n", b"\n"), "table repeat")
    print("E182 0 discrepancies", summary["conclusions"])


if __name__ == "__main__":
    main()
