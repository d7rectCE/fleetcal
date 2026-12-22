"""Event clocks, disjoint first-failure attribution and descriptive contrasts."""

import gzip
import json
from collections import Counter
from datetime import timedelta
from fractions import Fraction as F

from factor_cases import journal
from factor_grid import DAYS, PREVIOUS, C, H, T, anchor, stop
from factor_path import ARMS, MODES, RULES, firsts
from schedule import RIGHTS, check, iso, utc

PRIMARY = "full_flags"
REASONS = ("unavailable", "no_growth", "early", "current_by_T", "no_crossing", "no_matching_flag", "success")
LABELS = dict(
    zip(
        REASONS,
        ("нет покрытия", "нет роста", "раннее", "также N", "нет пересечения", "нет флага на пересечении", "успех"),
        strict=True,
    )
)


def seconds(t):
    return t // timedelta(seconds=1) if t.microseconds == 0 else t.total_seconds()


def clock(t, rows, log, base, rule):
    if t is None:
        return {"tick": None, "status": "none" if len(log) == H else "incomplete"}
    r, e = rows[t - 1], log[t - 1]
    published = utc(r["Y"]["published"])
    latest = max(utc(x["Y"]["published"]) for x in rows[:t])
    reveal = utc(r["reveal"])
    end = base + timedelta(hours=96)
    check(reveal >= latest >= published and e["tick"] == t and e["crossing"][rule], "time ordering")
    return {
        "tick": t,
        "status": "early" if t < C else "timely" if t <= T else "late",
        "start": r["start"],
        "end": r["end"],
        "offset_ticks": t - C,
        "published": r["Y"]["published"],
        "latest_publication": iso(latest),
        "reveal": r["reveal"],
        "flags": e["flags"],
        "p_upper": e["p"][rule],
        "publication_s": seconds(published - base),
        "latest_publication_s": seconds(latest - base),
        "reveal_s": seconds(reveal - base),
        "publication_by_96h": published <= end,
        "all_published_by_96h": latest <= end,
        "reveal_by_96h": reveal <= end,
    }


def stats(arm, rows, path, base):
    log = path["events"]
    n = len(log)
    window = log[C - 1 : T]
    check(path["first"] == firsts(log), "slot state")
    result = {
        "ticks": n,
        "unresolved": [x["tick"] for x in log if x["unresolved"]],
        "precision_bits": dict(sorted(Counter(x["bits"] for x in log).items())),
        "nonzero_g": sum(F(x["g"]) > 0 for x in log),
        "sign_counts": dict(
            Counter("positive" if F(x["Z"]) > 0 else "negative" if F(x["Z"]) < 0 else "equal" for x in log)
        ),
        "sigma": next((x["tick"] for x in log if x["u"]), None),
        "u": log[-1]["u"] if log else None,
        "flag_ticks": sum(bool(x["flags"]) for x in log),
        "window_flags": sum(bool(x["flags"]) for x in window),
        "sources": dict(sorted(Counter(s for x in log for s in x["flags"]).items())),
        "p_at_T": log[T - 1]["p"] if n >= T else None,
        "sum_Z_to_T": log[T - 1]["sum_Z"] if n >= T else None,
        "sum_Z_window": str(sum(F(x["Z"]) for x in window)) if n >= T else None,
        "rules": {},
    }
    for rule in RULES:
        crossings = [x for x in window if x["crossing"][rule]]
        flagged = [x for x in crossings if x["flags"]]
        out = {
            "window_crossings": len(crossings),
            "window_flagged": len(flagged),
            "first_window": crossings[0]["tick"] if crossings else None,
            "first_window_flagged": flagged[0]["tick"] if flagged else None,
        }
        for mode in MODES:
            t = path["first"][rule][mode]
            check(
                t
                == next((x["tick"] for x in log if x["crossing"][rule] and (mode == "standalone" or x["flags"])), None),
                "first issue",
            )
            out[mode] = clock(t, rows, log, base, rule)
        result["rules"][rule] = out
    for mode in MODES:
        times = [result["rules"][rule][mode]["tick"] or H + 1 for rule in RULES]
        check(times == sorted(times, reverse=True), f"first ordering {arm}")
    return result


def verdict(available, growth, current, switched, mode):
    first = switched[mode]
    early = first["status"] == "early"
    same = current[mode]["tick"] is not None and current[mode]["tick"] <= T
    reached = switched["window_crossings"] > 0
    gate = switched["window_flagged"] > 0 if mode == "flags" else reached
    reason = next(
        s
        for s, failed in zip(
            REASONS, (not available, not growth, early, same, not reached, not gate, True), strict=True
        )
        if failed
    )
    timely = first["status"] == "timely"
    check((reason == "success") == bool(available and growth and timely and not same), "criterion")
    return {
        "reason": reason,
        "timely_first": timely,
        "early_first": early,
        "current_by_T": same,
        "observed_window": reached,
        "admitted_window": gate,
        "lost_first_slot": early and gate,
        "missed_OR": mode == "flags" and reached and not gate,
        "publication_96h": timely and first["publication_by_96h"],
        "all_published_96h": timely and first["all_published_by_96h"],
        "reveal_96h": timely and first["reveal_by_96h"],
        "penalty_ticks": first["tick"] - C if available and timely else 192,
    }


def episode(day):
    raw = json.loads(gzip.decompress(journal(day).read_bytes()))
    rows, paths, cov = raw["rows"], raw["paths"], raw["coverage"]
    available = cov["prefix"] >= T
    arms = {arm: stats(arm, rows, paths[arm], anchor(day)) for arm in ARMS}
    losses = growth = None
    if available:
        totals = {k: sum(abs(F(r[k]["mw"]) - F(r["Y"]["mw"])) for r in rows[C - 1 : T]) for k in ("F", "N", "B")}
        for arm, key in zip(ARMS, ("N", "F"), strict=True):
            check(F(arms[arm]["sum_Z_window"]) == totals[key] - totals["B"], "MAE contrast")
        growth = totals["F"] > max(totals["N"], totals["B"])
        losses = {
            "sum_mw": {k: str(v) for k, v in totals.items()},
            "mae_mw": {k: str(v / 192) for k, v in totals.items()},
            "F_above_N": totals["F"] > totals["N"],
            "F_above_B": totals["F"] > totals["B"],
        }
    policies = {
        f"{r}_{m}": verdict(available, growth, arms["current"]["rules"][r], arms["switched"]["rules"][r], m)
        for r in RULES
        for m in MODES
    }
    return {
        "day": str(day),
        "coverage": cov,
        "available": available,
        "growth": growth,
        "losses": losses,
        "arms": arms,
        "policies": policies,
    }


def policy(cases, rule, mode):
    name = f"{rule}_{mode}"
    days = [c["policies"][name] for c in cases]
    counts = {key: sum(x[key] for x in days) for key in days[0] if key not in ("reason", "penalty_ticks")}
    reasons = {key: sum(x["reason"] == key for x in days) for key in REASONS}
    check(sum(reasons.values()) == 8 and len(days) == 8, "reason partition")
    times = [x["penalty_ticks"] for x in days]
    clocks = [x["arms"]["switched"]["rules"][rule][mode] for x in cases]
    timely = [x for x in clocks if x["status"] == "timely"]
    return {
        "reasons": reasons,
        **counts,
        "success_dates": [c["day"] for c in cases if c["policies"][name]["reason"] == "success"],
        "first_status": dict(Counter(x["status"] for x in clocks)),
        "success_publication_96h": sum(x["publication_96h"] and x["reason"] == "success" for x in days),
        "success_reveal_96h": sum(x["reveal_96h"] and x["reason"] == "success" for x in days),
        "penalty": {"n": 8, "sum": sum(times), "mean": sum(times) / 8},
        "timely_only": {
            "n": len(timely),
            "sum": sum(x["offset_ticks"] for x in timely),
            "mean_fraction": str(F(sum(x["offset_ticks"] for x in timely), len(timely))) if timely else None,
        },
    }


def contrasts(cases):
    diffs = {}
    for left, right in (("E242", "cheap"), ("cheap", "full"), ("E242", "full")):
        for mode in MODES:
            a, b = (f"{rule}_{mode}" for rule in (left, right))
            key = "window_flagged" if mode == "flags" else "window_crossings"
            diffs[a + "->" + b] = {
                arm: sum(x["arms"][arm]["rules"][right][key] - x["arms"][arm]["rules"][left][key] for x in cases)
                for arm in ARMS
            }
    for rule in RULES:
        diffs[rule + "_standalone->" + rule + "_flags"] = {
            "removed_" + arm: sum(
                x["arms"][arm]["rules"][rule]["window_crossings"] - x["arms"][arm]["rules"][rule]["window_flagged"]
                for x in cases
            )
            for arm in ARMS
        }
    for name, entry in diffs.items():
        a, b = name.split("->")
        for label, sign in (("gains", 1), ("losses", -1)):
            entry[label] = [
                x["day"]
                for x in cases
                if (x["policies"][b]["reason"] == "success") - (x["policies"][a]["reason"] == "success") == sign
            ]
        for cls in ("admitted_window", "lost_first_slot", "current_by_T", "early_first", "timely_first"):
            entry["added_" + cls] = [x["day"] for x in cases if x["policies"][b][cls] and not x["policies"][a][cls]]
    return diffs


def summarize(kind):
    cases = []
    for day in DAYS if kind == "new" else PREVIOUS:
        stop()
        cases.append(episode(day))
    totals = {f"{r}_{m}": policy(cases, r, m) for r in RULES for m in MODES}
    eligible = sum(x["available"] for x in cases)
    successes = totals[PRIMARY]["reasons"]["success"]
    verdict = "retrospective"
    if kind == "new":
        verdict = "inconclusive" if eligible < 6 else "pass" if successes >= 4 else "fail"
    else:
        check(
            totals["E242_flags"]["reasons"]["success"] == 3 and sum(x["coverage"]["prefix"] for x in cases) == 5674,
            "E242 outcome",
        )
    stats = {
        "rights": RIGHTS,
        "kind": kind,
        "available": eligible,
        "growth": sum(x["growth"] is True for x in cases),
        "prefix_per_branch": sum(x["coverage"]["prefix"] for x in cases),
        "grid_valid": sum(x["coverage"]["valid"] for x in cases),
        "unresolved": sum(len(x["arms"][arm]["unresolved"]) for x in cases for arm in ARMS),
        "policies": totals,
        "contrasts": contrasts(cases),
        "verdict": verdict,
    }
    return stats, cases
