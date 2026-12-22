"""Necessary conditions for individual prefixes. Neither diagnostic is a streaming p-value."""

from collections import deque
from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal
from fractions import Fraction as F
from math import prod

QUOTA = F(1, 2000)
TARGET = 2000
BASE = 64
MAX_LEVEL = 24
MAX_NODES = 4096
PREC = 48


@dataclass(frozen=True)
class Mass:
    value: F
    b: F | None
    k: int


def atom_mass(x, total):
    """x_i = d_i + Z_i in MW, total = sum d_i. Saturated x_i=b belongs to the lower block."""
    x = tuple(x)
    if total < 0 or any(y < 0 for y in x) or sum(x) > 2 * total:
        raise ValueError("invalid prefix")
    if sum(x) <= total:
        return Mass(F(1), None, 0)
    order = sorted(x)
    budget = total
    for i, y in enumerate(order):
        k = len(order) - i
        if k * y > budget:
            b = F(budget, k)
            return Mass(b**k / prod(order[i:]), b, k)
        budget -= y
    raise ArithmeticError("missing positive cutoff")


def _divide(x, ctx):
    return ctx.divide(Decimal(x.numerator), Decimal(x.denominator))


def _exp(x, ctx, upper):
    # exp is correctly rounded to nearest even. Move out one ulp AFTER directing
    # the rational input outwards. All arguments here have magnitude <= 3*n+1.
    y = ctx.exp(_divide(x, ctx))
    return ctx.next_plus(y) if upper else ctx.next_minus(y)


def node(terms, v, lam, down, up):
    """Enclose W(lam) at a rational node. terms are integer (Z, d²) with d>0."""
    a, b = lam.as_integer_ratio()
    if not a:
        return Decimal(1), Decimal(1)
    c, j, k = 3 * b * b, 3 * a * b, a * a
    num = prod(c + j * z + k * d2 for z, d2 in terms)
    den = c ** len(terms)
    # No cancellation in the integer product. Keep the ratio unreduced.
    arg = F(-k * v, c)
    lo = down.multiply(down.divide(Decimal(num), Decimal(den)), _exp(arg, down, False))
    hi = up.multiply(up.divide(Decimal(num), Decimal(den)), _exp(arg, up, True))
    if not 0 < lo <= hi or not hi.is_finite():
        raise ArithmeticError("invalid node limits")
    return lo, hi


def cover(terms, total, v, *, max_nodes=MAX_NODES, max_level=MAX_LEVEL):
    """Cover [0,3D/V] in dyadic cells. The remaining half-line has W <= 1.

    A pair [level,i] designates endpoints i and i+1, in steps 3D/(64*2**level*V).
    Store only split cells: the complete leaf partition follows from the 64 roots.
    """
    down = Context(prec=PREC, rounding=ROUND_FLOOR)
    up = Context(prec=PREC, rounding=ROUND_CEILING)
    step = F(3 * total, BASE * v)
    margins = {}
    splits = []
    waiting = []
    maximum = Decimal(1)
    cells = deque()
    endpoints = []
    nodes = 0

    def evaluate(level, i):
        nonlocal nodes
        nodes += 1
        lam = step * F(i, 1 << level)
        lo, hi = node(terms, v, lam, down, up)
        if lo >= TARGET:
            return hi, {
                "status": "witness",
                "nodes": nodes,
                "level": level,
                "index": i,
                "lambda_per_mw": str(lam),
                "W_lo": str(lo),
                "W_hi": str(hi),
            }
        return hi, None

    for i in range(BASE + 1):
        hi, hit = evaluate(0, i)
        if hit:
            return hit
        endpoints.append(hi)
    for i in range(BASE):
        cells.append((0, i, endpoints[i], endpoints[i + 1]))
    while cells:
        level, i, left, right = cells.popleft()
        if level not in margins:
            margins[level] = _exp(v * (step / (1 << level)) ** 2 / 8, up, True)
        bound = up.multiply(max(left, right), margins[level])
        if bound < TARGET:
            maximum = max(maximum, bound)
        elif level >= max_level or nodes >= max_nodes:
            waiting.append([level, i, str(bound)])
        else:
            splits.append([level, i])
            middle, hit = evaluate(level + 1, 2 * i + 1)
            if hit:
                return hit
            cells.extend(((level + 1, 2 * i, left, middle), (level + 1, 2 * i + 1, middle, right)))
    return {
        "status": "unresolved" if waiting else "covered",
        "nodes": nodes,
        "splits": splits,
        "open": waiting,
        "closed_upper": str(maximum),
    }


def diagnose(pairs):
    """Use every signed increment from tick one. Zero d means an exact unit factor."""
    pairs = tuple(pairs)
    if any(type(z) is not int or type(d) is not int or abs(z) > d for z, d in pairs):
        raise ValueError("expected integer MW and |Z| <= d")
    total = sum(d for z, d in pairs)
    s = sum(z for z, d in pairs)
    terms = [(z, d * d) for z, d in pairs if d]
    v = sum(d2 for _, d2 in terms)
    mass = atom_mass([z + d for z, d in pairs], total)
    possible = mass.value <= QUOTA
    if s <= 0:
        u = {"status": "unit", "nodes": 0}
    elif not possible:
        u = {"status": "by_L", "nodes": 0}
    else:
        u = cover(terms, total, v)
    if u["status"] == "witness" and mass.value * F(u["W_lo"]) > 1:
        raise ArithmeticError("L * W > 1")
    return {
        "S": s,
        "D": total,
        "V": v,
        "n": len(terms),
        "L": str(mass.value),
        "k": mass.k,
        "b": str(mass.b) if mass.b is not None else None,
        "L_possible": possible,
        "U": u,
        "U_possible": u["status"] in ("witness", "unresolved"),
    }
