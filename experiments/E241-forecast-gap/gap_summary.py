"""Fixed E241 windows, first decisions and paired denominators."""

from collections import Counter
from datetime import timedelta
from decimal import ROUND_CEILING, Context, Decimal
from fractions import Fraction as F

from gap_grid import DETECTORS, C, H, T, check, utc
from gap_path import ARMS, MODES, SCORES, firsts, hit, version
from schedule import RIGHTS


def parse_p(text):
    n, _, d = text.partition("/")
    return F(int(Decimal(n)), int(Decimal(d or "1")))


def short(p):
    return str(Context(prec=12, rounding=ROUND_CEILING).divide(Decimal(p.numerator), Decimal(p.denominator)))


def phase(rows, log, arm, control, start, end):
    selected = rows[start - 1 : end]
    events = log[start - 1 : end]
    n = len(selected)
    result = {"start": start, "end": end, "n": n, "complete": n == end - start + 1}
    if not n:
        return result
    publications = values = 0
    losses_a = losses_b = d_sum = F()
    bad_a = bad_b = 0
    raw = Counter()
    for r, e in zip(selected, events, strict=True):
        a, b = r[version(r["tick"], arm)], r[control]
        publications += a["published"] != b["published"]
        values += F(a["mw"]) != F(b["mw"])
        y = F(r["Y"]["mw"])
        losses_a += abs(F(a["mw"]) - y)
        losses_b += abs(F(b["mw"]) - y)
        bad_a += a["bit"]
        bad_b += b["bit"]
        d_sum += F(e["D"])
        raw.update(e["flags"])
    diff = losses_a - losses_b
    check(sum(F(e["Z"]) for e in events) == diff and sum(e["D_bin"] for e in events) == bad_a - bad_b, "phase totals")
    sign_d = (d_sum > 0) - (d_sum < 0)
    sign_z = (diff > 0) - (diff < 0)
    result.update(
        {
            "different_versions": publications,
            "different_values": values,
            "MAE_A": float(losses_a / n),
            "MAE_control": float(losses_b / n),
            "sum_loss_A": str(losses_a),
            "sum_loss_control": str(losses_b),
            "miss_A": bad_a,
            "miss_control": bad_b,
            "mean_D": float(d_sum / n),
            "mean_Z": float(diff / n),
            "mean_binary": (bad_a - bad_b) / n,
            "sign_D": sign_d,
            "sign_Z": sign_z,
            "different_signs": sign_z != sign_d,
            "opposite_signs": sign_z * sign_d < 0,
            "or_ticks": sum(bool(e["flags"]) for e in events),
            "flags": {k: raw[k] for k in DETECTORS},
        }
    )
    for s in SCORES:
        ps = [parse_p(e["p_" + s]) for e in events]
        minimum = min(ps)
        result[s] = {
            "min_diagnostic": short(minimum),
            "min_tick": start + ps.index(minimum),
            "crossings": sum(hit(e["p_" + s]) for e in events),
            "flagged_crossings": sum(hit(e["p_" + s]) and bool(e["flags"]) for e in events),
        }
    return result


def timing(t, rows, a):
    if t is None:
        return {"tick": None, "status": "none" if len(rows) == H else "incomplete"}
    r = rows[t - 1]
    published = utc(r["Y"]["published"])
    revealed = utc(r["reveal"])
    return {
        "tick": t,
        "status": "early" if t < C else "timely" if t <= T else "late",
        "publication": r["Y"]["published"],
        "reveal": r["reveal"],
        "publication_h": (published - a).total_seconds() / 3600,
        "reveal_h": (revealed - a).total_seconds() / 3600,
        "calendar_timely": C <= t <= T and revealed <= a + timedelta(hours=96),
    }


def describe(rows, arm, control, run, a):
    log = run["events"]
    check(len(rows) == len(log), "event count")
    result = {
        "windows": {
            name: phase(rows, log, arm, control, start, end)
            for name, start, end in (("pre", 1, C - 1), ("post", C, T), ("late", T + 1, H), ("all", 1, H))
        },
        "cli_sha256": run["cli_sha256"],
    }
    for s in SCORES:
        times = firsts(log, s)
        check(times == run["first"][s], "journal firsts")
        result[s] = {
            "first": {k: timing(t, rows, a) for k, t in times.items()},
            **{f"p_{t}": short(parse_p(log[t - 1]["p_" + s])) if len(log) >= t else None for t in (C - 1, T)},
        }
    return result


def conditions(arms):
    cur, sw = (arms[k]["windows"]["post"] for k in ARMS)
    if not cur["complete"] or not sw["complete"]:
        return None
    check(cur["sum_loss_control"] == sw["sum_loss_control"], "control changed")
    above_n = F(sw["sum_loss_A"]) > F(cur["sum_loss_A"])
    above_control = F(sw["sum_loss_A"]) > F(sw["sum_loss_control"])
    positive = sw["sign_D"] > 0
    return {
        "mae_F_gt_N": above_n,
        "mae_F_gt_control": above_control,
        "positive_D": positive,
        "positive_binary": sw["miss_A"] > sw["miss_control"],
        "direction": above_n and above_control and positive,
        "different_signs": sw["different_signs"],
        "opposite_signs": sw["opposite_signs"],
        "flag_in_window": sw["or_ticks"] > 0,
    }


def paired(arms, s, mode, terms):
    if terms is None:
        return None
    cur, sw = (arms[k][s]["first"][mode] for k in ARMS)
    early = sw["status"] == "early"
    timely = sw["status"] == "timely"
    unchanged = cur["tick"] is None or cur["tick"] > T
    window = arms["switched"]["windows"]["post"][s]
    crossed = window["crossings"] > 0
    confirmed = window["flagged_crossings"] > 0
    calendar = bool(sw.get("calendar_timely"))
    both = timely and unchanged
    success = both and terms["direction"]
    reason = next(
        k
        for k, v in (
            ("mae", not (terms["mae_F_gt_N"] and terms["mae_F_gt_control"])),
            ("D", not terms["positive_D"]),
            ("early", early),
            ("current_by_T", not unchanged),
            ("no_crossing", not crossed),
            ("no_current_flag", mode == "flags" and not confirmed),
            ("success", True),
        )
        if v
    )
    check(success == (reason == "success"), "exclusive losses")
    return {
        "switched_early": early,
        "current_early": cur["status"] == "early",
        "switched_timely": timely,
        "current_by_T": not unchanged,
        "no_current_by_T": unchanged,
        "paired_timing": both,
        "window_crossing": crossed,
        "window_flagged_crossing": confirmed,
        "crossing_without_flag_match": crossed and not confirmed,
        "switched_calendar_timely": calendar,
        "success_calendar": success and calendar,
        "success": success,
        "reason": reason,
    }


def compare(rows, coverage, runs, control):
    a = utc(coverage["anchor"])
    arms = {arm: describe(rows, arm, control, runs[arm], a) for arm in ARMS}
    check(runs["current"]["events"][: C - 1] == runs["switched"]["events"][: C - 1], "unequal prechange prefix")
    if control == "N":
        check(
            all(r["D"] == "0" and r["p_gap"] == r["p_binary"] == "1" for r in runs["current"]["events"]),
            "identical control",
        )
    terms = conditions(arms)
    scores = {s: {m: paired(arms, s, m, terms) for m in MODES} for s in SCORES}
    return {"arms": arms, "conditions": terms, "scores": scores}


def outcome(available, success):
    check(0 <= success <= available <= 8, "denominator")
    return "insufficient_coverage" if available < 6 else "met" if success >= 4 else "not_met"


def aggregate(cases):
    check(len(cases) == 8, "all eight required")
    good = [x for x in cases if x["conditions"] is not None]
    counts = Counter()
    for x in good:
        counts.update(x["conditions"])
    metrics = {}
    for s in SCORES:
        metrics[s] = {}
        for m in MODES:
            total = Counter()
            reasons = Counter({"incomplete": 8 - len(good)})
            for case in good:
                values = case["scores"][s][m]
                total.update({k: v for k, v in values.items() if k != "reason"})
                reasons[values["reason"]] += 1
            timing_counts = {}
            for arm in ARMS:
                bins = Counter(c["arms"][arm][s]["first"][m]["status"] for c in cases)
                timing_counts[arm] = {k: bins[k] for k in ("early", "timely", "late", "none", "incomplete")}
            metrics[s][m] = {"counts": dict(total), "losses": dict(reasons), "all_first": timing_counts}
    return {
        "available": len(good),
        "complete": sum(c["coverage"]["prefix"] == H for c in cases),
        "denominator": 8,
        "conditions": dict(counts),
        "scores": metrics,
        "episodes": cases,
    }


def summary(groups):
    new = groups["new_B"]
    yes = new["scores"]["gap"]["flags"]["counts"].get("success", 0)
    return {
        "rights": RIGHTS,
        "primary": {
            "available": new["available"],
            "success": yes,
            "denominator": 8,
            "verdict": outcome(new["available"], yes),
        },
        "secondary_rule": "Keep the same MAE and normalized D direction gates when comparing decision times, including binary. Binary sign is also given separately.",
        "groups": groups,
    }
