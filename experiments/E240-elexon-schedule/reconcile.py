"""Internal cross-checks using direct pointwise cutoffs and recorded rational values."""

from collections import defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from fractions import Fraction

from policies import ARMS, RULES
from schedule import check, iso, utc


def publication_check(day, rows, records):
    """Alternative join: test eligibility while reading, retain only the extremum for each field."""
    shift = timedelta(hours=int(day.month == 8))
    base = datetime.combine(day, datetime.min.time(), UTC) - shift - timedelta(days=18)
    step = timedelta(minutes=30)
    starts = {base + i * step: i for i in range(1440)}
    best = {}
    early = defaultdict(set)
    checked = 0
    for v in records:
        actual = v["dataset"] == "INDO"
        if not actual and v.get("boundary") != "N":
            continue
        t = utc(v["startTime"])
        if t not in starts:
            continue
        i = starts[t]
        p = utc(v["publishTime"])
        if actual and p < t + step:
            early[i].add(iso(p))
            continue
        labels = []
        if actual:
            labels.append("actual")
        else:
            if p + step <= t:
                labels.append("now")
            civil_start = base + (i // 48) * timedelta(days=1) + shift
            if p <= civil_start - timedelta(hours=11):
                labels.append("far")
        for label in labels:
            key = i, label
            prior = best.get(key)
            if prior is None or (p < prior[0] if actual else p > prior[0]):
                best[key] = (p, set())
            if best[key][0] == p:
                best[key][1].add((v.get("demand"), v.get("settlementDate"), v.get("settlementPeriod")))
    last = None
    delivered = True
    for i, r in enumerate(rows):
        check(r["i"] == i and r["start"] == iso(base + i * step) and r["end"] == iso(base + (i + 1) * step), "grid")
        check(set(r["early_INDO"]) == early[i], "excluded INDO")
        civil = (day + timedelta(days=i // 48 - 18)).isoformat()
        check((r["settlement_date"], r["period"]) == (civil, i % 48 + 1), "civil period")
        for name in ("now", "far", "actual"):
            expected = best.get((i, name))
            obs = r[name]
            if expected is None:
                check("error" in obs and "published" not in obs, "missing at cutoff")
            else:
                p, values = expected
                check(iso(p) == obs["published"], "wrong selected timestamp")
                if len(values) > 1:
                    check(obs.get("error") == name + "_ambiguous", "ambiguity")
                else:
                    val, d, k = next(iter(values))
                    if (d, k) != (civil, i % 48 + 1) or type(k) is not int:
                        check(obs.get("error") == name + "_settlement", "settlement")
                    elif (
                        type(val) not in (int, Decimal)
                        or not Decimal(val).is_finite()
                        or (name == "actual" and val <= 0)
                    ):
                        check(obs.get("error") == name + "_invalid_demand", "invalid demand")
                    else:
                        check(Fraction(obs["mw"]) == Fraction(val), "value")
            checked += 1
        if not r["errors"]:
            y = Fraction(r["actual"]["mw"])
            for arm in ARMS:
                x = Fraction(r["far" if i >= 864 and arm == "switched" else "now"]["mw"])
                check(r[arm] == int(abs(x / y - 1) > Fraction(1, 50)), "threshold")
        delivered = delivered and not r["errors"]
        if delivered:
            p = utc(r["actual"]["published"])
            last = max(last, p) if last else p
        check(r["available"] == (iso(last) if delivered else None), "delivery order")
    return checked


def below(text):
    """Compare arbitrary-sized positive integer strings without conversion through a float."""
    num, _, den = text.partition("/")
    a, b = int(Decimal(num)), int(Decimal(den or "1"))
    check(0 < a <= b, "invalid p-value")
    return 2000 * a <= b


def decision_check(result, rows):
    n = result["coverage"]["through_H"]
    observed = result["available"]
    check(observed == (n >= 336), "T availability")
    fixed = 0
    tests = 0
    for name in ARMS:
        arm = result["arms"][name]
        check(arm["received"] == n, "received ticks")
        if arm["missing_reference"]:
            check(arm["planned"] is None and arm["continuous"] is None and not n, "no reference")
            continue
        flags = dict(arm["flags"])
        check(len(arm["p_now"]) == n, "diagnostic count")
        crossings = [t for t, p in enumerate(arm["p_now"], 1) if below(p)]
        check(arm["crossings"] == crossings, "exact dynamic crossings")
        p = arm["planned"]["p_fixed"]
        check((p is not None) == observed and arm["continuous"]["p_fixed"] is None, "planned rank")
        if observed:
            fixed += 1
            pre = {r[name] for r in rows[:864]}
            post = {r[name] for r in rows[864:1056]}
            check(arm["D_star"] == (len(pre) == len(post) == 1 and pre != post), "D*")
            check(arm["planned_gate"] == sorted({v for t, f in flags.items() if 145 <= t <= 336 for v in f}), "gate")
        for source in RULES:
            ticks = {
                t
                for t in range(1, n + 1)
                if source == "standalone" or (bool(flags.get(t)) if source == "or" else source in flags.get(t, []))
            }
            if source != "standalone":
                check(sorted(ticks) == arm["raw_ticks"][source], "raw flags")
            target = 336 if observed and below(p) and ticks.intersection(range(145, 337)) else None
            first = min(ticks.intersection(crossings), default=None)
            for mode, t in (("continuous", first), ("planned", target)):
                row = arm[mode]["decisions"][source]
                check(
                    row["tick"] == t and row["available"] == (rows[719 + t]["available"] if t else None), "first issue"
                )
                check(row["timely"] == ((t is not None and 145 <= t <= 336) if observed else None), "first in window")
                tests += 1
    if observed:
        current, switched = (result["arms"][a]["planned"]["decisions"]["or"]["tick"] for a in ARMS)
        more = sum(r["switched"] - r["current"] for r in rows[864:1056]) > 0
        check(result["primary"]["success"] == (not current and bool(switched) and more), "primary conjunction")
    else:
        check(not result["primary"]["success"], "unavailable success")
    return {"rational_now": n * 2, "rational_fixed": fixed, "first_decisions": tests}
