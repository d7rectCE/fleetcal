"""Exact single-window crossing probability for the frozen E212 step alternatives.

No datasets, random numbers or detector runs. The calculation concerns the
window starting exactly at the change, tested at a fixed observation count.
"""

import json
from fractions import Fraction
from math import comb

HORIZON, CHANGE, MODELS = 720, 241, 100
BACKGROUND = HORIZON + CHANGE - 1
WINDOWS = HORIZON * (HORIZON + 1) // 2


def passes(background, width, k, r):
    """Compare the inclusive hypergeometric probability to 1/(20 K F)."""
    denominator = comb(background + width, width)
    total = r + k
    favorable = 0
    for j in range(k, min(width, total) + 1):
        favorable += comb(total, j) * comb(background + width - total, width - j)
        if favorable * 20 * MODELS * WINDOWS > denominator:
            return False
    return True


def cutoffs(background, width):
    """One more background error can only increase the required count."""
    k = 0
    for r in range(background + 1):
        while k <= width and not passes(background, width, k, r):
            k += 1
        yield k


def binomial_weights(n, numerator):
    """Masses with a common denominator of 20**n."""
    return [comb(n, j) * numerator**j * (20 - numerator) ** (n - j) for j in range(n + 1)]


def _endpoint(width):
    required = list(cutoffs(BACKGROUND, width))
    background = binomial_weights(BACKGROUND, 3)
    probabilities = {}
    denominator = 20 ** (BACKGROUND + width)
    for rate in (5, 9):
        weights = binomial_weights(width, rate)
        tail = [0] * (width + 2)
        for j in range(width, -1, -1):
            tail[j] = tail[j + 1] + weights[j]
        numerator = sum(p * tail[k] for p, k in zip(background, required, strict=True))
        probabilities[str(rate / 20)] = Fraction(numerator, denominator)
    return {
        "width": width,
        "tick": CHANGE + width - 1,
        "required_if_144_background_errors": required[144],
        "unconditional_crossing_probability": probabilities,
    }


def endpoint(width):
    result = _endpoint(width)
    key = "unconditional_crossing_probability"
    result[key] = {rate: float(probability) for rate, probability in result[key].items()}
    return result


def bound_ph():
    """Bound a timely release with grid confirmation, without detector runs."""
    quiet = CHANGE - 1
    width = 192
    deadline = quiet + width
    decay = Fraction(9999, 10000)
    drift_allowance = Fraction(1, 100)
    weights = [decay**j for j in reversed(range(width))]
    sum_weights = sum(weights)
    suffix = Fraction()
    coefficients = []
    for i, weight in reversed(list(enumerate(weights, 1))):
        suffix += weight / (quiet + i)
        coefficients.append(weight - suffix)
    mean = Fraction(3, 10) * quiet * suffix
    sum_squares = quiet * suffix**2 + sum(c**2 for c in coefficients)
    barrier = 8 * (2 - decay**width) + drift_allowance * sum_weights

    # River 0.26.1 uses binary64 for the scalar online mean and PH recurrence.
    # The integer-valued count is exact. The online mean remains within [-2, 2]:
    # its exact update is nonexpansive, and the four local operations cost <10 eps
    # while |x - mean| <= 3. The exact PH state is bounded by 1.01 * deadline < 512.
    # With |state| <= 512, local arithmetic and parameter conversion cost
    # <2048 eps besides the mean error, and PH is also nonexpansive.
    eps = Fraction(1, 2**50)
    mean_error = deadline * 10 * eps
    state_error = deadline * (mean_error + 2048 * eps)
    # Each subtraction in the threshold test has absolute error below 1024 eps.
    # The bounds for U_240 and U_432 - U_240 have weights at most one.
    roundoff_bound = 4 * (state_error + 1024 * eps)
    margin = Fraction(1, 1000)
    if mean_error >= 1 or deadline * (1 + drift_allowance) + state_error >= 512 or roundoff_bound >= margin:
        raise ArithmeticError("PH roundoff margin not established")

    gap = mean - barrier
    if gap <= margin:
        raise ArithmeticError("PH contrast has no positive certified gap")
    argument = 2 * (gap - margin) ** 2 / sum_squares
    rounded = Fraction(argument * 10000 // 1, 10000)
    term = total = Fraction(1)
    for power in range(1, 65):
        term *= rounded / power
        total += term
    no_flag_upper = 1 / total

    endpoint_strong = _endpoint(width)["unconditional_crossing_probability"]["0.45"]
    early_issue_upper = Fraction(1, 20 * MODELS)
    joint_lower = max(Fraction(), endpoint_strong - no_flag_upper - early_issue_upper)
    return {
        "block": 1,
        "confirm_every": 24,
        "periods": 1,
        "first_timely_tick": CHANGE,
        "tick": deadline,
        "mean_contrast": float(mean),
        "no_flag_barrier": float(barrier),
        "gap": float(gap),
        "sum_squared_coefficients": float(sum_squares),
        "roundoff_upper": float(roundoff_bound),
        "roundoff_margin": float(margin),
        "exponent_rounded_down": str(rounded),
        "exp_series_degree": 64,
        "no_ph_flag_probability_upper_exact": str(no_flag_upper),
        "no_ph_flag_probability_upper": float(no_flag_upper),
        "endpoint_crossing_probability": float(endpoint_strong),
        "early_issue_probability_upper": float(early_issue_upper),
        "timely_release_probability_lower_exact": str(joint_lower),
        "timely_release_probability_lower": float(joint_lower),
        "scope": (
            "One 720-observation iid Bernoulli reference and one query period, first 240 query observations "
            "at 0.15 and the next 192 at 0.45, K=100. Applies to BlockFlags(block=1, periods=1, "
            "confirm_every=24) or CLI --confirm-every 24. A flag by tick 432, including before "
            "the step, permits the scheduled check at 432. The bound concerns the first release "
            "in ticks 241 through 432."
        ),
    }


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "scope": "results: one aligned suffix without a flag gate. bound_ph: first timely decision with scheduled confirmation.",
                "horizon": HORIZON,
                "models": MODELS,
                "background_observations": BACKGROUND,
                "background_rate": 0.15,
                "windows_paid": WINDOWS,
                "results": [endpoint(w) for w in (24, 48, 96, 192)],
                "bound_ph": bound_ph(),
            },
            indent=2,
            allow_nan=False,
        )
    )
