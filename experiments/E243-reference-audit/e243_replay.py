"""SQLite restart at the planned decision and comparison to a fresh unbroken stream."""

import io
import json
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import closing, redirect_stdout
from fractions import Fraction as F
from itertools import pairwise
from math import prod
from pathlib import Path
from types import SimpleNamespace

from e243_exact import AFTER, BEFORE, P, Q, check, direct_g, mle, number, sha
from river import drift

from fleetcal import robust_runner
from fleetcal.annotate_robust import as_json
from fleetcal.robust_markov import RobustMarkovMonitor
from tools.markov_charts import Chart
from tools.markov_terminal import terminal_rank

CODE = Path(__file__).resolve().parents[2]
NIGHT = CODE / "docs/research/markov-selective/night"
C, T, H = 145, 336, 720
RIVER = ["adwin", "ddm", "ph"]
LOCAL = ["cusum", "zmax"]
QUOTA = F(1, 2000)


def stop():
    if (NIGHT / "STOP").exists():
        raise SystemExit("STOP")


def encode(row):
    return (json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode()


def settings(ref):
    return {
        "references": {"Elexon": list(ref)},
        "mode": "planned",
        "h": "1/500",
        "alpha": "1/2000",
        "horizon": H,
        "c": C,
        "T": T,
        "internal": LOCAL,
        "river": RIVER,
        "assume_bound": False,
        "require_flag": True,
    }


def execute(folder, flags, cli):
    stop()
    args = [str(folder / "plan.json"), "--state", str(folder / "state.sqlite"), *flags]
    if cli:
        p = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.robust_runner", *args],
            cwd=CODE,
            capture_output=True,
            timeout=120,
            check=False,
        )
        check(p.returncode == 0 and not p.stderr, f"CLI failed {p.returncode}: {p.stderr[:220]!r}")
        return p.stdout
    output = io.BytesIO()
    with redirect_stdout(SimpleNamespace(buffer=output)):
        rc = robust_runner.main(args)
    check(rc == 0, "runner exit")
    return output.getvalue()


def restart(plan, rows, cli):
    n = len(rows)
    check(0 < n <= H, "empty or long control")
    cut = min(T, n)
    with tempfile.TemporaryDirectory(prefix="E243-") as tmp:
        folder = Path(tmp)
        (folder / "plan.json").write_bytes(encode(plan))
        first = folder / "first.jsonl"
        second = folder / "second.jsonl"
        facts = list(map(encode, rows))
        first.write_bytes(b"".join(facts[:cut]))
        output = execute(folder, [str(first), "--compact"], cli)
        duplicate = None
        if n >= T:
            second.write_bytes(b"".join(facts[T - 1 :]))
            continuation = execute(folder, [str(second), *(["--close"] if n == H else [])], cli)
            again, tail = continuation.split(b"\n", 1)
            duplicate = json.loads(again)
            check(
                duplicate
                == {
                    **json.loads(output.splitlines()[-1]),
                    "alert": False,
                    "would_alert": False,
                    "duplicate": True,
                    "status": "duplicate",
                },
                "retry at T",
            )
            output += tail
        dumped = execute(folder, ["--dump"], cli)
        check(output == dumped and len(output.splitlines()) == n, "dump or length mismatch")
        with closing(sqlite3.connect((folder / "state.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
            check(db.execute("SELECT n,closed FROM period").fetchall() == [(n, int(n == H))], "closure")
            check(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "integrity")
    evidence = {
        "received": n,
        "remaining": H - n,
        "closed": n == H,
        "duplicate_T": duplicate,
        "plan_sha256": sha(encode(plan)),
        "facts_sha256": sha(b"".join(facts)),
        "dump_sha256": sha(dumped),
    }
    return evidence, dumped


def flags_for(bits):
    # Fresh direct River and full suffix maximization, independent of the runner.
    sources = {}
    for name, obj in zip(
        RIVER, (drift.ADWIN(), drift.binary.DDM(), drift.PageHinkley(mode="up", threshold=8, delta=0.01)), strict=True
    ):
        hits = []
        for t, x in enumerate(bits, 1):
            obj.update(x)
            if obj.drift_detected:
                hits.append(t)
        sources[name] = hits
    for name in LOCAL:
        sources[name] = list(Chart(name, F(3, 20), F(5)).flags(bits))
    return sources


def current_values(ref, bits):
    """D/B via the LR sum relative to the all-P path, plus an explicit split sum at T."""
    edges = [2 * x + y for x, y in pairwise([*ref, *bits])]
    prior = edges[: len(ref) - 1]
    counts = Counter(prior)
    base = prod(BEFORE[i] for i in prior)
    ratio = F()
    controls = edges[len(prior) :]
    for t, i in enumerate(controls, 1):
        counts[i] += 1
        base *= BEFORE[i]
        ratio = (ratio + 1) * F(AFTER[i], BEFORE[i])
        mix = base * (H - t + ratio)
        if t == T:
            exact = (H - t) * base
            for cut in range(t):
                exact += (
                    prod(BEFORE[e] for e in prior)
                    * prod(BEFORE[e] for e in controls[:cut])
                    * prod(AFTER[e] for e in controls[cut:t])
                )
            check(exact == mix, "mixture across dates")
        likelihood = mle(counts[0], counts[1]) * mle(counts[2], counts[3])
        raw = min(F(1), likelihood * H * 50 ** (len(prior) + t) / mix)
        yield raw, direct_g(raw, len(prior) + H)


def branch(ref, bits, ids, *, cli=False):
    check(len(ref) == 720 and len(bits) == len(ids), "input lengths")
    rows = [
        {"address": "Elexon", "tick": i, "fact_id": uid, "error": bit}
        for i, (uid, bit) in enumerate(zip(ids, bits, strict=True), 1)
    ]
    plan = settings(ref)
    evidence, dumped = restart(plan, rows, cli)
    flags = flags_for(bits)
    window = {name: [t for t in values if C <= t <= T] for name, values in flags.items()}
    plan.pop("river")
    monitor = RobustMarkovMonitor(**plan, sources=RIVER)
    evidence.update(flags=flags, at_T=None)
    for row, line, (raw, adjusted) in zip(rows, dumped.splitlines(), current_values(ref, bits), strict=True):
        t = row["tick"]
        hits = [name for name in RIVER if t in flags[name]]
        reading = monitor.update(**row, flags=hits)
        check(reading.raw_p_now == raw and reading.p_now == adjusted, "direct current p")
        check(
            reading.threshold == QUOTA and not reading.alerted and not reading.alert, "unexpected live alert or quota"
        )
        check(list(reading.internal_flags) == [name for name in LOCAL if t in flags[name]], "chart flags")
        expected = json.loads(as_json(reading, compact=True))
        expected.update(input_flags=[], river_flags=hits, duplicate=False)
        check(json.loads(line) == expected, f"API or flags differ at tick {t}")
        if t != T:
            check(
                not reading.eligible
                and not reading.would_alert
                and reading.p_fixed is None
                and reading.decision_source is None,
                "unscheduled decision",
            )
            continue
        rank = terminal_rank([*ref, *bits[:T]], T - C + 1, P, Q)
        fixed = direct_g(rank.p, len(ref) - 1 + T)
        gate = any(window.values())
        check(
            reading.raw_p_fixed == rank.p and reading.p_fixed == fixed and reading.decision_source == "p_fixed",
            "terminal rank",
        )
        check(reading.eligible == gate and reading.would_alert == (gate and fixed <= QUOTA), "planned release")
        evidence["at_T"] = {
            "raw_p_fixed": number(rank.p),
            "p_fixed": number(fixed),
            "raw_p_now": number(raw),
            "p_now": number(adjusted),
            "rank_upper": str(rank.upper_paths),
            "rank_size": str(rank.paths),
            "tied": str(rank.tied_paths),
            "errors": sum(bits[C - 1 : T]),
            "window_flags": window,
            "gate": gate,
            "raw_no_gate": rank.p <= QUOTA,
            "raw_with_gate": gate and rank.p <= QUOTA,
            "corrected_no_gate": fixed <= QUOTA,
            "would_alert": reading.would_alert,
            "actual_alert": reading.alert,
            "target": row["fact_id"],
        }
    if len(bits) == H:
        monitor.close()
    else:
        check(monitor.remaining == {"Elexon": H - len(bits)}, "partial stream")
    return evidence, dumped
