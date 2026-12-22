"""Explicit events with rational bounds. No Monte Carlo in these certificates."""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import exp, factorial, log

from risk import DELTA, EPS, Q, factors, point_p, require


def certificates():
    # 2.71 < e < 2.7183 by the series through 1/9! and a geometric remainder.
    partial = sum(F(1, factorial(i)) for i in range(10))
    e_hi = F(27183, 10000)
    require(F(271, 100) < partial < partial + F(11, 10 * factorial(10)) < e_hi, "e enclosure")
    # At t=46, P(Gamma(60,1)>t) = exp(-t) sum_{j=0}^59 t^j/j!
    survival_lb = sum(F(46**i, factorial(i)) for i in range(60)) / e_hi**46
    exp_lb = sum(F(46, 6) ** i / factorial(i) for i in range(24))
    require(survival_lb > F(19, 20) and exp_lb > 1 / Q, "guard certificate")
    require(F(6, 7) ** 60 < Q, "point certificate")
    # A query above one sixth of the total AND above the maximum passes both rules.
    mix_event = (F(1, 2) - F(60, 2**20)) * F(1, 50) * F(1, 3)
    clustered = F(1, 2**10)
    mixed = F(49, 50) ** 60 * mix_event
    switch = F(49, 50) * mix_event
    rounded = F(63, 100) ** 12 * F(36, 100)
    _, p_point = point_p([EPS] * 12, 1 + EPS, False, False)
    _, p_bins = point_p([EPS] * 12, 1 + EPS, True, False)
    require(F(36, 100) < 1 / e_hi and F(100, 271) < F(37, 100), "rounding bound")
    require(p_point == F(12, 77) ** 12 < Q < p_bins, "rounding witness")
    require(min(clustered, mixed, switch, rounded) > Q, "event must violate nominal")
    require(1 / e_hi**5 > Q, "conditional witness")
    return {
        "pi": 1,
        "B_except_quantized": 60,
        "target": float(Q),
        "sufficient_for_both": "On a strict record s>=T/6, point <=(6/7)^60. G_60>46 by gamma survival at 46, exp(46/6)>2000. Thus guard also passes. Requires k=B=60.",
        "gamma_survival_at_46_lower": float(survival_lb),
        "exp_46_over_6_lower": float(exp_lb),
        "fixed_exp": {
            "event": "All 60 observations <=0.5. Then T<=30. Any query >5 passes both.",
            "bank_probability": (1 - exp(-0.5)) ** 60,
            "conditional_risk_at_least": exp(-5),
            "interpretation": "Positive-measure set, not a typical bank. Even guard is not a guarantee for every bank.",
        },
        "iid_mix": {
            "event": "All historical scales 1, T<=120 and max<=20. Markov and union bound give >=1/2-60 exp(-20) given scales. New scale 30 and score>20 with probability 0.02 exp(-2/3). Use e>2 and exp(-2/3)>1/3.",
            "both_marginal_lower": float(mixed),
        },
        "bank_switch": {
            "event": "Same event, historical light scale drawn only once. Scale of query independent.",
            "both_marginal_lower": float(switch),
        },
        "clusters6": {
            "event": "Independent test Exp(1) larger than sum of ten unique independent Exp(1) reference scores. Integral E exp(-sum)=2^-10. Each reference repeated six times. Both pass.",
            "both_marginal_lower": float(clustered),
        },
        "quantized": {
            "B": 12,
            "event": "All 12 latent X<1, new X>=1. Probability (1-exp(-1))^12 exp(-1). Observed marks 1/64 and new >=65/64.",
            "point_marginal_lower": float(rounded),
            "first_new_score": 1 + EPS,
            "point_at_first": str(p_point),
            "bins_at_first": str(p_bins),
            "scope": "This refutes unguarded point on rounded data. No claim that every point quantizer fails.",
        },
    }


def panels():
    """Analytic E229D illustration, no independent replications claimed."""
    rows = []
    with localcontext() as ctx:
        ctx.prec = 70
        for pi in ("0.0001", "0.01", "0.10", "0.30", "0.55"):
            for dependence, n in (("iid_addresses", 100), ("synchronous", 1)):
                empty = (1 - Decimal(pi)) ** n
                r = 1 - empty
                rows.append(
                    {
                        "pi": pi,
                        "within_panel": dependence,
                        "P_bank_empty_19_iid": format(empty**19, ".12E"),
                        "EV_given_empty": format(r, ".12E"),
                        "EV_19_iid": format(r * empty**19, ".12E"),
                        "EV_19_copies_independent_query": format(r * empty, ".12E"),
                    }
                )
    return {
        "rule": "E229D K=100, B=19, L=1. All healthy. One release iff all past panels flagless and query panel flags. If any-flag probability is r, iid risk r(1-r)^19 is maximal at 1/20. Given an empty bank risk is r. Repeating one panel 19 times gives r(1-r). Synchronized addresses can all flag together. No local q or mixed-fleet claim.",
        "max_EV_iid": float(F(1, 20) * F(19, 20) ** 19),
        "rows": rows,
    }


def guard_quantile_check():
    """Independent root by the integer-shape gamma CDF, not gammaincinv."""
    from scipy.optimize import brentq

    errors = []
    for k in range(1, 121):

        def survival(x, k=k):
            term, total = 1.0, 1.0
            for j in range(1, k):
                term *= x / j
                total += term
            return exp(-x) * total

        root = brentq(lambda x: survival(x) - (1 - DELTA), 0, 300, xtol=1e-14)
        from scipy.special import gammaincinv

        errors.append(abs(root - gammaincinv(k, DELTA)))
        for b in (12, 30, 60, 120):
            if k <= b:
                expected = max(factors(b, False)[k], log(2000) / root)
                require(abs(factors(b, True)[k] - expected) < 1e-10, "guard factor mismatch")
    require(max(errors) < 1e-10, "gamma oracle mismatch")
    return {"k_checked": len(errors), "max_abs_error": float(max(errors))}
