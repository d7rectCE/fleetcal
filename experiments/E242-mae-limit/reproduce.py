"""E242. Fixed archive, first the family ceiling, then one fixed rule, no parameter selection."""

import argparse
import gzip
import json
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction as F
from time import perf_counter

from mae_exact import INVERSE_Q, MODES, envelope, fixed, require, smaller
from mae_report import render
from technical import CODE, DESIGN, HERE, PROTOCOL, RAW, REPORT, RIGHTS, encode, pilot_gate, read, save, sha, stop

ARCHIVE = HERE.parent / "E241-forecast-gap/results"
PIN = "44d242bf35859fa5938c8cbb3db425269d4aabd8adc3cf624d4b82e3ab3511e8"
DAYS = tuple(f"{y}-{month:02d}-15" for y in range(2022, 2026) for month in (2, 6))
ARMS = ("current", "switched")
C, T, H = 145, 336, 720


def sources():
    path = ARCHIVE / "manifest.json"
    require(sha(path) == PIN, "E241 manifest drift")
    hashes = read(path)["outputs_sha256"]
    checked = {path.relative_to(CODE).as_posix(): PIN}
    for day in DAYS:
        journal = ARCHIVE / f"{day}.json.gz"
        digest = hashes[f"results/{journal.name}"]
        require(sha(journal) == digest, journal.name)
        checked[journal.relative_to(CODE).as_posix()] = digest
    return checked


def old_crossing(text):
    n, _, d = text.partition("/")
    num, den = int(Decimal(n)), int(Decimal(d or "1"))
    require(0 < num <= den, "E241 p")
    return INVERSE_Q * num <= den


def old_path(rows, run, arm):
    events = []
    first = dict.fromkeys(MODES)
    require(len(rows) == len(run["events"]), "prefix length")
    previous = None
    for t, (r, e) in enumerate(zip(rows, run["events"], strict=True), 1):
        require(t == r["tick"] == e["tick"] and not r["errors"], "broken input grid")
        start = datetime.fromisoformat(r["start"])
        pub = datetime.fromisoformat(r["Y"]["published"])
        reveal = datetime.fromisoformat(r["reveal"])
        expected = max(pub, previous + timedelta(seconds=1)) if previous else pub
        require(reveal == expected and pub >= start + timedelta(minutes=30), "disclosure clock")
        previous = reveal
        chosen = r["F" if arm == "switched" and t >= C else "N"]
        require(max(datetime.fromisoformat(x["published"]) for x in (chosen, r["B"])) < start, "publication order")
        a, b, y = map(F, (chosen["mw"], r["B"]["mw"], r["Y"]["mw"]))
        z = abs(a - y) - abs(b - y)
        g = abs(a - b)
        require(z == F(e["Z"]) and (z / g if g else 0) == F(e["D"]), "E241 continuous scores")
        require(int(50 * abs(a - y) > y) - int(50 * abs(b - y) > y) == e["D_bin"], "E241 paired misses")
        flags = e["flags"]
        require(len(flags) == len(set(flags)) and set(flags) <= {"adwin", "ddm", "ph", "cusum", "zmax"}, "flag sources")
        if old_crossing(e["p_gap"]):
            for mode in MODES:
                if first[mode] is None and (mode == "standalone" or flags):
                    first[mode] = t
        events.append(
            {
                "tick": t,
                "a": a,
                "b": b,
                "y": y,
                "z": z,
                "flags": flags,
                "start": r["start"],
                "published": r["Y"]["published"],
                "reveal": r["reveal"],
            }
        )
    require(all(run["first"]["gap"][m] == first[m] for m in MODES), "E241 first issue")
    return events, first


def prepare(day):
    raw = json.loads(gzip.decompress((ARCHIVE / f"{day}.json.gz").read_bytes()))
    require(raw["day"] == day and len(raw["rows"]) == H, "E241 date")
    count = next((i for i, r in enumerate(raw["rows"]) if r["errors"]), H)
    require(raw["coverage"]["prefix"] == count, "gap mismatch")
    rows = raw["rows"][:count]
    a = datetime.fromisoformat(raw["coverage"]["anchor"])
    require(
        all(datetime.fromisoformat(r["start"]) == a + timedelta(minutes=30 * (t - C)) for t, r in enumerate(rows, 1)),
        "timeline",
    )
    paths = {}
    for arm in ARMS:
        events, old = old_path(rows, raw["runs"]["new_B"][arm], arm)
        paths[arm] = (events, envelope(events), old)
    require(paths["current"][0][: C - 1] == paths["switched"][0][: C - 1], "unequal prechange observations")
    return day, a, paths


def timing(t, rows, a):
    if t is None:
        return {"tick": None, "status": "none" if len(rows) == H else "incomplete"}
    row = rows[t - 1]
    pub = datetime.fromisoformat(row["published"])
    reveal = datetime.fromisoformat(row["reveal"])
    return {
        "tick": t,
        "status": "early" if t < C else "timely" if t <= T else "late",
        "offset_from_tick_145": t - C,
        "intervals_to_end": t - C + 1,
        "publication": row["published"],
        "reveal": row["reveal"],
        "publication_h": (pub - a).total_seconds() / 3600,
        "reveal_h": (reveal - a).total_seconds() / 3600,
        "calendar_timely": C <= t <= T and reveal <= a + timedelta(hours=96),
    }


def describe(events, log, old, a):
    state, squares, first = fixed(events, log)
    post = log[C - 1 : T]
    metrics = {}
    for mode in MODES:
        active = [r for r in post if mode == "standalone" or r["flags"]]
        maximum = max(active, key=lambda r: F(r["exponent"]), default=None)
        possible = [r["tick"] for r in active if r["possible"]]
        reached = [r["tick"] for r in active if r["crossing"]]
        require(bool(possible) == bool(maximum and maximum["possible"]), "envelope maximum")
        require(
            first[mode]
            == next((r["tick"] for r in log if r["crossing"] and (mode == "standalone" or r["flags"])), None),
            "first crossing mismatch",
        )
        metrics[mode] = {
            "admitted_ticks": len(active),
            "largest_exponent": maximum["exponent"] if maximum else None,
            "at_max": maximum["tick"] if maximum else None,
            "possible_ticks": len(possible),
            "first_possible": possible[0] if possible else None,
            "crossings": len(reached),
            "first_crossing_in_window": reached[0] if reached else None,
            "first": timing(first[mode], log, a),
            "E241_first": timing(old[mode], log, a),
        }
    least = None
    for item in post:
        i = item["tick"] - 1
        if least is None or smaller(squares[i], squares[least]):
            least = i
    return {
        "u": str(state.u) if state.u is not None else None,
        "sigma": state.sigma,
        "nonzero_all": state.different,
        "nonzero_to_T": sum(F(r["g"]) != 0 for r in log[:T]),
        "nonzero_window": sum(F(r["g"]) != 0 for r in post),
        "sum_Z_window": str(sum(F(r["Z"]) for r in post)),
        "sum_Z_prefix_T": log[T - 1]["sum_Z"] if len(log) >= T else None,
        "sum_g2_prefix_T": log[T - 1]["sum_g2"] if len(log) >= T else None,
        "p_144": log[C - 2]["p_upper"] if len(log) >= C - 1 else None,
        "p_336": log[T - 1]["p_upper"] if len(log) >= T else None,
        "window_min_p_diagnostic": log[least]["p_upper"] if least is not None else None,
        "at_min": least + 1 if least is not None else None,
        "modes": metrics,
    }


def paired(arms, mode, growth):
    current = arms["current"]["modes"][mode]
    switched = arms["switched"]["modes"][mode]
    out = {
        "upper": growth and switched["possible_ticks"] > 0,
        "window_possible": switched["possible_ticks"] > 0,
        "window_crossing": switched["crossings"] > 0,
    }
    for key, label in (("first", ""), ("E241_first", "E241_")):
        timely = switched[key]["status"] == "timely"
        no_current = current[key]["tick"] is None or current[key]["tick"] > T
        out.update(
            {
                label + "switched_early": switched[key]["status"] == "early",
                label + "timely": timely,
                label + "current_by_T": not no_current,
                label + "success": timely and no_current and growth,
            }
        )
    out["lost_to_early"] = out["switched_early"] and out["window_crossing"]
    out["calendar_success"] = out["success"] and switched["first"]["calendar_timely"]
    require(not out["success"] or out["upper"], "ceiling contradiction")
    return out


def evaluate(day, a, paths):
    log = {}
    arms = {}
    for arm, (events, rows, old) in paths.items():
        arms[arm] = describe(events, rows, old, a)
        log[arm] = rows
    size = len(log["current"])
    summary = {"day": day, "anchor": a.isoformat(), "prefix": size, "available": size >= T, "arms": arms}
    if size >= T:
        current, switched = (paths[k][0][C - 1 : T] for k in ARMS)
        losses = [
            sum(abs(e[k] - e["y"]) for e in events) for events, k in ((current, "a"), (switched, "a"), (switched, "b"))
        ]
        n, f, b = losses
        require(
            f - b == F(arms["switched"]["sum_Z_window"]) and n - b == F(arms["current"]["sum_Z_window"]), "MAE sums"
        )
        growth = f > n and f > b
        modes = {m: paired(arms, m, growth) for m in MODES}
        summary.update(
            {
                "MAE": {k: str(v / (T - C + 1)) for k, v in zip(("N", "F", "B"), losses, strict=True)},
                "growth": growth,
                "modes": modes,
                "loss_flag_upper": modes["standalone"]["upper"] and not modes["flags"]["upper"],
                "loss_flag_crossing": modes["standalone"]["window_crossing"] and not modes["flags"]["window_crossing"],
                "loss_flag_success": modes["standalone"]["success"] and not modes["flags"]["success"],
            }
        )
    return summary, {"rights": RIGHTS, "day": day, "events": log}


def aggregate(cases):
    require([c["day"] for c in cases] == list(DAYS), "fixed dates")
    available = [c for c in cases if c["available"]]
    result = {
        "available": len(available),
        "denominator": len(cases),
        "growth": sum(c["growth"] for c in available),
        "ticks": sum(c["prefix"] for c in cases),
    }
    for m in MODES:
        counts = Counter()
        for c in available:
            counts.update(c["modes"][m])
        result[m] = dict(counts)
        result[m]["ceiling_gap"] = counts["upper"] - counts["success"]
    for k in ("loss_flag_upper", "loss_flag_crossing", "loss_flag_success"):
        result[k] = sum(c[k] for c in available)
    flags = result["flags"]
    result["verdict"] = (
        "insufficient_coverage"
        if len(available) < 6
        else "excluded_for_family"
        if flags.get("upper", 0) < 4
        else "fixed_not_met"
        if flags.get("success", 0) < 4
        else "fixed_met"
    )
    return result


def main(verify):
    start = perf_counter()
    pilot = pilot_gate(verify)
    stop()
    sources_before = sources()
    inputs = {
        "pilot": sha(RAW / "pilot.json"),
        "protocol": PROTOCOL,
        "design": DESIGN,
        "sha256_relative_to_code": sources_before,
        "pilot_files": pilot["inputs"],
        "rights": RIGHTS,
    }
    # All dates and both arms pass the family bound before any archive fixed-rule result.
    prepared = []
    for day in DAYS:
        stop()
        prepared.append(prepare(day))
    require(sum(len(x[2]["switched"][0]) for x in prepared) == 5674, "E241 total")
    after_bound = perf_counter()
    cases = []
    outputs = {}
    if not verify:
        REPORT.mkdir(exist_ok=True)

    def write(path, body):
        outputs[path.relative_to(HERE).as_posix()] = save(path, body, verify)

    write(RAW / "inputs.json", encode(inputs))
    orders = Counter()
    for entry in prepared:
        stop()
        row, journal = evaluate(*entry)
        for events in journal["events"].values():
            orders.update(e["order"] for e in events)
        cases.append(row)
        write(RAW / f"{row['day']}.json.gz", gzip.compress(encode(journal), compresslevel=5, mtime=0))
        print(row["day"], row["prefix"], row["arms"]["switched"]["modes"]["flags"]["first"]["tick"], flush=True)
    result = aggregate(cases)
    report = {
        "rights": RIGHTS,
        "totals": result,
        "certificate_orders": {str(k): v for k, v in sorted(orders.items())},
        "episodes": cases,
    }
    write(REPORT / "summary.json", encode(report))
    write(REPORT / "REPORT.md", render(report))
    require(sources() == sources_before, "input drift")
    path = RAW / "manifest.json"
    metrics = (
        read(path)["timings"]
        if verify or path.exists()
        else {
            "pilot_s": pilot["seconds"],
            "pilot_and_bound_s": after_bound - start,
            "fixed_and_report_s": perf_counter() - after_bound,
        }
    )
    digest = save(path, encode({"inputs": inputs, "outputs_sha256": outputs, "timings": metrics}), verify)
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    require(size < 40_000_000, "storage limit")
    print(
        json.dumps(
            {
                "totals": result,
                "verify": verify,
                "timings": metrics,
                "this_run_s": perf_counter() - start,
                "bytes": size,
                "manifest_sha256": digest,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--verify", action="store_true", help="Recompute all journals and reports in memory, without writing"
    )
    main(cli.parse_args().verify)
