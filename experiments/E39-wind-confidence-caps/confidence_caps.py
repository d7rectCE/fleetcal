"""Upper confidence-sequence boundary for an adaptively visited Bernoulli cell."""

import numpy as np
from scipy.special import betaln, xlog1py, xlogy


def mixture_upper(success, visits, failure_budget):
    """Invert the beta(1,1) mixture likelihood ratio on its upper branch."""
    successes, n = np.broadcast_arrays(success, visits)
    if not 0 < failure_budget < 1 or np.any((successes < 0) | (n < successes)):
        raise ValueError("invalid confidence-sequence inputs")
    failures = n - successes
    active = failures > 0
    s, f = successes[active], failures[active]
    log_mixture = betaln(s + 1, f + 1)
    cutoff = -np.log(failure_budget)
    below, above = s / (s + f), np.ones(s.shape)
    for _ in range(52):
        center = (above + below) / 2
        log_likelihood = xlogy(s, center) + xlog1py(f, -center)
        outside = log_mixture - log_likelihood >= cutoff
        above = np.where(outside, center, above)
        below = np.where(outside, below, center)
    result = np.ones(n.shape)
    result[active] = above
    return result


def verify():
    budget = 0.001
    values = mixture_upper(np.array([0, 0, 4, 3]), np.array([0, 40, 40, 3]), budget)
    wanted = -np.expm1(np.log(budget / 41) / 40)
    np.testing.assert_allclose(values[[0, 1, 3]], [1, wanted, 1], atol=1e-14)
    assert values[2] > values[1]
    tighter = mixture_upper(np.array([0, 4]), 40, budget / 10)
    assert np.all(tighter >= values[1:3])
