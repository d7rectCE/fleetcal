"""Analytical lower bound for River 0.26.1 ADWIN under a Bernoulli step.

Official source: river-0.26.1/rust_src/adwin.rs in the PyPI source archive,
SHA-256 2326f87f396801cfd8672ac02d9f9731c10e936696e7a0a1f89a378b994fba3f.
Absent a flag, there have been no deletions: bucket sizes are deterministic.
At selected real check boundaries, an upward mean difference exceeding a
conservative version of ADWIN's cutoff certifies a flag by that tick.

The cutoff uses exact binary counts and the identity variance/width=p(1-p).
For binary64 with nearest arithmetic, counts and bucket merges of counts are
exact. The five operations of one Welford increment contribute less than
32 unit roundoffs on a bounded increment, and adding to sum-of-squares at
most 416 contributes less than 512 unit roundoffs per step. Thus the absolute
error in variance/width is below 1e-9 throughout. We assume each platform ln
is accurate to 1e-12 on the used arguments. The argument of the outer ln
exceeds 5000, so even after scaling the error of the inner ln by 1000, the
outer error is below 1e-9. A further 1e-9 in the reciprocal and final difference
covers the remaining arithmetic of the cutoff and comparison.
Integer lattice roundings are outward. Log bounds follow the positive atanh
series with a geometric remainder; a squared integer test bounds sqrt.

The exact binomial propagation counts the union of certified cuts at 320,
352, 384 and 416. Other cuts and earlier flags can only improve detection.
Only counts through tick 224 in [8, 63] are used for the certificate; the
discarded mass is explicitly charged as failure. No detectors or RNG run.
"""

import json
from fractions import Fraction
from functools import cache
from itertools import accumulate
from math import comb

SOURCE = (
    "https://files.pythonhosted.org/packages/1b/08/ac646151985321dd05681f46983f6bffc9fe4f67792809d38853adeb8699/"
    "river-0.26.1.tar.gz"
)
SOURCE_SHA256 = "2326f87f396801cfd8672ac02d9f9731c10e936696e7a0a1f89a378b994fba3f"
SCALE, PAD = 10**12, 1000
CHECKS = {320: (224, 240, 256), 352: (224, 240, 256), 384: (224, 256), 416: (224, 256)}


def verify_bucket_layout():
    levels = [0]
    for tick in range(1, max(CHECKS) + 1):
        levels[0] += 1
        level = 0
        while levels[level] == 6:
            levels[level] -= 2
            level += 1
            if level == len(levels):
                levels.append(0)
            levels[level] += 1
        if tick in CHECKS:
            assert tick % 32 == 0 and tick > 10
            sizes = (2**j for j in reversed(range(len(levels))) for _ in range(levels[j]))
            actual = set(accumulate(sizes))
            assert all(cut in actual and min(cut, tick - cut) >= 5 for cut in CHECKS[tick])


def ceil_ratio(numerator, denominator):
    return -(-numerator // denominator)


def log_unit_upper(value):
    ratio = (value - 1) / (value + 1)
    squared = ratio**2
    term = ratio
    total = Fraction()
    for i in range(16):
        total += term / (2 * i + 1)
        term *= squared
    return 2 * (total + term / (33 * (1 - squared)))


def log_upper(value):
    value = Fraction(value)
    power = 0
    while value > 2:
        value /= 2
        power += 1
    assert 1 <= value <= 2
    return power * log_unit_upper(Fraction(2)) + log_unit_upper(value)


def safe_right_counts(tick, left):
    """Maximum right count below a certified upward cut, for each left count."""
    right = tick - left
    log_value = log_upper(1000 * log_upper(tick))
    log_term = ceil_ratio(log_value.numerator * SCALE, log_value.denominator) + PAD
    reciprocal = ceil_ratio((tick - 8) * SCALE, (left - 4) * (right - 4)) + PAD
    linear = ceil_ratio(2 * reciprocal * log_term, 3 * SCALE) + PAD
    variance = [ceil_ratio(k * (tick - k) * SCALE, tick**2) + PAD for k in range(tick + 1)]
    result = []
    for a in range(left + 1):
        last_safe = -1
        crossed = False
        for b in range(right + 1):
            gap = (b * left - a * right) * SCALE // (left * right) - linear
            detected = gap > 0 and gap**2 * SCALE > 2 * reciprocal * variance[a + b] * log_term
            if detected:
                crossed = True
            else:
                assert not crossed
                last_safe = b
        result.append(last_safe)
    return result


def masses(length, numerator):
    return [comb(length, k) * numerator**k * (20 - numerator) ** (length - k) for k in range(length + 1)]


def cdf_weights(length):
    return [0, *accumulate(masses(length, 9))]


def surviving_suffix_mass(caps):
    """Integer mass of trajectories satisfying all cumulative suffix caps."""
    first, *rest = caps
    states = masses(64, 9)[: max(0, first + 1)]
    increments = masses(32, 9)
    for cap in rest:
        if not states or cap < 0:
            return 0
        following = [0] * min(cap + 1, len(states) + 32)
        for count, weight in enumerate(states):
            for added in range(min(32, len(following) - count - 1) + 1):
                following[count + added] += weight * increments[added]
        states = following
    return sum(states)


def flag_bounds():
    verify_bucket_layout()
    assert tuple(CHECKS) == (320, 352, 384, 416)
    tables = {(tick, cut): safe_right_counts(tick, cut) for tick, cuts in CHECKS.items() for cut in cuts}
    caps_cache = cache(surviving_suffix_mass)
    weights_a, weights_b, weights_c = masses(224, 3), masses(16, 3), masses(16, 9)
    single_cdf = cdf_weights(160)
    suffix_total = 20**160
    selected_prefix_mass = 0
    detected = endpoint_detected = 0
    for a in range(8, 64):
        for b, weight_b in enumerate(weights_b):
            for c, weight_c in enumerate(weights_c):
                prefix = {224: a, 240: a + b, 256: a + b + c}
                prefix_weight = weights_a[a] * weight_b * weight_c
                selected_prefix_mass += prefix_weight
                caps = tuple(
                    min(tables[tick, cut][prefix[cut]] - prefix[256] + prefix[cut] for cut in cuts)
                    for tick, cuts in CHECKS.items()
                )
                detected += prefix_weight * (suffix_total - caps_cache(caps))
                endpoint_detected += prefix_weight * (suffix_total - single_cdf[min(161, max(0, caps[-1] + 1))])
    return (
        Fraction(detected, 20**416),
        Fraction(endpoint_detected, 20**416),
        1 - Fraction(selected_prefix_mass, 20**256),
    )


def main():
    flag, endpoint, discarded = flag_bounds()
    window = Fraction(99660256, 100000000)
    early_issue = Fraction(1, 2000)
    timely = max(Fraction(), flag + window - 1 - early_issue)
    print(
        json.dumps(
            {
                "river_version": "0.26.1",
                "source_archive": SOURCE,
                "source_sha256": SOURCE_SHA256,
                "source_member": "river-0.26.1/rust_src/adwin.rs",
                "background_risk": "3/20",
                "changed_risk": "9/20",
                "adwin_clock": 32,
                "adwin_delta": "1/500",
                "adwin_max_buckets": 5,
                "first_changed_tick": 241,
                "deadline": 432,
                "confirm_every": 24,
                "horizon": 720,
                "block": 1,
                "models": 100,
                "periods": 1,
                "cuts": CHECKS,
                "discarded_prefix_probability_exact": str(discarded),
                "discarded_prefix_probability": float(discarded),
                "flag_using_only_416_lower_exact": str(endpoint),
                "flag_using_only_416_lower": float(endpoint),
                "flag_lower_exact": str(flag),
                "flag_lower": float(flag),
                "window_lower_exact": str(window),
                "early_issue_upper_exact": str(early_issue),
                "timely_lower_exact": str(timely),
                "timely_lower": float(timely),
            },
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
