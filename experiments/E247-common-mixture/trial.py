"""Three technical groups; no archive required."""

from fractions import Fraction as F

from certificate import THRESHOLD, classify, curve, first_hit, measure, negative, positive
from partition import partition
from record import encode, require, save


def technical():
    zeros = [(0, 0)] * 3
    require(classify(THRESHOLD, THRESHOLD) and not classify(0, THRESHOLD - 1), "threshold equality")
    original = {77: curve(zeros, "first_gap")}
    pair = {"1": "1"}
    # A single common dimensionless point for two differently scaled histories.
    paths = {}
    targets = {}
    for d, scale in (("x", 2), ("y", 5)):
        word = zeros + [(scale, scale)] * 18
        c = curve(word, "first_gap")
        require(c.scale == scale and c.at(F(1)) == curve(word, "one_MW").at(F(1, scale)), "scale conversion")
        targets[d] = {145: c}
        paths[d] = {"current": original, "switched": targets[d]}
    shared = positive(paths, targets, pair)
    require(all(v["switched"]["first"] == 145 for v in shared.values()), "shared point")

    # Individual hits at rates 1 and 1/30. The common mass cannot serve both.
    # A first, neutral term fixes scale=1 on both words. At rate 1 its
    # value is (4/3)*exp(-1/3); at 1/30 it is larger. Use e<11/4.
    require(((F(7, 3) ** 15) * F(4, 3) / 2000) ** 3 > F(11, 4) ** 16, "analytic hits")
    incompatible = {}
    for d, g in (("x", 1), ("y", 30)):
        c = curve(zeros + [(0, 1)] + [(g, g)] * 15, "first_gap")
        require(c.at(F(1, g))[0] >= THRESHOLD, "individual witness")
        incompatible[d] = {160: c}
    # For v>=0 the best factor has its maximum between 1.04 and 1.05.
    # Bounding the numerator at 1.05 and exp at 1.04 gives <1.7.
    left, right = F(104, 100), F(105, 100)
    z = left**2 / 3
    require(1 + right + right**2 / 3 < F(17, 10) * (1 + z + z**2 / 2 + z**3 / 6), "single-term cap")
    require(F(17, 10) ** 15 + 5 < 4000, "two disjoint scales")
    separation = partition(incompatible, {"x": "1/2", "y": "1/2"})
    require(separation is not None, "two dates")
    check = negative(incompatible, separation)

    # Identical entire curves at an earlier flag and at 145: any measure
    # reaching the latter must have spent its only slot already.
    c = targets["x"][145]
    early = {144: c, 145: c}
    first, seen = first_hit(early, measure(pair))
    require(first == 144 and first_hit({145: c}, measure(pair))[0] == 145, "slot loss")
    try:
        positive({"x": {"current": original, "switched": early}}, {"x": targets["x"]}, pair)
    except ValueError as exc:
        require(str(exc) == "forbidden or missed", "wrong rejection")
    else:
        raise ArithmeticError("ignored early issue")
    return {
        "shared": shared,
        "incompatible": {"proof": separation, "checked": check},
        "blocked": {"first": first, "checks": seen, "window_alone": 145, "accepted": False},
    }


def pilot(verify):
    return save("results/pilot.json", encode(technical()), verify)


if __name__ == "__main__":
    from record import seal

    print(seal(False), pilot(False))
