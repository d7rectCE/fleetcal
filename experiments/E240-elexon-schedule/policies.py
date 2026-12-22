"""E240. Evaluate a delivered prefix, never filling a missing bit."""

import hashlib
import json
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

from schedule import CODE, END, HERE, A, C, H, N, T, check, stop

E234 = HERE.parent / "E234-flag-ceiling"
sys.path[:0] = [str(CODE), str(E234)]
from engine import DETECTORS, reference

from fleetcal.adaptive_markov import AdaptiveMarkovMonitor
from fleetcal.annotate_markov import _fraction_text, as_json

RULES = ("standalone", "or", *DETECTORS)
ARMS = ("current", "switched")
Q = F(1, 2000)


def flags(ctl):
    rows = [[] for _ in ctl]
    if ctl:
        for name, ticks in zip(DETECTORS, reference(ctl), strict=True):
            for t in ticks:
                rows[t - 1].append(name)
    return rows


def plan(ref, planned, require):
    return {
        "references": {"GB": ref},
        "horizon": H,
        "alpha": "1/2000",
        "delta": 0,
        "sources": list(DETECTORS),
        "require_flag": require,
        "mode": "planned" if planned else "continuous",
        **({"c": C, "T": T} if planned else {}),
    }


def stream(ctl, names, rule):
    for t, (bit, values) in enumerate(zip(ctl, names, strict=True), 1):
        yield {
            "address": "GB",
            "tick": t,
            "fact_id": str(t),
            "error": bit,
            "flags": values if rule in ("standalone", "or") else [v for v in values if v == rule],
        }


def cli(spec, facts, expected):
    check(len(facts) == H, "CLI requires a complete period")
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp) / "plan.json"
        path.write_text(json.dumps(spec), encoding="utf-8")
        cmd = [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.annotate_adaptive", str(path), "-"]
        run = subprocess.run(
            cmd,
            cwd=CODE,
            input="".join(json.dumps(r) + "\n" for r in facts),
            capture_output=True,
            encoding="utf-8",
            check=True,
            timeout=120,
        )
        check(not run.stderr and run.stdout.splitlines() == expected, "CLI did not reproduce API")
        return hashlib.sha256(run.stdout.encode()).hexdigest()


def api(ref, ctl, names, planned, rule, compare_cli):
    spec = plan(ref, planned, rule != "standalone")
    monitor = AdaptiveMarkovMonitor(**spec)
    facts = list(stream(ctl, names, rule))
    p = []
    crossings = []
    issued = []
    output = []
    fixed = None
    for fact in facts:
        r = monitor.update(**fact)
        if compare_cli:
            output.append(as_json(r))
        check(r.threshold == Q and (r.p_fixed is not None) == (planned and r.tick == T), "decision schedule")
        p.append(_fraction_text(r.p_now))
        if r.p_now <= Q:
            crossings.append(r.tick)
        if r.p_fixed is not None:
            fixed = str(r.p_fixed)
        if r.alert:
            issued.append(r.tick)
    check(len(issued) <= 1, "duplicate issue")
    if len(ctl) == H:
        monitor.close()
    else:
        check(monitor.remaining == {"GB": H - len(ctl)}, "incorrect partial period")
    return p, crossings, fixed, next(iter(issued), None), cli(spec, facts, output) if compare_cli else None


def accepts(rule, names):
    return rule == "standalone" or (bool(names) if rule == "or" else rule in names)


def status(tick, received, planned):
    if tick is not None:
        return "early" if tick < C else "timely" if tick <= T else "late"
    return "none" if received >= (T if planned else H) else "incomplete"


def monitor(bits, rows, *, audit_all=False, compare_cli=False):
    ref, ctl = bits[:H], bits[H:]
    if len(ref) < H:
        return {"received": 0, "missing_reference": H - len(ref), "flags": [], "planned": None, "continuous": None}
    names = flags(ctl)
    active = sorted({n for v in names[C - 1 : T] for n in v})
    out = {
        "received": len(ctl),
        "missing_reference": 0,
        "flags": [[t, v] for t, v in enumerate(names, 1) if v],
        "raw_ticks": {n: [t for t, v in enumerate(names, 1) if accepts(n, v)] for n in RULES[1:]},
        "planned_gate": active if len(ctl) >= T else None,
        "D_star": None if len(bits) < END else bits[:END] == [bits[0]] * A + [1 - bits[0]] * (END - A),
    }
    for planned in (False, True):
        stop()
        p, cross, fixed, standalone, _ = api(ref, ctl, names, planned, "standalone", False)
        if planned:
            check(p == out["p_now"] and cross == out["crossings"], "mode diagnostics")
        else:
            out["p_now"] = p
            out["crossings"] = cross
        decisions = {}
        cli_digest = None
        for rule in RULES:
            if planned:
                t = T if fixed and F(fixed) <= Q and accepts(rule, active) else None
            else:
                t = next((k for k in cross if accepts(rule, names[k - 1])), None)
            if rule == "standalone":
                check(t == standalone, "standalone")
            elif rule == "or" or audit_all:
                p2, c2, f2, i2, h = api(ref, ctl, names, planned, rule, compare_cli and rule == "or")
                check((p, cross, fixed, t) == (p2, c2, f2, i2), f"filter {rule}")
                if h:
                    cli_digest = h
            decisions[rule] = {
                "tick": t,
                "status": status(t, len(ctl), planned),
                "available": rows[H + t - 1]["available"] if t else None,
                "timely": (t is not None and C <= t <= T) if len(ctl) >= T else None,
            }
        out["planned" if planned else "continuous"] = {
            "p_fixed": fixed,
            "decisions": decisions,
            "cli_sha256": cli_digest,
        }
    return out


def quality(rows, lo, hi):
    valid = [r for r in rows[lo:hi] if not r["errors"]]
    result = {"start": lo, "end_exclusive": hi, "valid": len(valid), "complete": len(valid) == hi - lo}
    for arm in ARMS:
        deviations = []
        relative = []
        for r in valid:
            y = F(r["actual"]["mw"])
            f = F(r["now" if arm == "current" or r["i"] < A else "far"]["mw"])
            deviations.append(abs(y - f))
            relative.append(abs(y - f) / y)
        errors = sum(r[arm] for r in valid)
        result[arm] = {
            "errors": errors,
            "rate": errors / len(valid) if valid else None,
            "MAE_MW": float(sum(deviations) / len(valid)) if valid else None,
            "MAPE": float(sum(relative) / len(valid)) if valid else None,
        }
    result["different_values"] = sum(r["i"] >= A and r["far"]["mw"] != r["now"]["mw"] for r in valid)
    result["different_publications"] = sum(
        r["i"] >= A and r["far"]["published"] != r["now"]["published"] for r in valid
    )
    result["different_bits"] = sum(r["current"] != r["switched"] for r in valid)
    return result


def episode(rows, coverage, *, audit_all=False, compare_cli=False):
    prefix = coverage["prefix"]
    series = {k: [r[k] for r in rows[:prefix]] for k in ARMS}
    check(series["current"][:A] == series["switched"][:A], "pre-switch mismatch")
    output = {k: monitor(series[k], rows, audit_all=audit_all, compare_cli=compare_cli) for k in ARMS}
    metrics = {
        name: quality(rows, lo, hi)
        for name, lo, hi in (("early", 0, A), ("post", A, END), ("late", END, N), ("full", 0, N))
    }
    if prefix >= H:
        check(output["current"]["p_now"][: C - 1] == output["switched"]["p_now"][: C - 1], "unequal p before c")
        check(
            [p for p in output["current"]["flags"] if p[0] < C] == [p for p in output["switched"]["flags"] if p[0] < C],
            "flag prefix",
        )
    available = prefix >= END
    increase = (metrics["post"]["switched"]["errors"] > metrics["post"]["current"]["errors"]) if available else None
    tests = {}
    for mode in ("planned", "continuous"):
        tests[mode] = {}
        for rule in RULES:
            s, u = (
                output[arm][mode]["decisions"][rule]["timely"] if available else None for arm in ("switched", "current")
            )
            tests[mode][rule] = {
                "switched": s,
                "current": u,
                "no_current": None if u is None else not u,
                "more_misses": increase,
                "success": bool(s and not u and increase),
            }
    return {
        "coverage": coverage,
        "quality": metrics,
        "arms": output,
        "tests": tests,
        "available": available,
        "primary": tests["planned"]["or"],
    }
