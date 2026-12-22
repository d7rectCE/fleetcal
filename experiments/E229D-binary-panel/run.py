"""E229D: binary panel ranks, fixed-bank validation and exact first-flag audit."""

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

import numpy as np
from binary_panel import BinaryPanel, require
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E212-native-rate" / "results"
ALTS = ("step25", "step45", "ramp45")
EPS = 0.05 / 84
K = 100
H = 720


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, allow_nan=False, indent=2) + "\n").encode()


def first_flags(seed, key, detector, manifest, inputs, pilot):
    path = SOURCE / f"{seed}-{key}-{detector}.npz"
    digest = sha(path)
    require(manifest["cells"][path.name]["sha256"] == digest, "E212 inputs")
    inputs[path.name] = digest
    with np.load(path, allow_pickle=False) as archive:
        counts = archive["counts"]
        offsets = archive["offsets"]
        ticks = archive["ticks"]
    require(len(counts) == {"bank": 20000, "null": 40000}.get(key, 4000), "wrong cohort")
    require(np.array_equal(counts > 0, np.diff(offsets) > 0) and np.all((ticks >= 1) & (ticks <= H)), "record flags")
    t = np.full(len(counts), H + 1, dtype=int)
    t[counts > 0] = ticks[offsets[:-1][counts > 0]]
    return t[:300] if pilot and key != "bank" else t


def make_plan(history, detector, cap):
    addresses = [str(i) for i in range(K)]
    return {
        "detector": detector,
        "basis": "exchangeable_dominating_panels",
        "cap": cap,
        "addresses": addresses,
        "horizon": H,
        "history": [{"complete_ticks": H, "flags": [str(i) for i in np.flatnonzero(row <= H)]} for row in history],
    }


def streamed(plan, times):
    panel = BinaryPanel(plan)
    events = {}
    for i, t in enumerate(times):
        if t <= H:
            events.setdefault(t, []).append(str(i))
    selected = []
    for tick in range(1, H + 1):
        output = panel.observe({"tick": tick, "flags": events.get(tick, [])})
        selected.extend(int(row["address"]) for row in output["flags"] if row["issued"])
    return selected


def audit(plan, healthy, changed, eligible, pilot):
    m = 3 if pilot else 400
    times = np.column_stack([healthy[: m * (K - 1)].reshape(m, K - 1), changed[:m]])
    cap = plan["cap"]
    first = np.argsort(times, axis=1, kind="stable")[:, :cap]
    chosen = (np.take_along_axis(times, first, axis=1) <= H) & eligible
    for i in range(3):
        require(streamed(plan, times[i]) == first[i][chosen[i]].tolist(), "stream disagreement")
    target = np.any(chosen & (first == K - 1), axis=1)
    ticks = times[:, -1]
    early = target & (ticks <= 240)
    timely = target & (ticks >= 241) & (ticks <= 432)
    late = target & (ticks > 432)
    penalties = np.where(timely | late, ticks - 241, 480)
    return {
        "panels": m,
        "timely": int(timely.sum()),
        "early": int(early.sum()),
        "late": int(late.sum()),
        "miss": int((~target).sum()),
        "healthy_issues": int(chosen.sum() - target.sum()),
        "mean_penalty": float(penalties.mean()),
    }


def upper(x, n):
    return float(beta.isf(EPS, x + 1, n - x)) if x < n else 1.0


def lower(x, n):
    return float(beta.ppf(EPS, x, n - x + 1)) if x else 0.0


def evaluate(seed, detector, data, b, cap, pilot):
    history = data["bank"][: b * K].reshape(b, K)
    plan = make_plan(history, detector, cap)
    bank = BinaryPanel(plan)
    n_active = int(np.any(history <= H, axis=1).sum())
    eligible = n_active == 0
    require(bank.eligible == eligible and (b + 1) == 20 * cap, "binary resolution")
    null = data["null"]
    n0 = int((null <= H).sum()) if eligible else 0
    u0 = upper(n0, len(null)) if eligible else 0.0
    outcomes = {}
    for key in ALTS:
        times = data[key]
        hits = int(((times >= 241) & (times <= 432)).sum()) if eligible else 0
        low = max(0.0, lower(hits, len(times)) - (K - 1) * u0 / cap)
        high = upper(hits, len(times)) if eligible else 0.0
        status = "unresolved"
        if high < 0.8:
            status = "excluded"
        elif low >= 0.8 and K * u0 <= 0.05:
            status = "passed"
        outcomes[key] = {
            "target_timely_before_cap": hits,
            "n": len(times),
            "post_cap_bounds": [low, high],
            "status": "pilot" if pilot else status,
            "audit": audit(plan, null, times, eligible, pilot),
        }
    return {
        "seed": seed,
        "detector": detector,
        "B": b,
        "cap": cap,
        "nonempty_panels": n_active,
        "fleet_p": [n_active + 1, b + 1],
        "eligible": eligible,
        "pre_cap_null": n0,
        "null_n": len(null),
        "ev_upper": K * u0,
        "outcomes": outcomes,
    }


def check_examples():
    for b, cap in ((19, 1), (59, 3)):
        plan = make_plan(np.full((b, K), H + 1), "adwin", cap)
        model = BinaryPanel(plan)
        try:
            model.observe({"tick": 2, "flags": []})
        except ValueError:
            require(model.tick == 0, "invalid tick advanced")
        else:
            raise ValueError("gap accepted")
        for tick in (1, 2):
            out = model.observe({"tick": tick, "flags": ["3", "2", "1", "0"]})
            got = [x["address"] for x in out["flags"] if x["issued"]]
            require(got == ([str(i) for i in range(cap)] if tick == 1 else []), "capacity or tie rule")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results" / "v2"
    src = {f: sha(HERE / f) for f in ("binary_panel.py", "run.py", "protocol.json")}
    if not args.pilot:
        prior = json.loads((out / "pilot-status.json").read_text(encoding="utf-8"))
        require(prior["source"] == src and prior["sha256"] == sha(out / "pilot.json"), "pilot changed")
    check_examples()
    manifest = json.loads((SOURCE / "status.json").read_text(encoding="utf-8"))
    require(manifest["state"] == "complete" and not manifest["pilot"], "E212 incomplete")
    inputs = {"E212-status.json": sha(SOURCE / "status.json")}
    cells = []
    for seed, detector in product([21201] if args.pilot else [21201, 21202], ["adwin", "ddm", "ph"]):
        data = {c: first_flags(seed, c, detector, manifest, inputs, args.pilot) for c in ("bank", "null", *ALTS)}
        for b, cap in ((19, 1), (59, 3)):
            cells.append(evaluate(seed, detector, data, b, cap, args.pilot))
    summary = encode({"tail": EPS, "cells": cells})
    # CLI pipe handling changed after the first replay. Preserve and compare both outputs.
    original = out.parent / ("pilot.json" if args.pilot else "summary.json")
    if original.exists():
        require(original.read_bytes() == summary, "different from the initial calculation")
    status = encode(
        {
            "state": "complete",
            "pilot": args.pilot,
            "source": src,
            "input": inputs,
            "sha256": hashlib.sha256(summary).hexdigest(),
        }
    )
    files = {
        "pilot.json" if args.pilot else "summary.json": summary,
        "pilot-status.json" if args.pilot else "status.json": status,
    }
    if args.verify:
        for name, body in files.items():
            require((out / name).read_bytes() == body, f"replay mismatch: {name}")
    else:
        out.mkdir(parents=True, exist_ok=True)
        require(not any((out / name).exists() for name in files), "outputs exist, use --verify")
        for name, body in files.items():
            with (out / name).open("xb") as file:
                file.write(body)
    print(
        json.dumps(
            {
                "pilot": args.pilot,
                "verified": args.verify,
                "primary": [row for row in cells if row["detector"] == "adwin" and row["B"] == 19],
            }
        )
    )


if __name__ == "__main__":
    main()
