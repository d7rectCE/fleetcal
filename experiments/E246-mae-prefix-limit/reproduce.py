"""E246 offline prefix certificates. Run normally or compare every byte with --verify."""

import argparse
import json
from collections import Counter
from datetime import timedelta
from fractions import Fraction as F
from hashlib import sha256
from time import perf_counter

from prefix_bounds import BASE, MAX_LEVEL, MAX_NODES, PREC, QUOTA, TARGET, diagnose
from prefix_pilot import run_pilot
from prefix_record import CODE, HERE, RIGHTS, THEORY, check, encode, night_guard, save, seal, stop
from prefix_report import render
from prefix_source import DAYS, MODES, RULES, C, H, T, audit, dt, inputs

SCRIPTS = (
    "prefix_bounds",
    "prefix_pilot",
    "prefix_record",
    "prefix_report",
    "prefix_source",
    "reproduce",
    "test_prefix_bounds",
)


def clock(t, rows, base):
    if t is None:
        return None
    r = rows[t - 1]
    result = {"tick": t, "reveal": r["reveal"], "published": r["Y"]["published"]}
    for kind in ("published", "reveal"):
        gap = dt(result[kind]) - base
        result[kind + "_hours"] = str(F(gap // timedelta(microseconds=1), 3_600_000_000))
        result[kind + "_by_96h"] = gap <= timedelta(hours=96)
    return result


def summarize_mode(prefixes, data, mode, growth, rows, base):
    allowed = [x for x in prefixes if mode == "standalone" or x["flags"]]
    result = {"eligible": len(allowed)}
    for label in ("L", "U"):
        possible = [r for r in allowed if r[label + "_possible"]]
        result[label] = {
            "count": len(possible),
            "first": clock(possible[0]["tick"], rows, base) if possible else None,
            "contributes": bool(possible) and growth,
        }
    statuses = Counter(x["U"]["status"] for x in allowed)
    result["U"]["witnesses"] = statuses["witness"]
    result["U"]["unresolved"] = statuses["unresolved"]
    result["U"]["excluded"] = len(allowed) - result["U"]["count"]
    check(result["U"]["count"] == statuses["witness"] + statuses["unresolved"], "unresolved handling")
    first = data["switched"]["full"][mode]["first"]
    original = data["current"]["full"][mode]["first"]
    success = bool(growth and first is not None and C <= first <= T and (original is None or original > T))
    result["registered"] = {
        "success": success,
        "current": clock(original, rows, base),
        "switched": clock(first, rows, base),
        "crossings": sum(p["full"] for p in allowed),
    }
    check(result["registered"]["crossings"] == data["switched"]["full"][mode]["window"], "crossings in window")
    check(success <= result["U"]["contributes"] <= result["L"]["contributes"], "contradictory upper")
    return result


def evaluate(archive, reference, guard):
    day = reference["day"]
    trace, base, pairs, audits, losses, growth = audit(day, archive, reference)
    rows = trace["rows"]
    prefixes = []
    for t in range(C, T + 1):
        guard()
        event = trace["paths"]["switched"]["events"][t - 1]
        cert = diagnose(pairs[:t])
        u = cert["U"]
        check(cert["n"] == event["nonzero"] and cert["S"] == int(event["sum_Z"]), "prefix")
        check(cert["U_possible"] <= cert["L_possible"], "U not nested in L")
        check(not any(event["crossing"].values()) or cert["U_possible"], "lost crossing")
        check(u["nodes"] <= MAX_NODES, "node budget")
        lo = F(event["E"][0])
        check(lo * F(cert["L"]) <= 1, "contradicts mixture lower")
        if u["status"] == "covered":
            check(lo <= F(u["closed_upper"]) < TARGET and not u["open"], "coverage")
        if u["status"] == "witness":
            check(F(u["W_lo"]) >= TARGET and F(cert["L"]) <= QUOTA, "witness")
        prefixes.append({"day": day, "tick": t, "flags": event["flags"], "full": event["crossing"]["full"], **cert})
    modes = {m: summarize_mode(prefixes, audits, m, growth, rows, base) for m in MODES}
    for mode, a in modes.items():
        check(
            a["registered"]["success"] == (reference["policies"]["full_" + mode]["reason"] == "success"), "E245 verdict"
        )
    result = {
        "day": day,
        "growth": growth,
        "sum_mw_window": losses,
        "anchor": rows[C - 1]["start"],
        "available": len(prefixes),
        "modes": modes,
        "E245_audit": audits,
    }
    return result, prefixes


def totals(episodes, proofs, prior):
    check(
        len(proofs) == len(DAYS) * (T - C + 1) and sum(x["growth"] for x in episodes) == prior["growth"], "population"
    )
    check(prior["available"] == len(DAYS) and prior["unresolved"] == 0, "source coverage")
    for rule in RULES:
        for mode in MODES:
            success = [
                x["day"]
                for x in episodes
                if x["growth"]
                and C <= (x["E245_audit"]["switched"][rule][mode]["first"] or 0) <= T
                and (x["E245_audit"]["current"][rule][mode]["first"] or H + 1) > T
            ]
            check(success == prior["policies"][rule + "_" + mode]["success_dates"], "registered success list")
    by_mode = {}
    for mode in MODES:
        groups = [x["modes"][mode] for x in episodes]
        result = {"eligible": sum(g["eligible"] for g in groups)}
        for label in ("L", "U"):
            days = [x["day"] for x in episodes if x["modes"][mode][label]["contributes"]]
            result[label] = {"upper": len(days), "dates": days, "prefixes": sum(g[label]["count"] for g in groups)}
        for key in ("witnesses", "unresolved", "excluded"):
            result["U"][key] = sum(g["U"][key] for g in groups)
        result["registered"] = {
            "success": sum(g["registered"]["success"] for g in groups),
            "success_revealed_by_96h": sum(
                g["registered"]["success"] and g["registered"]["switched"]["reveal_by_96h"] for g in groups
            ),
            "crossings": sum(g["registered"]["crossings"] for g in groups),
        }
        check(
            result["registered"]["success_revealed_by_96h"] == prior["policies"]["full_" + mode]["success_reveal_96h"],
            "buffer timing",
        )
        by_mode[mode] = result
    return {
        "episodes": len(episodes),
        "growth": prior["growth"],
        "prefixes": len(proofs),
        "checked_E245_events": 2 * H * len(episodes),
        "checked_first_slots": 2 * len(RULES) * len(MODES) * len(episodes),
        "modes": by_mode,
        "primary_below_four": by_mode["flags"]["U"]["upper"] < 4,
        "L_below_four": by_mode["flags"]["L"]["upper"] < 4,
        "U_status": dict(Counter(p["U"]["status"] for p in proofs)),
        "nodes": sum(p["U"]["nodes"] for p in proofs),
        "max_nodes": max(p["U"]["nodes"] for p in proofs),
        "unresolved": [[p["day"], p["tick"]] for p in proofs if p["U"]["status"] == "unresolved"],
    }


def calculate(verify):
    guard = stop if verify else night_guard
    guard()
    outputs = {"results/protocol.md": seal(verify), "results/pilot.json": run_pilot(verify)}
    pins, documents, references, prior = inputs()
    pins["docs/research/mae-prefix-limit.md"] = THEORY
    for name in SCRIPTS:
        path = HERE / (name + ".py")
        pins[path.relative_to(CODE).as_posix()] = sha256(path.read_bytes()).hexdigest()
    episodes, proofs = [], []
    for ref in references:
        guard()
        episode, prefixes = evaluate(documents[ref["day"]], ref, guard)
        episodes.append(episode)
        proofs.extend(prefixes)
    counts = totals(episodes, proofs, prior)
    summary = {
        "rights": RIGHTS,
        "days": DAYS,
        "H": H,
        "window": [C, T],
        "K": 100,
        "alpha": "1/20",
        "q": str(QUOTA),
        "goal": 4,
        "threshold": TARGET,
        "primary": "U with current OR",
        "certificate": {
            "MW_units": True,
            "decimal_precision": PREC,
            "base": BASE,
            "max_level": MAX_LEVEL,
            "max_nodes": MAX_NODES,
            "grid": "lambda = 3D/V * index/(64*2^level), left index for each split cell",
            "unit": "S<=0",
            "by_L": "U<=1/L<2000",
            "covered": "all upper bounds strictly below 2000",
            "witness": "certified lower bound at one rational node >=2000",
            "unresolved": "possible (conservative upper count)",
        },
        "deviations": [],
        "totals": counts,
        "episodes": episodes,
    }
    proof_bytes = b"".join((json.dumps(p, sort_keys=True, separators=(",", ":")) + "\n").encode() for p in proofs)
    products = {
        "results/prefixes.jsonl": proof_bytes,
        "report/summary.json": encode(summary),
        "report/REPORT.md": render(summary).encode(),
    }
    guard()
    for path, digest in pins.items():
        check(sha256((CODE / path).read_bytes()).hexdigest() == digest, "changed input: " + path)
    for name, body in products.items():
        outputs[name] = save(name, body, verify)
    manifest = {"rights": RIGHTS, "inputs_relative_to_code": pins, "outputs_relative_to_experiment": outputs}
    digest = save("results/manifest.json", encode(manifest), verify)
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    check(size < 30_000_000, "size limit")
    return {"verify": verify, "manifest": digest, "bytes": size, "totals": counts}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="Recompute and compare all files without writing")
    mode.add_argument(
        "--pilot", action="store_true", help="Only pin the protocol and execute the three technical groups"
    )
    args = cli.parse_args()
    start = perf_counter()
    if args.pilot:
        night_guard()
        out = {"protocol": seal(False), "pilot": run_pilot(False)}
    else:
        out = calculate(args.verify)
    print(json.dumps({**out, "seconds": round(perf_counter() - start, 4)}))
