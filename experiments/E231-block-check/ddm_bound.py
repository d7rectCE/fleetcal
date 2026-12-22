"""Exact lower bound on DDM flagging and grid-confirmed release by tick 432.

The Bernoulli risk is 3/20 through tick 240 and 9/20 on ticks 241–432.
With no earlier flag, DDM has never reset. Through tick 240, an integer
dynamic program follows each possible cumulative count and the lowest
attained group of intervals for p+s. Overlapping intervals are grouped
transitively and the group uses its largest upper bound for p+3s. A strict
crossing of the upper bound certifies that a real flag has occurred.

At 432, if the retained minimum was attained after 240, its p+s is bounded
by the value at 240 and its sample size is at least 241. This bounds s using
the largest Bernoulli variance compatible with that upper bound for p.
Testing against both the early and late upper bounds is sufficient. The
remaining counts are summed with exact binomial weights. No detector, RNG,
or data is used. DDM means, deviations, and comparisons are conservatively
enclosed for River 0.26.1 with binary64 nearest arithmetic and sqrt within
one ulp. The release bound also uses the exact single-window result in
tools/window_probability.py and the early-release bound under the null
continuation. Exact fractions are the authoritative JSON output.
"""

import json
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from math import comb, isqrt

EARLY, CHANGE, DEADLINE = 240, 240, 432
SCALE = 10**12
PAD = 1000  # 1e-9 in the monitor's score units


def component_floors(n, k):
    p = k * SCALE // n
    s = isqrt(k * (n - k) * SCALE**2 // n**3)
    return p, s


def score_interval(n, k):
    p, s = component_floors(n, k)
    return p + s - PAD, p + s + 2 + PAD, p + 3 * s + 4 + PAD


def early_groups():
    intervals = sorted((*score_interval(n, k), n, k) for n in range(31, EARLY + 1) for k in range(n + 1))
    index = {}
    drift_bounds = []
    end = -float("inf")
    for lower, upper, drift, n, k in intervals:
        if lower > end:
            drift_bounds.append(drift)
            end = upper
        else:
            drift_bounds[-1] = max(drift_bounds[-1], drift)
            end = max(end, upper)
        index[n, k] = len(drift_bounds) - 1
    return index, drift_bounds


def early_states(index, drift_bounds):
    """Unnormalised masses with a common denominator of 20**EARLY."""
    sentinel = len(drift_bounds)
    states = [Counter({sentinel: 1})]
    absorbed = 0
    for n in range(1, EARLY + 1):
        absorbed *= 20
        following = [Counter() for _ in range(n + 1)]
        for old_k, ranks in enumerate(states):
            for bit, weight in ((0, 17), (1, 3)):
                k = old_k + bit
                group = index.get((n, k), sentinel)
                lower, _, _ = score_interval(n, k)
                for rank, mass in ranks.items():
                    retained = min(rank, group)
                    weighted = weight * mass
                    if retained < sentinel and lower > drift_bounds[retained]:
                        absorbed += weighted
                    else:
                        following[k][retained] += weighted
        states = following
    assert absorbed + sum(sum(row.values()) for row in states) == 20**EARLY
    return states, absorbed


def late_bound(k):
    _, upper, _ = score_interval(CHANGE, k)
    p = min(SCALE // 2, upper + PAD)
    # Actual retained p+s <= upper. Its ideal p is <= upper+PAD.
    # Use the maximal ideal s at n>=EARLY+1, then enclose s and the
    # extra arithmetic when replacing (p+3*s) by (p+s)+2*s.
    s = isqrt(p * (SCALE - p) // (EARLY + 1)) + 1
    return upper + 2 * s + 4 * PAD


def binomial_weights(n, numerator):
    return [comb(n, k) * numerator**k * (20 - numerator) ** (n - k) for k in range(n + 1)]


def flag_bound():
    # p is exact at constant paths. Otherwise the ideal p is in [1/n,1-1/n]
    # for the current n <= 432. Four mean-update operations incur at most
    # 16 eps per step, where eps=2**-52; the update is nonexpansive.
    # Away from the endpoints, s(p) has derivative bounded by 1 throughout
    # this mean-error interval. Computing s there adds <1024 eps, even
    # using only the absolute error bound on the radicand divided by
    # the minimum square-root scale. This also covers one ulp in sqrt.
    # Combining p with up to 3*s and errors in the threshold sums is
    # bounded by 4*(432*16+1024)*eps+16*eps, below PAD/SCALE.
    assert Fraction(4 * (DEADLINE * 16 + 1024) + 16, 2**52) < Fraction(PAD, SCALE)

    index, drift_bounds = early_groups()
    states, absorbed = early_states(index, drift_bounds)
    final_scores = [score_interval(DEADLINE, k)[0] for k in range(DEADLINE + 1)]
    assert final_scores == sorted(final_scores)
    early_cutoffs = [bisect_right(final_scores, upper) for upper in drift_bounds]
    late_cutoffs = [bisect_right(final_scores, late_bound(k)) for k in range(CHANGE + 1)]

    width = DEADLINE - CHANGE
    tails = [0] * (width + 2)
    for k, mass in reversed(list(enumerate(binomial_weights(width, 9)))):
        tails[k] = tails[k + 1] + mass

    numerator = absorbed * 20 ** (DEADLINE - EARLY)
    for background, ranks in enumerate(states):
        grouped = Counter()
        for rank, mass in ranks.items():
            grouped[early_cutoffs[rank]] += mass
        late = late_cutoffs[background]
        numerator += sum(
            mass * tails[min(width + 1, max(0, max(early, late) - background))] for early, mass in grouped.items()
        )
    return Fraction(numerator, 20**DEADLINE)


def main():
    flag = flag_bound()
    # Previously established fixed-window crossing probability > 0.99660256.
    window = Fraction(99660256, 100000000)
    early_issue = Fraction(1, 2000)
    timely = max(Fraction(), flag + window - 1 - early_issue)
    print(
        json.dumps(
            {
                "river_version": "0.26.1",
                "background_risk": "3/20",
                "changed_risk": "9/20",
                "first_changed_tick": CHANGE + 1,
                "deadline": DEADLINE,
                "early_state_cutoff": EARLY,
                "confirm_every": 24,
                "horizon": 720,
                "block": 1,
                "models": 100,
                "periods": 1,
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
