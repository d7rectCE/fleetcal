"""Three technical groups with answers obtained independently of the archive."""

from fractions import Fraction as F
from itertools import product

from prefix_bounds import QUOTA, TARGET, diagnose
from prefix_record import check, encode, save


def pilot():
    # 1. Different d, clipping, ties at b, unit paths and the non-p example.
    examples = {
        "empty": [],
        "zero": [(0, 0)] * 4,
        "negative": [(-3, 5), (2, 2)],
        "balanced": [(2, 2), (-2, 2)],
        "ties": [(0, 0), (-2, 2), (0, 2), (4, 4), (2, 2), (0, 4)],
    }
    unit = {key: diagnose(pairs) for key, pairs in examples.items()}
    for key in ("empty", "zero", "negative", "balanced"):
        check(unit[key]["L"] == "1" and unit[key]["U"]["status"] == "unit", key)
    tied = unit["ties"]
    check((tied["b"], tied["k"], tied["L"]) == ("4", 1, "1/2"), "ties at b")
    cutoff = F(5, 8) ** 4
    count = sum(F(diagnose([(z, 1) for z in signs])["L"]) <= cutoff for signs in product([-1, 1], repeat=5))
    check(count == 6 and F(count, 32) > cutoff, "L is not a p-value")
    unit["non_p"] = {"cutoff": str(cutoff), "count": count, "out_of": 32}

    # 2. At b=128, L=(1/2)^10 * 128/250. Even the best common positive
    # factor is < 1.81: its derivative changes sign between 1 and 11/10,
    # and exp(1/3) > 1+1/3+1/18. This dominates every sign and every d.
    hi = F(11, 10)
    bound = (1 + hi + hi**2 / 3) / (1 + F(1, 3) + F(1, 18))
    check(bound**11 < TARGET, "independent uniform upper")
    boundary = {}
    for z, status in ((120, "by_L"), (122, "covered"), (124, "covered")):
        row = diagnose([(128, 128)] * 10 + [(z, 128)])
        check(F(row["L"]) == F(128, 1024 * (128 + z)), "analytic L")
        check(row["L_possible"] == (z >= 122) and row["U"]["status"] == status, "boundary")
        boundary[str(z)] = row
    check(F(boundary["122"]["L"]) == QUOTA, "equality")

    # 3. A negative term is essential here. At lambda=1 use e < 3 and 25/3 < 9.
    lower = F(7, 3) ** 24 / (3 * 3**9)
    check(lower > TARGET, "independent witness")
    positive = diagnose([(1, 1)] * 24 + [(-1, 1)])
    check(F(positive["L"]) == F(25, 48) ** 24 and positive["U"]["status"] == "witness", "witness")
    boundary["analytic_U_upper_n11"] = str(bound**11)
    positive["analytic_W1_lower_n25"] = str(lower)
    return {"saturation": unit, "equality_and_exclusion": boundary, "negative_term_witness": positive}


def run_pilot(verify):
    return save("results/pilot.json", encode(pilot()), verify)
