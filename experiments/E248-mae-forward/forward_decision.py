"""Frozen primary endpoint and separate unfiltered timing diagnostic."""

from collections import Counter
from datetime import timedelta
from fractions import Fraction as F

from forward_grid import C, H, T
from forward_rule import ARMS
from schedule import check, iso, utc

MODES = ("flags", "standalone")
REASONS = (
    "unavailable",
    "unresolved",
    "no_growth",
    "early",
    "current_by_T",
    "no_crossing",
    "no_matching_flag",
    "success",
)


def seconds(d):
    return d // timedelta(seconds=1) if not d.microseconds else d.total_seconds()


def clock(t, rows, events, base):
    if t is None or t == "unresolved":
        state = "unresolved" if t else ("none" if len(events) == H else "incomplete")
        return {"tick": None, "status": state}
    row, e = rows[t - 1], events[t - 1]
    pub, rev = utc(row["Y"]["published"]), utc(row["reveal"])
    latest = max(utc(x["Y"]["published"]) for x in rows[:t])
    deadline = base + timedelta(hours=96)
    check(rev >= latest >= pub and e["tick"] == t and e["crossing"], "clock")
    return {
        "tick": t,
        "status": "early" if t < C else "timely" if t <= T else "late",
        "offset_ticks": t - C,
        "published": row["Y"]["published"],
        "reveal": row["reveal"],
        "latest_publication": iso(latest),
        "publication_s": seconds(pub - base),
        "reveal_s": seconds(rev - base),
        "latest_publication_s": seconds(latest - base),
        "publication_by_96h": pub <= deadline,
        "reveal_by_96h": rev <= deadline,
        "all_published_by_96h": latest <= deadline,
        "flags": e["flags"],
        "p_upper": e["p_upper"],
        "W": e["W"],
    }


def arm_stats(path, rows, base):
    events = path["events"]
    slots = {}
    for mode in MODES:
        offered = [e for e in events if mode == "standalone" or e["flags"]]
        first = next((x for x in offered if x["crossing"] is not False), None)
        t = (first["tick"] if first["crossing"] else "unresolved") if first else None
        check(t == path["first"][mode], "first release")
        check([x["tick"] for x in events if mode in x["issued"]] == ([t] if type(t) is int else []), "duplicate")
        slots[mode] = clock(t, rows, events, base)
    window = events[C - 1 : T]
    hits = [e for e in window if e["crossing"]]
    return {
        "first": slots,
        "prefix": len(events),
        "window_crossings": len(hits),
        "window_flagged": sum(bool(e["flags"]) for e in hits),
        "window_flags": sum(bool(e["flags"]) for e in window),
        "first_window_crossing": hits[0]["tick"] if hits else None,
        "flag_ticks": sum(bool(e["flags"]) for e in events),
        "sources": dict(sorted(Counter(k for e in events for k in e["flags"]).items())),
        "unresolved": [x["tick"] for x in events if x["crossing"] is None],
        "sum_Z_to_T": events[T - 1]["sum_Z"] if len(events) >= T else None,
        "last_p": events[-1]["p_upper"] if events else None,
    }


def decision(eligible, growth, arms):
    switched = arms["switched"]
    a = switched["first"]["flags"]
    b = arms["current"]["first"]["flags"]
    original = b["tick"] is not None and b["tick"] <= T
    pending = any(e["status"] == "unresolved" for e in (a, b))
    timely = a["status"] == "timely"
    reason = next(
        k
        for k, blocked in zip(
            REASONS,
            (
                not eligible,
                pending,
                not growth,
                a["status"] == "early",
                original,
                not switched["window_crossings"],
                not switched["window_flagged"],
                True,
            ),
            strict=True,
        )
        if blocked
    )
    success = bool(eligible and not pending and growth and timely and not original)
    check(success == (reason == "success"), "success definition")
    return {
        "reason": reason,
        "success": success,
        "current_by_T": original,
        "early": a["status"] == "early",
        "late": a["status"] == "late",
        "timely": timely,
        "penalty_ticks": a["tick"] - C if eligible and timely else 192,
        "timely_publication": timely and a["publication_by_96h"],
        "timely_buffered": timely and a["reveal_by_96h"],
        "timely_all_published": timely and a["all_published_by_96h"],
    }


def episode(journal):
    cov = journal["coverage"]
    available = cov["prefix"] >= T
    rows = journal["rows"][: cov["prefix"]]
    base = utc(cov["anchor"])
    arms = {arm: arm_stats(journal["paths"][arm], rows, base) for arm in ARMS}
    growth = losses = None
    if available:
        totals = {k: sum(abs(F(r[k]["mw"]) - F(r["Y"]["mw"])) for r in rows[C - 1 : T]) for k in "FNB"}
        growth = totals["F"] > max(totals["N"], totals["B"])
        losses = {
            "sum_mw": {k: str(v) for k, v in totals.items()},
            "mae_mw": {k: str(v / 192) for k, v in totals.items()},
            "F_above_N": totals["F"] > totals["N"],
            "F_above_B": totals["F"] > totals["B"],
        }
        for arm, key in zip(ARMS, ("N", "F"), strict=True):
            log = journal["paths"][arm]["events"]
            check(sum(F(e["Z"]) for e in log[C - 1 : T]) == totals[key] - totals["B"], "window sums")
    return {
        "day": journal["day"],
        "coverage": cov,
        "available": available,
        "growth": growth,
        "losses": losses,
        "arms": arms,
        "primary": decision(available, growth, arms),
    }


def summarize(cases):
    check(len(cases) == 8, "all eight days")
    n = sum(e["available"] for e in cases)
    successes = [e["day"] for e in cases if e["primary"]["success"]]
    primary = [e["primary"] for e in cases]
    reasons = {key: sum(e["reason"] == key for e in primary) for key in REASONS}
    check(sum(reasons.values()) == 8 and reasons["success"] == len(successes), "reason partition")
    verdict = "inconclusive" if n < 6 or reasons["unresolved"] else "pass" if len(successes) >= 4 else "fail"
    return {
        "verdict": verdict,
        "episodes": 8,
        "available": n,
        "growth": sum(e["growth"] is True for e in cases),
        "successes": len(successes),
        "success_dates": successes,
        "reasons": reasons,
        "prefix_per_branch": sum(e["coverage"]["prefix"] for e in cases),
        "grid_valid": sum(e["coverage"]["valid"] for e in cases),
        "unresolved_ticks": sum(len(e["arms"][arm]["unresolved"]) for e in cases for arm in ARMS),
        "status_by_arm": {
            arm: dict(Counter(e["arms"][arm]["first"]["flags"]["status"] for e in cases)) for arm in ARMS
        },
        "unchanged_any": sum(e["arms"]["current"]["first"]["flags"]["tick"] is not None for e in cases),
        "penalty_sum": sum(e["penalty_ticks"] for e in primary),
        "penalty_mean": str(F(sum(e["penalty_ticks"] for e in primary), 8)),
        "counts": {
            k: sum(e[k] for e in primary)
            for k in (
                "early",
                "late",
                "current_by_T",
                "timely",
                "timely_publication",
                "timely_buffered",
                "timely_all_published",
            )
        },
        "success_publication_96h": sum(e["success"] and e["timely_publication"] for e in primary),
        "success_reveal_96h": sum(e["success"] and e["timely_buffered"] for e in primary),
    }
