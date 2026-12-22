"""Frozen E234 pilot, rank audit, and gate before any full-seed generation."""

import json
import platform
import random
import sys
from dataclasses import asdict
from datetime import datetime
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter

import numba
import numpy as np
import river
import scipy
from engine import (
    CODE,
    HERE,
    LAWS,
    LOGS,
    MAIN,
    PILOT,
    N,
    _generate,
    cell,
    check,
    check_reference,
    components,
    digest,
    exact_checks,
    histories,
    verify_cell,
)
from river import drift, stats
from scipy.stats import beta

from tools.markov_charts import Chart
from tools.markov_scores import exp_glr
from tools.markov_weighted import WeightedPlan, _Proposal, _run

RAW = HERE / "results"
NIGHT = CODE / "docs/research/markov-selective/night"
PROTOCOL = "6a0077b5c8583b41e78dd263474f95d87c167a140914d7d280c11d93868a589c"
VERSIONS = ("3.12.10", "2.3.5", "1.18.1", "0.26.1", "0.68.1")
SCORES = ("glr", "cusum", "zmax")
PLANS = tuple(WeightedPlan("ph", s, 3999, 8) for s in ("glr", Chart("cusum", F(3, 20)), Chart("zmax", F(3, 20))))


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def save_json(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, default=str, allow_nan=False, indent=2)
        out.write("\n")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def arrays(path):
    with np.load(path, allow_pickle=False) as data:
        return dict(data)


def inputs():
    versions = (platform.python_version(), np.__version__, scipy.__version__, river.__version__, numba.__version__)
    check(versions == VERSIONS, f"version mismatch {versions}")
    paths = [
        HERE / "pilot.py",
        HERE / "engine.py",
        HERE / "test_engine.py",
        NIGHT / "review-04.json",
        NIGHT / "step-04.json",
    ]
    paths += [
        CODE / "tools" / f"markov_{s}.py"
        for s in ("weighted", "scores", "charts", "fiber", "oracle", "selected", "followup")
    ]
    paths.append(CODE / "fleetcal/native.py")
    for cls in (drift.ADWIN, drift.binary.DDM, drift.PageHinkley, stats.Mean):
        paths.append(Path(sys.modules[cls.__module__].__file__))
    paths += list(Path(river.__file__).parent.glob("_river_rust*.pyd"))
    for entry in read(NIGHT / "step-04.json")["evidence"]["artifacts"]:
        check(digest(CODE.parent / entry["path"]) == entry["sha256"], "Step 04 code changed")
    return {
        "protocol_sha256": PROTOCOL,
        "versions": dict(zip(("python", "numpy", "scipy", "river", "numba"), versions, strict=True)),
        "sha256": {p.relative_to(CODE).as_posix(): digest(p) for p in paths},
    }


def cp(k, n):
    return [
        0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)),
        1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k)),
    ]


def warmup():
    # Fixed, nonrandom edge cases. Pay JIT compilation before timing cells.
    x = np.array([[0, 1] * 720, [0] * 1440, [1] * 1440, [0] * 1320 + [1] * 120], dtype=np.uint8)
    _generate(np.zeros((1, 1440), dtype=np.int64), 0)
    off, tick = histories(x)
    check_reference(x, off, tick, len(x))
    components(x, off, tick, LOGS, True)


def verify_weighted(row, packed, observed):
    """Independent River selection and exact score/weight sums from saved proposals."""
    width = 8
    law = _Proposal(observed, width)
    obs = tuple(observed[720:])
    source = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    observed_ticks = []
    for i, bit in enumerate(obs, 1):
        source.update(bit)
        if source.drift_detected:
            observed_ticks.append(i)
    k = row["k"]
    check(len(observed_ticks) == k and observed_ticks[-1] == row["t"] == len(obs), "bad observed flag")

    def scores(y):
        return (exp_glr(y[:720], y[720:], cuts=range(1, len(obs) + 1)), *(p.score.key(y[720:]) for p in PLANS[1:]))

    v = scores(observed)
    proposed = [0] * 9
    matched = [0] * 9
    weights = [law.sizes[sum(obs[-8:])]]
    tails = weights * 3
    ties = weights * 3
    check(packed.shape == (3999, (len(observed) + 7) // 8), "wrong proposal array")
    rng = random.Random(row["draw_seed"])
    for bits in np.unpackbits(packed, axis=1, count=len(observed)):
        s = rng.choice(law.support)
        y = law.unrank(s, rng.randrange(law.sizes[s]))
        check(y == tuple(bits) and sum(y[-8:]) == s, "unexpected pilot proposal")
        proposed[s] += 1
        ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        times = []
        for i, b in enumerate(y[720:], 1):
            ph.update(b)
            if ph.drift_detected:
                times.append(i)
        if len(times) != k or times[-1] != len(obs):
            continue
        matched[s] += 1
        w = law.sizes[s]
        weights.append(w)
        for j, z in enumerate(scores(y)):
            tails[j] += w * int(z >= v[j])
            ties[j] += w * int(z == v[j])
    diag = row["diagnostics"]
    total = sum(weights)
    check(tuple(diag["sizes"]) == law.sizes and diag["observed_weight"] == weights[0], "stratum sizes")
    check(
        tuple(proposed) == tuple(diag["proposed_by_count"]) and tuple(matched) == tuple(diag["matched_by_count"]),
        "matches",
    )
    check(
        diag["ordinal"] == k
        and diag["tick"] == len(obs)
        and diag["proposals"] == 3999
        and diag["matched"] == sum(matched),
        "sample",
    )
    check(diag["total_weight"] == total and F(diag["observed_share"]) == F(weights[0], total), "initial weight")
    check(
        F(diag["effective_size"]) == F(total**2, sum(w * w for w in weights))
        and F(diag["largest_share"]) == F(max(weights), total),
        "weight audit",
    )
    q = F(1, 2000 * k * (k + 1))
    check(F(diag["level"]) == q, "flag budget")
    for i, name in enumerate(SCORES):
        r = row["scores"][name]
        check((r["tail_weight"], r["tied_weight"]) == (tails[i], ties[i]), "tail / tie")
        check(F(r["p_h"]) == F(tails[i], total) and r["reject"] == (tails[i] <= q * total), "rank mismatch")


def pilot_flag(path, t, k, seed, law):
    y = tuple(map(int, path[: 720 + t]))
    key = seed * 10**6 + law * 10**4 + k
    start = perf_counter()
    ranks = _run(y[:720], y[720:], PLANS, random.Random(key).randrange, key)
    seconds = perf_counter() - start
    # Recreate the same list, with no redrawing or added evaluation cases.
    audit = perf_counter()
    rng = random.Random(key)
    proposal = _Proposal(y, 8)
    packed = np.packbits(np.array([proposal.draw(rng.randrange)[1] for _ in range(3999)], dtype=np.uint8), axis=1)
    file = f"tickets-{seed}-{LAWS[law]}-{k}.npz"
    row = {
        "t": t,
        "k": k,
        "draw_seed": key,
        "seconds": seconds,
        "file": file,
        "diagnostics": asdict(ranks[0].sample),
        "scores": {
            n: {a: b for a, b in asdict(r).items() if a != "sample"} for n, r in zip(SCORES, ranks, strict=True)
        },
    }
    verify_weighted(row, packed, y)
    with (RAW / file).open("xb") as f:
        np.savez(f, bits=packed)
    row["audit_seconds"] = perf_counter() - audit
    print(
        f"pilot {seed}-{LAWS[law]} PH k={k} t={t} weighted={seconds:.2f}s audit={row['audit_seconds']:.2f}s", flush=True
    )
    return row


def ph_ticks(data):
    a, b = data["offsets"][2:4]
    return [int(t) for t in data["tick"][a:b] if t <= 336]


def pilot_summary(cells):
    summary = {}
    for law in LAWS:
        rows = [c for c in cells if c["law"] == law]
        check(len(rows) == 2, "pilot denominator")
        by_score = {}
        for name in SCORES:
            hits = [[r["t"] for r in c["ranks"] if r["scores"][name]["reject"]] for c in rows]
            any_hit = sum(bool(ts) for ts in hits)
            timely = sum(any(145 <= t <= 336 for t in ts) for ts in hits)
            by_score[name] = {
                "alerts": sum(map(len, hits)),
                "early_alerts": sum(t < 145 for ts in hits for t in ts),
                "paths_with_alert": any_hit,
                "paths_in_window": timely,
                "denominator": 2,
                "cp95": cp(any_hit, 2),
                "window_cp95": cp(timely, 2),
            }
        seconds = sum(r["seconds"] for c in rows for r in c["ranks"])
        summary[law] = {
            "ph_flags": [len(c["ranks"]) for c in rows],
            "scores": by_score,
            "rank_seconds": seconds,
            "scenario_100_address_seconds": seconds * 50,
        }
    return summary


def pilot():
    check(digest(HERE / "README.md") == PROTOCOL, "protocol must be the frozen original")
    inp = inputs()
    start = now()
    RAW.mkdir(exist_ok=True)
    with (RAW / "protocol.md").open("xb") as f:
        f.write((HERE / "README.md").read_bytes())
    warmup()
    cells = []
    for seed in PILOT:
        for law, name in enumerate(LAWS):
            data, meta = cell(seed, law, 2)
            meta["rational_max_abs_error"] = exact_checks(data, seed, law)
            meta["file"] = f"pilot-{seed}-{name}.npz"
            with (RAW / meta["file"]).open("xb") as f:
                np.savez(f, **data)
            first = np.unpackbits(data["bits"][0])
            times = ph_ticks(data)
            print(f"pilot {seed}-{name} PH flags through 336: {times}", flush=True)
            meta["ranks"] = [pilot_flag(first, t, k, seed, law) for k, t in enumerate(times, 1)]
            cells.append(meta)
    compute = sum(c["engine_seconds"] for c in cells)
    # Conservative single-process projection with a factor of two and 60 s overhead.
    projection = 2 * compute * (N * len(MAIN) * len(LAWS)) / 12 + 60
    files = [c["file"] for c in cells] + [r["file"] for c in cells for r in c["ranks"]]
    result = {
        "start": start,
        "end": now(),
        "inputs": inp,
        "cells": cells,
        "summary": pilot_summary(cells),
        "projected_seconds": projection,
        "output_hashes": {f: digest(RAW / f) for f in files},
    }
    check(inp == inputs(), "pilot inputs changed")
    save_json(RAW / "pilot.json", result)
    print(f"pilot checks passed, projected serial time {projection:.1f} s", flush=True)
    return result


def verify_pilot(full=True):
    doc = read(RAW / "pilot.json")
    check(digest(RAW / "protocol.md") == PROTOCOL and doc["inputs"] == inputs(), "pilot inputs mismatch")
    for f, h in doc["output_hashes"].items():
        check(digest(RAW / f) == h, "pilot artifact " + f)
    check([(c["seed"], c["law"]) for c in doc["cells"]] == [(s, l) for s in PILOT for l in LAWS], "pilot cells")
    for c in doc["cells"]:
        law = LAWS.index(c["law"])
        data = arrays(RAW / c["file"])
        check(c["n"] == 2 and c["rational_max_abs_error"] < 1e-8, "pilot gate")
        if full:
            verify_cell(data, c)
            check(exact_checks(data, c["seed"], law) == c["rational_max_abs_error"], "rational discrepancy")
        check([r["t"] for r in c["ranks"]] == ph_ticks(data), "PH events")
        for k, r in enumerate(c["ranks"], 1):
            check(r["k"] == k and r["draw_seed"] == c["seed"] * 10**6 + law * 10**4 + k, "proposal seed")
            if full:
                original = tuple(map(int, np.unpackbits(data["bits"][0])[: 720 + r["t"]]))
                verify_weighted(r, arrays(RAW / r["file"])["bits"], original)
    check(doc["summary"] == pilot_summary(doc["cells"]), "pilot summary")
    return doc
