"""E229C. Evidence on all native flags via complete count and partial timing information."""

import argparse
import hashlib
import json
from fractions import Fraction
from itertools import product
from math import comb, isclose, prod
from pathlib import Path

import numpy as np
from flags import at_flag
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E212-native-rate" / "results"
PLAN = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
Q = Fraction(1, 2000)
H = 720
B = 60
ALTS = ("step25", "step45", "ramp45")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, allow_nan=False, indent=2) + "\n").encode()


def first(counts, method):
    for r in range(1, H + 1):
        if at_flag(counts, r, policy=method) <= Q:
            return r
        if method == "rank" or (method == "empty" and any(counts)):
            require(Q < Fraction(1, len(counts) + 1), "rank grid")
            break
    return H + 1


def brackets(counts, ticks, ids):
    lengths = np.bincount(ids, minlength=len(counts))
    hidden = counts - lengths
    require((hidden >= 0).all() and np.array_equal(lengths > 0, counts > 0), "flag counts")

    def by(t):
        observed = np.bincount(ids[ticks <= t], minlength=len(counts))
        return observed, np.where(observed > 0, observed + hidden, 0)

    return *by(240), *by(432)


def metrics(data, r):
    n, (lo_pre, hi_pre, lo_end, hi_end) = data
    possible = (lo_pre < r) & (hi_end >= r)
    certain = (hi_pre < r) & (lo_end >= r)
    require(np.all(~certain | possible) and np.all(~possible | (n >= r)), "partial identification")
    return [int(certain.sum()), int(possible.sum()), int((n >= r).sum())]


def read(seed, key, detector, sources, manifest, pilot):
    path = SOURCE / f"{seed}-{key}-{detector}.npz"
    digest = sha(path)
    sources[path.name] = digest
    require(digest == manifest["cells"][path.name]["sha256"], "E212 input hash")
    n = {"bank": 20000, "null": 40000}.get(key, 4000)
    with np.load(path, allow_pickle=False) as data:
        require(len(data["counts"]) == n, "E212 size")
        if pilot:
            n = 240
        counts = data["counts"][:n].astype(int)
        offsets = data["offsets"][: n + 1]
        ticks = data["ticks"][: offsets[-1]]
        ids = np.repeat(np.arange(n), np.diff(offsets))
    require((counts <= H).all() and len(ticks) == len(ids) and (np.diff(ticks)[np.diff(ids) == 0] > 0).all(), "records")
    return counts, brackets(counts, ticks, ids)


def bounds(lower, upper, n):
    return [
        float(beta.ppf(0.05, lower, n - lower + 1)) if lower else 0.0,
        float(beta.isf(0.05, upper + 1, n - upper)) if upper < n else 1.0,
    ]


def cell(seed, detector, sources, manifest, pilot):
    data = {name: read(seed, name, detector, sources, manifest, pilot) for name in ("bank", "null", *ALTS)}
    old = data["bank"][0]
    null = data["null"][0]
    rows = {}
    summary = {}
    for method in PLAN["methods"]:
        matrix = []
        for i in range(3 if pilot else 100):
            counts = old[B * i : B * (i + 1)].tolist()
            r = first(counts, method)
            row = [sum(c > 0 for c in counts), sum(counts), r, int((null >= r).sum())]
            for alt in ALTS:
                row.extend(metrics(data[alt], r))
            matrix.append(row)
        rows[method] = matrix
        k, total, r, errors = matrix[0][:4]
        ev = [100 * x for x in bounds(errors, errors, len(null))]
        alts = {}
        for i, alt in enumerate(ALTS):
            sufficient, necessary, anytime = matrix[0][4 + 3 * i : 7 + 3 * i]
            limits = bounds(sufficient, necessary, len(data[alt][0]))
            verdict = "unresolved"
            if ev[1] <= 0.05 and limits[0] >= 0.8:
                verdict = "pass"
            elif ev[0] > 0.05 or limits[1] < 0.8:
                verdict = "refuted"
            alts[alt] = {
                "certain": sufficient,
                "possible": necessary,
                "any_crossing": anytime,
                "timely_cp_bounds": limits,
                "status": "pilot" if pilot else verdict,
            }
        summary[method] = {
            "nonempty": k,
            "bank_flags": total,
            "first_passing_ordinal": r if r <= H else None,
            "false": errors,
            "ev_bounds": ev,
            "alternatives": alts,
        }
    return summary, rows


def verify_small():
    for k in (0, 1, 7, 30, 60):
        counts = [1] * k + [0] * (B - k)
        for r in range(1, 13):
            raw = at_flag(counts, r, policy="restart")
            require(raw == prod(Fraction(k + j, B + j) for j in range(1, r + 1)), "restart oracle")
            p = at_flag(counts, r, policy="poisson")
            require(isclose(float(p), binom.sf(r - 1, k + r, 1 / (B + 1)), rel_tol=1e-10), "allocation oracle")
    require(first([0] * B, "empty") == 2 and first([0] * B, "restart") == 3, "sparse policy")
    times = np.array([100, 240, 241, 300, 432, 433, 700])
    for mask in product((False, True), repeat=len(times) - 1):
        records = times[np.array((True, *mask))]
        data = (np.array([len(times)]), brackets(np.array([len(times)]), records, np.zeros(len(records), dtype=int)))
        for r, t in enumerate(times, 1):
            low, high, _ = metrics(data, r)
            require(low <= int(241 <= t <= 432) <= high, "timing brackets")


def bursts():
    ans = []
    for r, method in ((2, "empty"), (3, "restart")):
        pi = Fraction(r, B + r)
        passing = [k for k in range(B + 1) if at_flag([r] * k + [0] * (B - k), r, policy=method) <= Q]
        require(passing == ([0] if method == "empty" else [0, 1, 2]), "unexpected burst event")
        risk = pi * sum(comb(B, k) * pi**k * (1 - pi) ** (B - k) for k in passing)
        require(isclose(float(risk), float(pi) * binom.cdf(max(passing), B, float(pi))), "burst probability")
        ans.append(
            {
                "policy": method,
                "burst": r,
                "passing_nonempty_counts": passing,
                "pi": float(pi),
                "null_ev": float(100 * risk),
                "p_at_burst_with_empty_bank": float(at_flag([0] * B, r, policy=method)),
            }
        )
    return ans


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {f: sha(HERE / f) for f in ("flags.py", "run.py", "protocol.json")}
    if not args.pilot:
        prior = json.loads((out / "pilot-status.json").read_text(encoding="utf-8"))
        require(
            prior["source"] == src and all(sha(out / name) == digest for name, digest in prior["outputs"].items()),
            "pilot",
        )
    verify_small()
    inputs = {"E212-status.json": sha(SOURCE / "status.json")}
    manifest = json.loads((SOURCE / "status.json").read_text(encoding="utf-8"))
    require(manifest["state"] == "complete" and not manifest["pilot"], "E212 incomplete")
    cells = {}
    rows = {}
    primary = []
    for seed, detector in product([21201] if args.pilot else [21201, 21202], PLAN["primary"]):
        label = f"{seed}_{detector}"
        cells[label], rows[label] = cell(seed, detector, inputs, manifest, args.pilot)
        chosen = cells[label][PLAN["primary"][detector]]
        stress = chosen["alternatives"]["step45"]
        primary.append(
            {
                "cell": label,
                "policy": PLAN["primary"][detector],
                "r": chosen["first_passing_ordinal"],
                "null": chosen["false"],
                "step45": stress,
            }
        )
    summary = {"primary": primary, "counterexamples": bursts(), "by_policy": cells}
    columns = ["nonempty", "flags", "ordinal_721_means_never", "false"] + [
        f"{key}_{name}" for key in ALTS for name in ("certain", "possible", "any_crossing")
    ]
    prefix = "pilot-" if args.pilot else ""
    files = {
        prefix + "summary.json": encode(summary),
        prefix + "counts.json": encode({"columns": columns, "rows": rows}),
    }
    files[prefix + "status.json"] = encode(
        {
            "state": "complete",
            "pilot": args.pilot,
            "source": src,
            "input": inputs,
            "outputs": {f: hashlib.sha256(body).hexdigest() for f, body in files.items()},
        }
    )
    if args.verify:
        for name, body in files.items():
            require((out / name).read_bytes() == body, f"replay mismatch: {name}")
    else:
        out.mkdir(exist_ok=True)
        require(not any((out / name).exists() for name in files), "outputs exist, use --verify")
        for name, body in files.items():
            with (out / name).open("xb") as file:
                file.write(body)
    print(
        json.dumps(
            {"pilot": args.pilot, "verified": args.verify, "primary": primary, "bursts": summary["counterexamples"]}
        )
    )


if __name__ == "__main__":
    main()
