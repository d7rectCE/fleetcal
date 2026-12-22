"""Calibrated run scan on two skewed, heteroskedastic short-memory laws."""

import argparse
import hashlib
import json
import math
import platform
import sys
from fractions import Fraction
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from scipy.special import ndtr
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
from fleetcal.detectors import WINMEAN, DetectorSpec, path_max
from fleetcal.online import DualBudgetMonitor
from fleetcal.run_scan import InterleavedRunCalibration, _run

K, M, N, T = 100, 60, 40000, 24
NAMES = tuple(f"a{i + 1}" for i in range(K))
LAWS = ("square", "exponential")
SEEDS = (192014, 192114)
CASES = ((24, 5), (24, 2), (24, 3), (24, 4), (12, 5), (48, 5))
BLOCKS = 360
CHECK = [1, 2, 349, 361, 697]


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


def sha(path):
    raw = path.read_bytes()
    if path.suffix in (".md", ".py", ".json"):
        raw = raw.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        raw = raw.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(raw).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def interval(count):
    tail = 0.05 / (2 * 100)
    return [
        float(beta.ppf(tail, count, N - count + 1)) if count else 0.0,
        float(beta.isf(tail, count + 1, N - count)) if count < N else 1.0,
    ]


def direct_tail(n, length):
    if not length:
        return Fraction(1)
    if length > n:
        return Fraction(0)
    # Independent check: count paths by the length of the trailing success run.
    v = [1] + [0] * (length - 1)
    for _ in range(n):
        v = [M * sum(v), *v[:-1]]
    return min(Fraction(1), 2 * (1 - Fraction(sum(v), (M + 1) ** n)))


def prices():
    cal = InterleavedRunCalibration(["a"], np.zeros((M, BLOCKS, 1)), stride=2)
    ps = [cal.tail_at_length(i) for i in range(BLOCKS // 2 + 1)]
    check(all(p == direct_tail(BLOCKS // 2, i) for i, p in enumerate(ps)), "exact tails")
    plan = DualBudgetMonitor(NAMES, T)
    rows = [r for t in range(1, T + 1) for r in plan.close(t, dict.fromkeys(NAMES, 1))]
    low = min(r.level for r in rows)
    # Compare exact fractions to actual rounded-down binary thresholds.
    need = next(i for i, p in enumerate(ps) if p <= low)
    cap = next(i for i, p in enumerate(ps) if p <= Fraction(plan._cap, plan._units))
    # Bound contributions at position i. Every healthy rejection of value p
    # requires j >= ceil(up(p)*units / slope[i]) total decisions at that time.
    # Among all valid inputs the largest expected charge puts cumulative mass
    # p at each support point p. Tail points needing only j=1 merge into one.
    bound = Fraction(0)
    for i in range(1, T * K + 1):
        slope = plan._slope(i)
        for j in range(cap, need + 1):
            up = float(ps[j])
            if up < ps[j]:
                up = math.nextafter(up, 1.0)
            minimum = math.ceil(Fraction(up) * plan._units / slope)
            if minimum <= i and math.ceil(Fraction(up) * plan._units) <= plan._cap:
                mass = ps[j] if j == need else ps[j] - ps[j + 1]
                bound += mass / minimum
                if j == need:
                    check(minimum == 1, "worst boundary")
    check(K * ps[cap] <= Fraction(1, 20) and bound <= Fraction(1, 20), "analytical limits")
    return ps, {
        "low": low,
        "need": need,
        "cap": cap,
        "EV_bound": float(K * ps[cap]),
        "sup_bound": float(bound),
        "support": [float(p) for p in ps[: need + 2]],
        "duplicate_first": 1 / (M + 1),
        "first_level": rows[0].level,
    }


def generate(u, law, offset=0):
    e = (u**2 - 1 / 3) / math.sqrt(4 / 45) if law == "square" else -np.log(np.maximum(u, np.finfo(float).tiny)) - 1
    z = (e[..., 2:] + 0.6 * e[..., 1:-1] + 0.4 * e[..., :-2]) / math.sqrt(1.52)
    phase = (np.arange(z.shape[-1]) + offset) // 2 % 2
    return z * (0.6 + 0.8 * (u[..., 1:-1] > 0.5)) * (1 + 0.15 * phase)


def blocks(x):
    return (x[..., ::2] + x[..., 1::2]) / 2


def prefix(hits):
    # Interleaved trailing lengths on the last axis.
    v = np.zeros_like(hits, dtype=np.int16)
    v[..., :2] = hits[..., :2]
    for i in range(2, hits.shape[-1]):
        v[..., i] = (v[..., i - 2] + 1) * hits[..., i]
    return np.maximum.accumulate(v, axis=-1)


def smoke():
    for law in LAWS:
        u = np.random.default_rng(192013).random((8, 722))
        x = generate(u, law)
        np.testing.assert_allclose(
            blocks(x).max(axis=-1), path_max(x, [DetectorSpec(WINMEAN, 2)])[:, 0], rtol=0, atol=1e-12
        )
        for start in range(4):
            first = (start + 1) // 2 * 2
            check(
                np.array_equal(generate(u[..., first : first + 50], law, first), x[..., first : first + 48]),
                "alignment",
            )
    for l in range(1, 7):
        good = 0
        for seq in product((False, True), repeat=6):
            if "1" * l in "".join("1" if t else "0" for t in seq):
                good += 2 ** seq.count(False)
        check(_run(6, l, 1, 3) == Fraction(good, 3**6), "enumeration")
    cal = InterleavedRunCalibration(["a"], np.broadcast_to(np.arange(M)[:, None, None], (M, BLOCKS, 1)), stride=2)
    check(cal.evaluate([[M]] * BLOCKS)["a"].longest == 180, "cloned null")
    check(cal.evaluate([[M - 1]] * BLOCKS)["a"].longest == 0, "ties")
    print("E192 smoke OK", flush=True)


def local(law, seed, limits):
    rows = []
    for phase in range(4):
        offset = (phase + 1) // 2 * 2
        rng = np.random.default_rng(np.random.SeedSequence([seed, phase, 0]))
        counts = [0] * len(CASES)
        for _ in range(N // 500):
            x = blocks(generate(rng.random((500, M + 1, 50)), law, offset))
            ref = x[:, :M].max(axis=1)
            for i, (duration, shift) in enumerate(CASES):
                n = duration // 2 - phase % 2
                best = prefix(x[:, M, :n] + shift > ref[:, :n])[:, -1]
                counts[i] += int((best >= limits["need"]).sum())
        for (duration, shift), count in zip(CASES, counts, strict=True):
            rows.append(
                {
                    "first": phase + 1,
                    "duration": duration,
                    "shift": shift,
                    "found": count,
                    "n": N,
                    "rate": count / N,
                    "interval": interval(count),
                }
            )
    return rows


def null_check(seed, idx, cap):
    rng = np.random.default_rng(np.random.SeedSequence([seed, idx, 1]))
    a = rng.integers(M + 1, size=(N, 180), dtype=np.int16) == 0
    run = np.zeros(N, int)
    reached = np.zeros(N, bool)
    for x in a.T:
        run = (run + 1) * x
        reached |= run >= cap
    n = int(reached.sum())
    ci = interval(n)
    p = float(_run(180, cap, 1, M + 1))
    return {"found": n, "n": N, "interval": ci, "exact": p, "inside": ci[0] <= p <= ci[1]}


def panel(rng, law):
    common = rng.standard_normal(722)
    u = ndtr(math.sqrt(0.3) * common + math.sqrt(0.7) * rng.standard_normal((K, 722)))
    return generate(u, law)


def full(law, seed, ps, limits):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 3]))
    ref = np.stack([blocks(panel(rng, law)).T for _ in range(M)])
    cal = InterleavedRunCalibration(NAMES, ref, stride=2, basis="independent_within_stride")
    maxima = ref.max(axis=0).T
    plans = {k: DualBudgetMonitor(NAMES, T) for k in ("null", "mixed", "last")}
    stats = {k: {"false": [], "hit": 0, "total": 0, "before_end": 0, "delay": [], "delays_close": []} for k in plans}
    for t in range(1, T + 1):
        clean = panel(rng, law)
        starts = np.array([CHECK[(t + j) % len(CHECK)] for j in range(10)]) - 1
        for name, plan in plans.items():
            current = clean.copy()
            changed = name != "null" and t >= 7
            if changed:
                for j, a in enumerate(starts):
                    current[j, a : a + 24] += 5
            values = blocks(current)
            hits = values > maxima
            if name == "last":
                hits[:, :180] = False
                values = values.astype(object)
                values[:, :180] = None
            running = prefix(hits)
            best = running[:, -1]
            p = cal.p_values(values.T)
            before = plan.cumulative_alerts
            decisions = plan.close(t, p)
            s = stats[name]
            false = 0
            for j, row in enumerate(decisions):
                val = ps[int(best[j])]
                level = Fraction(min(plan._cap, plan._slope((t - 1) * K + j + 1) * (before + 1)), plan._units)
                low = float(level)
                if low > level:
                    low = math.nextafter(low, 0.0)
                check(p[NAMES[j]] == val and row.level == low and row.alert == (val <= low), "prefix or decision")
                before += int(row.alert)
                if changed and j < 10:
                    s["total"] += 1
                    s["hit"] += int(row.alert)
                    if row.alert:
                        s["delays_close"].append(int(720 - starts[j]))
                    eligible = running[j] >= limits["need"]
                    if eligible.any():
                        end = int(2 * (np.flatnonzero(eligible)[0] + 1))
                        if end <= starts[j]:
                            s["before_end"] += 1
                        else:
                            s["delay"].append(int(end - starts[j]))
                elif row.alert:
                    false += 1
            s["false"].append(false)
    return stats


def compute():
    ps, limits = prices()
    data = {"limits": limits, "series": []}
    for idx, law in enumerate(LAWS):
        for seed in SEEDS:
            series = {
                "law": law,
                "seed": seed,
                "local": local(law, seed, limits),
                "null": null_check(seed, idx, limits["cap"]),
                "panel": full(law, seed, ps, limits),
            }
            data["series"].append(series)
            print(law, seed, series["panel"]["mixed"]["hit"], flush=True)
    data["passed"] = all(
        x["interval"][0] >= 0.8 for s in data["series"] for x in s["local"] if x["duration"] == 24 and x["shift"] == 5
    )
    return data


def figure(data):
    fig = Figure(figsize=(10.5, 4.7), layout="constrained")
    ax = fig.subplots()
    for law, color, label in zip(
        LAWS, ("#087662", "#bb4e24"), ("Ограниченный шум", "Экспоненциальный шум"), strict=True
    ):
        sets = [
            [
                x
                for s in data["series"]
                if s["law"] == law
                for x in s["local"]
                if x["duration"] == 24 and x["shift"] == a
            ]
            for a in range(2, 6)
        ]
        ax.plot(range(2, 6), [100 * min(x["rate"] for x in g) for g in sets], "o-", color=color, label=label, lw=2.3)
        ax.fill_between(
            range(2, 6),
            [100 * min(x["interval"][0] for x in g) for g in sets],
            [100 * max(x["interval"][1] for x in g) for g in sets],
            alpha=0.14,
            color=color,
        )
    ax.axhline(80, ls=":", color="#605a77", label="Критерий 80%")
    ax.set(
        xlabel="Добавка к уровню на 24 часа",
        ylabel="Достаточная серия к концу сдвига, %",
        ylim=(-2, 102),
        xticks=range(2, 6),
    )
    ax.set_title("Поиск по всему периоду  ·  минимум по положениям и двум сериям")
    ax.legend(loc="upper left", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "report/scan.png", dpi=140)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for opt in ("smoke", "run", "verify"):
        group.add_argument("--" + opt, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    data = compute()
    res = HERE / "results"
    summary = res / "summary.json"
    if args.run:
        res.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        summary.write_bytes(encode(data))
        figure(data)
    check(summary.read_bytes().replace(b"\r\n", b"\n") == encode(data), "summary")
    files = [
        HERE / "README.md",
        Path(__file__),
        *[CODE / "fleetcal" / (n + ".py") for n in ("panel", "phases", "online", "run_scan", "detectors")],
    ]
    manifest = {
        "state": "complete",
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "scipy", "matplotlib", "fleetcal")},
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in files},
        "artifacts": {p.relative_to(HERE).as_posix(): sha(p) for p in (summary, HERE / "report/scan.png")},
    }
    status = res / "status.json"
    if args.run:
        status.write_bytes(encode(manifest))
    check(json.loads(status.read_bytes()) == manifest, "hash")
    print("E192", "verified" if args.verify else "complete", data["passed"], data["limits"])


if __name__ == "__main__":
    main()
