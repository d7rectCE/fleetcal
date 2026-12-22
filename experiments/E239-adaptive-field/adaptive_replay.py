"""E239. Exact readings, filter masks and isolated CLI checks. No marker input to continuous()."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OLD = HERE.parent / "E238-markov-field"
NIGHT = CODE / "docs/research/markov-selective/night"
sys.path[:0] = [str(CODE), str(OLD)]

from field_monitor import DETECTORS, FILTERS, RULES, H, Q, T, check, compact, flags_for, hash_value, matches
from losses import counts

from fleetcal._adaptive_exact import planned, rank
from fleetcal.adaptive_markov import AdaptiveMarkovMonitor
from fleetcal.annotate_markov import as_json

CUTS = (144, 145, 146)


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP requested")


def plan(ref, h, c, rule):
    return {
        "references": {"x": list(map(int, ref))},
        "horizon": h,
        "alpha": "1/2000",
        "mode": "continuous" if c is None else "planned",
        "delta": 0,
        "sources": list(DETECTORS),
        "require_flag": rule != "standalone",
        **({} if c is None else {"c": c, "T": h}),
    }


def facts(ctl, flags, rule):
    for t, (bit, names) in enumerate(zip(ctl, flags, strict=True), 1):
        selected = names if rule in ("standalone", "or") else [n for n in names if n == rule]
        yield {"address": "x", "tick": t, "fact_id": str(t), "error": int(bit), "flags": selected}


def direct(ref, ctl, flags, c, rule, *, serialize=False):
    """One direct run, including updates after the first issue."""
    api = AdaptiveMarkovMonitor(**plan(ref, len(ctl), c, rule))
    digest = hashlib.sha256()
    values = []
    crossed = []
    alerts = []
    output = []
    fixed = None
    for fact in facts(ctl, flags, rule):
        r = api.update(**fact)
        if serialize:
            output.append(as_json(r))
        check(r.threshold == Q and (r.p_fixed is not None) == (c is not None and r.tick == len(ctl)), "source")
        hash_value(digest, r.p_now)
        values.append(compact(r.p_now))
        if r.p_now <= Q:
            crossed.append(r.tick)
        if r.p_fixed is not None:
            fixed = str(r.p_fixed)
        if r.alert:
            alerts.append(r.tick)
    api.close()
    check(len(alerts) <= 1, "duplicate issue")
    return {
        "exact_now_sha256": digest.hexdigest(),
        "p_now": values,
        "crossings": crossed,
        "alert": next(iter(alerts), None),
        "fixed": fixed,
        "output": output,
    }


def journal(start, flags, line):
    events = [[t, start + t - 1, names, line["p_now"][t - 1]] for t, names in enumerate(flags, 1) if names]
    return {
        "start": start,
        "flags": events,
        "raw_first": {n: next((t for t, _, names, _ in events if matches(n, names)), None) for n in FILTERS},
        "exact_now_sha256": line["exact_now_sha256"],
        "p_now": line["p_now"],
        "crossings": line["crossings"],
    }


def mask(crossings, flags):
    return {n: next((t for t in crossings if matches(n, flags[t - 1])), None) for n in RULES}


def continuous(ref, ctl, start, *, audit=()):
    stop()
    flags = flags_for(ctl)
    line = direct(ref, ctl, flags, None, "standalone")
    block = journal(start, flags, line)
    block["alerts"] = mask(line["crossings"], flags)
    check(block["alerts"]["standalone"] == line["alert"], "standalone")
    for rule in audit:
        r = direct(ref, ctl, flags, None, rule)
        check(
            (line["exact_now_sha256"], block["alerts"][rule]) == (r["exact_now_sha256"], r["alert"]),
            "continuous " + rule,
        )
    return block


def batch(start, values, last):
    check(len(values) % H == 0 and 0 < start <= last, "misaligned batch")
    return [
        continuous(
            values[j - H : j], values[j : j + H], start + j - H, audit=("or",) if start + j - H in (H, last) else ()
        )
        for j in range(H, len(values), H)
    ]


def compare_flags(new, old):
    check(new["start"] == old["start"] and new["raw_first"] == old["raw_first"], "E238 raw first")
    check([v[:3] for v in new["flags"]] == [v[:3] for v in old["flags"]], "E238 raw ticks")


def cut_result(x, m, c, flags):
    idx = m + c - 1
    total = tuple(counts(x))
    pre = tuple(counts(x[:idx]))
    post = tuple(counts(x[idx - 1 :]))
    first, last = int(x[0]), int(x[-1])
    raw = rank(first, last, total, post)
    fixed = planned(first, last, total, pre)
    inside = total[1 + first] <= 3
    pure = all(z == first for z in x[:idx]) and all(z != first for z in x[idx:])
    gate = sorted({n for names in flags[c - 1 :] for n in names})

    def issues(p):
        return {n: len(flags) if p <= Q and matches(n, gate) else None for n in RULES}

    check((not pure or raw == 1) and (inside or fixed == raw) and (pure or fixed >= raw), "correction")
    return {
        "c": c,
        "r": str(raw),
        "p_fixed": str(fixed),
        "B": inside,
        "D_star": pure,
        "active_flags": gate,
        "raw_alerts": issues(raw),
        "alerts": issues(fixed),
    }


def retrospective(ref, ctl, start, *, audit=()):
    stop()
    check((len(ref), len(ctl)) == (H, T), "planned geometry")
    flags = flags_for(ctl)
    x = tuple(map(int, ref)) + tuple(map(int, ctl))
    line = direct(ref, ctl, flags, 145, "standalone")
    out = journal(start, flags, line)
    out["cuts"] = {}
    for c in CUTS:
        row = cut_result(x, H, c, flags)
        if c == 145:
            check(row["p_fixed"] == line["fixed"] and row["alerts"]["standalone"] == line["alert"], "central rank")
        for rule in audit:
            other = direct(ref, ctl, flags, c, rule)
            check(
                (line["exact_now_sha256"], row["p_fixed"], row["alerts"][rule])
                == (other["exact_now_sha256"], other["fixed"], other["alert"]),
                "direct cut " + str(c) + " " + rule,
            )
        out["cuts"][str(c)] = row
    return out


def cli_check(ref, ctl, block, *, stdin=False):
    """No worker pool exists while a CLI child is running."""
    stop()
    flags = flags_for(ctl)
    expected = direct(ref, ctl, flags, None, "or", serialize=True)
    check(
        expected["exact_now_sha256"] == block["exact_now_sha256"] and expected["alert"] == block["alerts"]["or"],
        "OR API",
    )
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp)
        spec = path / "plan.json"
        log = path / "facts.jsonl"
        spec.write_text(json.dumps(plan(ref, len(ctl), None, "or")), encoding="utf-8")
        data = "".join(json.dumps(fact) + "\n" for fact in facts(ctl, flags, "or"))
        log.write_text(data, encoding="utf-8")
        cmd = [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.annotate_adaptive", str(spec)]
        results = []
        for pipe in (False, True) if stdin else (False,):
            run = subprocess.run(
                [*cmd, "-" if pipe else str(log)],
                cwd=CODE,
                input=data if pipe else None,
                capture_output=True,
                encoding="utf-8",
                timeout=120,
                check=True,
            )
            check(not run.stderr and run.stdout.splitlines() == expected["output"], "CLI and OR API differ")
            results.append(hashlib.sha256(run.stdout.encode()).hexdigest())
        return results
