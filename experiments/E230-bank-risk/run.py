"""E230. One foreground process, immutable pilot, deterministic byte-for-byte replay."""

import argparse
import hashlib
import json
import platform
from collections import Counter
from itertools import product
from time import monotonic

import numpy as np
import scipy
from audit import ORACLE, audit_sample, load_bank
from risk import DELTA, GRID, HERE, PROTOCOL, Q, analytic, draw, evaluate, modes, require
from scipy.stats import beta, binom
from witnesses import certificates, guard_quantile_check, panels

STOP = HERE.parent / "output-loop-20261216" / "STOP"
ROWS = len(GRID["B"]) * len(GRID["pi"]) * sum(len(modes(m)) for m in GRID["models"]) * 2 * len(GRID["seeds"])
TAIL = 0.05 / (ROWS * 2 * 2)
Q0 = float(Q)
QUANTILES = [0.5, 0.9, 0.95, 0.99, 0.999, 1.0]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def interval(count, n):
    lo = float(beta.ppf(TAIL, count, n + 1 - count)) if count else 0
    hi = float(beta.isf(TAIL, count + 1, n - count)) if count < n else 1
    return [lo, hi]


def design(n):
    accept = int(binom.ppf(TAIL, n, Q0)) - 1
    refute = int(binom.isf(TAIL, n, Q0)) + 1
    require(interval(accept, n)[1] <= Q0 < interval(accept + 1, n)[1], "acceptance edge")
    require(interval(refute - 1, n)[0] <= Q0 < interval(refute, n)[0], "refutation edge")
    return {
        "n_per_seed": n,
        "rows": ROWS,
        "tail": TAIL,
        "expected_at_nominal": n * Q0,
        "max_hits_for_pass": accept,
        "min_hits_for_violation": refute,
        "pass_probability_half_q_per_seed": float(binom.cdf(accept, n, Q0 / 2)),
        "violation_probability_double_q_per_seed": float(binom.sf(refute - 1, n, Q0 * 2)),
        "family": "95% simultaneous CP for marginal crossing and P_bank(R>q) in all scenario/seed/rule rows",
    }


def decision(cis, target):
    if all(ci[1] <= target for ci in cis):
        return "pass"
    if all(ci[0] > target for ci in cis):
        return "violation"
    return "unresolved"


def cell(seed, b, j, model, pilot, oracle):
    pi = GRID["pi"][j]
    rng = np.random.default_rng([seed, GRID["models"].index(model), b, j])
    n = GRID["pilot_n" if pilot else "n"]
    records = {(mode, guard): [] for mode in modes(model) for guard in (False, True)}
    counts = Counter()
    empty, flagged = 0, 0
    for start in range(0, n, GRID["chunk"]):
        require(not STOP.exists(), "STOP")
        sample = draw(rng, min(n - start, GRID["chunk"]), b, pi, model)
        empty += int(np.count_nonzero(sample.counts == 0))
        flagged += int(np.isfinite(sample.query).sum())
        for mode in modes(model):
            stats = sample.stats(mode == "bins")
            both = {guard: evaluate(sample, stats, model, pi, mode, guard) for guard in (False, True)}
            require(not (both[True][0] & ~both[False][0]).any(), "guard expanded rejection set")
            require((both[True][1] <= both[False][1]).all(), "guard increased risk")
            for guard, (hit, risk, _) in both.items():
                require(((risk >= 0) & (risk <= pi)).all(), "conditional probability")
                records[mode, guard].append((int(hit.sum()), risk))
            if pilot:
                counts.update(audit_sample(sample, model, mode, both, oracle))

    rows = []
    for (mode, guard), chunks in records.items():
        hits = sum(x for x, _ in chunks)
        unguarded_hits = sum(x for x, _ in records[mode, False])
        risks = np.concatenate([risk for _, risk in chunks])
        bad = int((risks > Q0).sum())
        require(len(risks) == n and hits <= flagged, "sample size")
        row = {
            "seed": seed,
            "B": b,
            "pi": pi,
            "model": model,
            "mode": mode,
            "rule": "guard" if guard else "E229",
            "n": n,
            "test_flags": flagged,
            "empty_banks": empty,
            "empty_fraction": empty / n,
            "empty_probability": (1 - pi) ** (b // sample.g),
            "hits": hits,
            "marginal": hits / n,
            "EV": GRID["K"] * hits / n,
            "mean_R": float(risks.mean()),
            "bad_banks_count": bad,
            "bad_banks": bad / n,
            "R_quantiles": np.quantile(risks, QUANTILES).tolist(),
            "retained_null_fraction": hits / unguarded_hits if unguarded_hits else None,
            "analytic": analytic(b, pi, model, guard),
        }
        if not pilot:
            row["marginal_ci"] = interval(hits, n)
            row["EV_ci"] = [GRID["K"] * v for v in row["marginal_ci"]]
            row["bad_banks_ci"] = interval(bad, n)
        rows.append(row)
    return rows, counts


def summarize(rows):
    groups = {}
    misses = []
    keys = ("model", "B", "pi", "mode", "rule")
    for row in rows:
        key = tuple(row[k] for k in keys)
        groups.setdefault(key, []).append(row)
        if row["analytic"]:
            for name, value in row["analytic"].items():
                if value is not None:
                    lo, hi = row[name + "_ci"]
                    if not lo <= value <= hi:
                        misses.append({"key": key, "seed": row["seed"], "metric": name, "exact": value, "ci": [lo, hi]})
    results, primary = [], []
    for key, pair in groups.items():
        require([v["seed"] for v in pair] == GRID["seeds"], "seed pairing")
        item = dict(zip(keys, key, strict=True))
        for name, target in (("marginal", Q0), ("bad_banks", DELTA)):
            item[name] = decision([v[name + "_ci"] for v in pair], target)
        item["joint_pass"] = item["marginal"] == item["bad_banks"] == "pass"
        results.append(item)
        if key[:3] == ("exp", 60, 0.55):
            primary.append({**item, "rows": pair})
    return {"primary": primary, "analytic_outside_ci": misses, "decisions": results}


def run(pilot):
    rows = []
    checks = Counter()
    oracle = load_bank()
    seeds = [GRID["pilot_seed"]] if pilot else GRID["seeds"]
    for seed, model in product(seeds, GRID["models"]):
        for b, j in product(GRID["B"], range(len(GRID["pi"]))):
            batch, audit = cell(seed, b, j, model, pilot, oracle)
            rows.extend(batch)
            checks.update(audit)
        print(json.dumps({"seed": seed, "model": model, "rows": len(rows)}), flush=True)
    require(len(rows) == (ROWS // len(GRID["seeds"]) if pilot else ROWS), "incomplete grid")
    summary = {
        "pilot": pilot,
        "design_full_only": design(GRID["n"]),
        "observed_rows": len(rows),
        "analytic_witnesses": certificates(),
        "panel": panels(),
        "gamma_audit": guard_quantile_check(),
        "pilot_checks": dict(checks) if pilot else None,
        "baselines": {"rank_hits": 0, "native_probability": "pi", "remark": "No flag means no application"},
        "independent_bank_query_pairs": len(seeds)
        * len(GRID["models"])
        * len(GRID["B"])
        * len(GRID["pi"])
        * GRID["pilot_n" if pilot else "n"],
    }
    if not pilot:
        summary.update(summarize(rows))
    return summary, {"R_quantile_levels": QUANTILES, "rows": rows}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    require(not STOP.exists(), "STOP")
    start = monotonic()
    out = HERE / "results"
    prefix = "pilot-" if args.pilot else ""
    src = {p.name: digest(p) for p in (HERE / "protocol.json", *sorted(HERE.glob("*.py")))}
    src["../E229-record-tail/record.py"] = digest(ORACLE)
    require(digest(ORACLE) == PROTOCOL["execution"]["oracle_sha256"], "oracle hash")
    require(src["protocol.json"] == "33f89ffdd1c7acf15fdcf9a5c4189b4f4beabe5c409388a2754a45ad1eefba6d", "protocol hash")
    versions = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    if not args.pilot:
        prior = json.loads((out / "pilot-status.json").read_text(encoding="utf-8"))
        require(
            prior["state"] == "complete" and prior["source"] == src and prior["versions"] == versions, "pilot mismatch"
        )
        for name, sha in prior["outputs"].items():
            require(digest(out / name) == sha, "pilot data mismatch")
    if not args.verify:
        require(
            not any((out / f"{prefix}{stem}.json").exists() for stem in ("rows", "summary", "status")), "use --verify"
        )
    summary, raw = run(args.pilot)
    payloads = {prefix + "summary.json": encode(summary), prefix + "rows.json": encode(raw)}
    status = {
        "state": "complete",
        "pilot": args.pilot,
        "source": src,
        "versions": versions,
        "outputs": {name: hashlib.sha256(data).hexdigest() for name, data in payloads.items()},
    }
    payloads[prefix + "status.json"] = encode(status)
    require(not STOP.exists(), "STOP")
    if args.verify:
        for name, data in payloads.items():
            require((out / name).read_bytes() == data, f"replay mismatch: {name}")
    else:
        out.mkdir(exist_ok=True)
        for name, data in payloads.items():
            with (out / name).open("xb") as file:
                file.write(data)
    print(
        json.dumps(
            {
                "pilot": args.pilot,
                "verified": args.verify,
                "rows": len(raw["rows"]),
                "hashes": status["outputs"],
                "seconds": round(monotonic() - start, 2),
                "pilot_checks": summary["pilot_checks"],
                "analytic_outside_ci": summary.get("analytic_outside_ci"),
            }
        )
    )


if __name__ == "__main__":
    main()
