"""The fixed reciprocal-MW rule. No calendar, switch, deadline or scaling by the first gap."""

from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal
from fractions import Fraction as F

from forward_grid import stop
from gap_path import history, version
from schedule import check

RATE = F(8919247, 19976275456)
THRESHOLD = 2000
ARMS = ("current", "switched")


def quotient(x, ctx):
    return ctx.divide(Decimal(x.numerator), Decimal(x.denominator))


def enclose(base, penalty, direction, prec):
    ctx = Context(prec=prec, rounding=direction, Emax=99999999, Emin=-99999999)
    val = ctx.exp(quotient(-penalty, ctx))
    exp = ctx.next_minus(val) if direction == ROUND_FLOOR else ctx.next_plus(val)
    return ctx.multiply(quotient(base, ctx), exp)


def bracket(base, penalty, prec):
    return enclose(base, penalty, ROUND_FLOOR, prec), enclose(base, penalty, ROUND_CEILING, prec)


def classify(lo, hi):
    check(0 <= lo <= hi and hi.is_finite(), "invalid interval")
    if lo >= THRESHOLD:
        return True
    if hi < THRESHOLD:
        return False
    return None


def refine(terms):
    base = F(1)
    penalty = F()
    for b, x in terms:
        base *= b
        penalty += x
    for prec in (100, 200, 400, 800):
        lo, hi = bracket(base, penalty, prec)
        if classify(lo, hi) is not None:
            break
    return lo, hi, prec


def compare(stream):
    """Update on every triple; 'standalone' is only the first unfiltered crossing."""
    low = Context(prec=48, rounding=ROUND_FLOOR, Emax=99999999, Emin=-99999999)
    high = Context(prec=48, rounding=ROUND_CEILING, Emax=99999999, Emin=-99999999)
    lo = hi = Decimal(1)
    terms = []
    log = []
    total = v = F()
    first = {"flags": None, "standalone": None}
    for t, (a, b, y, flags) in enumerate(stream, 1):
        stop()
        check(all(isinstance(x, F) for x in (a, b, y)) and y > 0, "expected exact pair and positive fact")
        la, lb, g = abs(a - y), abs(b - y), abs(a - b)
        z = la - lb
        total += z
        v += g * g
        prec = 48
        if g:
            x = (RATE * g) ** 2 / 3
            base = 1 + RATE * z + x
            check(base >= F(1, 4), "negative factor")
            terms.append((base, x))
            a0, b0 = bracket(base, x, prec)
            lo = low.multiply(lo, a0)
            hi = high.multiply(hi, b0)
        if classify(lo, hi) is None:
            lo, hi, prec = refine(terms)
        crossing = classify(lo, hi)
        p = Decimal(1) if lo <= 1 else high.divide(Decimal(1), lo)
        issued = []
        for mode, prior in first.items():
            if prior is None and (mode == "standalone" or flags) and crossing is not False:
                first[mode] = t if crossing else "unresolved"
                if crossing:
                    issued.append(mode)
        log.append(
            {
                "tick": t,
                "flags": flags,
                "bit": int(50 * la > y),
                "loss_A": str(la),
                "loss_B": str(lb),
                "Z": str(z),
                "g": str(g),
                "sum_Z": str(total),
                "V": str(v),
                "W": [str(lo), str(hi)],
                "precision": prec,
                "p_upper": str(p),
                "crossing": crossing,
                "issued": issued,
            }
        )
    return {"events": log, "first": first}


def replay(rows, arm):
    labels = history(rows, arm)
    stream = (
        (F(r[version(i, arm)]["mw"]), F(r["B"]["mw"]), F(r["Y"]["mw"]), names)
        for i, (r, names) in enumerate(zip(rows, labels, strict=True), 1)
    )
    path = compare(stream)
    for r, e in zip(rows, path["events"], strict=True):
        check(r[version(e["tick"], arm)]["bit"] == e["bit"], "source bit")
    return path
