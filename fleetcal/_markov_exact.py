"""Exact arithmetic for the binary Markov monitor. Only standard library dependencies."""

from fractions import Fraction
from math import comb, gcd, lcm, prod


def transitions(pair):
    up, stay = pair
    return 1 - up, up, 1 - stay, stay


def integer_rows(p, q):
    """Use one denominator for every edge of every candidate history."""
    left, right = transitions(p), transitions(q)
    base = lcm(*(x.denominator for x in (*left, *right)))
    return base, tuple(int(base * x) for x in left), tuple(int(base * x) for x in right)


def row_max(zeros, ones, delta):
    """Return numerator and denominator for the maximizing row envelope."""
    if not zeros or not ones or delta == 1:
        return 1, 1
    r, s = delta.numerator, delta.denominator
    # The interior solution gives factors (1+delta) times
    # the empirical proportions. Handle both clipped endpoints separately.
    if ones * s <= zeros * r:
        return r**ones, s**ones
    if zeros * s <= ones * r:
        return r**zeros, s**zeros
    z, u, d = zeros * (r + s), ones * (r + s), (zeros + ones) * s
    common = gcd(z, u, d)
    return (z // common) ** zeros * (u // common) ** ones, (d // common) ** (zeros + ones)


def p_now(rows, base_power, horizon, tick, a, c):
    """D/B, clipped only from above. B has denominator H * base_power."""
    ((z, zd), (u, ud)) = rows
    top = z * u * horizon * base_power
    bottom = zd * ud * (c + (horizon - tick) * a)
    return Fraction(1) if top >= bottom else Fraction(top, bottom)


def score_powers(p, q, length):
    """Precompute integer factors for likelihood-ratio comparisons at the one planned split."""
    denominator = lcm(*p)
    rows = []
    for old, new in zip(p, q, strict=True):
        factor = denominator // old * new
        powers = [1]
        for _ in range(length):
            powers.append(powers[-1] * factor)
        rows.append(tuple(powers))
    return tuple(rows)


def _ways(loops, runs):
    return comb(loops + runs - 1, runs - 1) if runs else int(loops == 0)


def fixed_rank(first, last, total, suffix, powers):
    """Inclusive tail in the complete Markov class, with the split state free."""
    n00, n01, n10, n11 = total
    size = _ways(n00, n10 + 1 - first) * _ways(n11, n01 + first)
    observed = prod(row[count] for row, count in zip(powers, suffix, strict=True))
    d = sum(suffix)
    a, b, c, f = powers
    upper = 0
    for bit in (0, 1):
        diff = bit - last
        for up in range(max(0, -diff), min(n01, n10 - diff, (d - diff) // 2) + 1):
            down = up + diff
            loops = d - up - down
            switches = b[up] * c[down]
            for ones in range(max(0, loops - n00), min(loops, n11) + 1):
                zeros = loops - ones
                if switches * a[zeros] * f[ones] < observed:
                    continue
                upper += (
                    _ways(zeros, down + 1 - bit)
                    * _ways(ones, up + bit)
                    * _ways(n00 - zeros, n10 - down + 1 - first)
                    * _ways(n11 - ones, n01 - up + first)
                )
    if not 0 < upper <= size:
        raise ArithmeticError("invalid terminal rank")
    return Fraction(upper, size)
