"""Frozen comparison paths. No change date given to either monitor."""

import hashlib
import json
import subprocess
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

from gap_grid import CODE, DETECTORS, HERE, C, H, check, reference, stop

from fleetcal.annotate_gap import as_json
from fleetcal.forecast_gap import ForecastGapMonitor

ARMS = ("current", "switched")
RATIOS = (F(1, 4), F(1, 2), F(3, 4), F(99, 100))
Q = F(1, 2000)
MODES = ("flags", "standalone")
RULES = (*MODES, *DETECTORS)
SCORES = ("gap", "binary")


def version(t, arm):
    return "F" if t >= C and arm == "switched" else "N"


def history(rows, arm):
    out = [[] for _ in rows]
    if rows:
        bits = [r[version(r["tick"], arm)]["bit"] for r in rows]
        for name, times in zip(DETECTORS, reference(bits), strict=True):
            for t in times:
                out[t - 1].append(name)
    return out


def plan(mode):
    return {"addresses": ["GB"], "horizon": H, "mode": mode, "alpha": "0.0005"}


def as_input(s):
    v = F(s)
    if v.denominator == 1:
        return v.numerator
    for i in range(1, 37):
        decimal = v * 10**i
        if decimal.denominator == 1:
            return f"{decimal.numerator}e-{i}"
    raise ValueError("not a supported finite decimal")


def event(row, arm, control, names):
    t = row["tick"]
    a, b = row[version(t, arm)], row[control]
    key = row["start"]
    return {
        "address": "GB",
        "tick": t,
        "fact_id": key,
        "candidate_fact_id": key,
        "control_fact_id": key,
        "candidate_time": a["published"],
        "control_time": b["published"],
        "reveal_time": row["reveal"],
        "candidate": as_input(a["mw"]),
        "control": as_input(b["mw"]),
        "actual": as_input(row["Y"]["mw"]),
        "flags": names,
    }


def cli(mode, inputs, expected):
    check(len(inputs) == H, "CLI must close")
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        p = Path(folder) / "plan.json"
        p.write_text(json.dumps(plan(mode)), encoding="utf-8")
        cmd = [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.annotate_gap", str(p), "-"]
        run = subprocess.run(
            cmd,
            cwd=CODE,
            input="".join(json.dumps(v) + "\n" for v in inputs),
            capture_output=True,
            encoding="utf-8",
            check=True,
            timeout=120,
        )
        check(not run.stderr and run.stdout.splitlines() == expected, "CLI/API mismatch")
        return hashlib.sha256(run.stdout.encode()).hexdigest()


def exact_text(v):
    if v == 1:
        return "1"
    return f"{Decimal(v.numerator):f}/{Decimal(v.denominator):f}"


def hit(text):
    n, _, d = text.partition("/")
    num, den = int(Decimal(n)), int(Decimal(d or "1"))
    check(0 < num <= den, "p out of range")
    return 2000 * num <= den


def firsts(log, score):
    first = dict.fromkeys(RULES)
    for r in log:
        if hit(r["p_" + score]):
            for name in ("standalone", *(("flags",) if r["flags"] else ()), *r["flags"]):
                if first[name] is None:
                    first[name] = r["tick"]
    return first


def contrast(a, b, y):
    # Independent orientation check via the midpoint, valid also outside [a,b].
    return max(F(-1), min(F(1), (a + b - 2 * y) / (a - b))) if a != b else F()


def replay(rows, arm, control, names, *, check_cli=False):
    """Feed both real API modes, compare normalized wealth with four direct fraction products."""
    stop()
    monitors = {mode: ForecastGapMonitor(**plan(mode)) for mode in MODES}
    inputs = []
    expected = {mode: [] for mode in MODES}
    alerts = {mode: [] for mode in MODES}
    products = [F(1)] * 4
    positive = negative = 0
    log = []
    total_d = total_z = F()
    distinct = 0
    for r, flags in zip(rows, names, strict=True):
        t = r["tick"]
        if t % 120 == 0:
            stop()
        e = event(r, arm, control, flags)
        if check_cli:
            inputs.append(e)
        x, y, b = map(F, (e["candidate"], e["actual"], e["control"]))
        d = contrast(x, b, y)
        z = d * abs(x - b)
        db = int(50 * abs(x - y) > y) - int(50 * abs(b - y) > y)
        check(db == r[version(t, arm)]["bit"] - r[control]["bit"], "binary contrast")
        positive += db == 1
        negative += db == -1
        total_d += d
        total_z += z
        distinct += x != b
        if d:
            products = [v * (1 + s * d) for s, v in zip(RATIOS, products, strict=True)]
        wealth = sum(i * v for i, v in enumerate(products, 1)) / 10
        p = min(F(1), 1 / wealth)
        binary = sum(i * (1 + s) ** positive * (1 - s) ** negative for i, s in enumerate(RATIOS, 1)) / 10
        pb = min(F(1), 1 / binary)
        for mode, m in monitors.items():
            value = m.update(**e)
            check(value.p_now == value.p_adjusted == p and value.threshold == Q, "rational p")
            check(
                (value.normalized, value.difference, value.mean_normalized, value.mean_difference, value.nonzero_gaps)
                == (d, z, total_d / t, total_z / t, distinct),
                "score or prefix",
            )
            check(value.eligible == (mode == "standalone" or bool(flags)), "gate")
            if value.alert:
                alerts[mode].append(t)
            if check_cli:
                expected[mode].append(as_json(value))
        log.append(
            {
                "tick": t,
                "flags": flags,
                "D": str(d),
                "Z": str(z),
                "D_bin": db,
                "p_gap": exact_text(p),
                "p_binary": exact_text(pb),
            }
        )
    first = {s: firsts(log, s) for s in SCORES}
    cli_hash = {}
    for mode, m in monitors.items():
        tick = first["gap"][mode]
        check(alerts[mode] == ([tick] if tick else []), "API and journal disagreement")
        if len(rows) == H:
            m.close()
        else:
            check(m.remaining == {"GB": H - len(rows)}, "partial horizon")
        if check_cli:
            cli_hash[mode] = cli(mode, inputs, expected[mode])
    return {"events": log, "first": first, "cli_sha256": cli_hash}
