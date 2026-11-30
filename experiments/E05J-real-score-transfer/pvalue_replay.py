"""Compare ordinary and calibration-conditional ranks on saved real scores."""

from functools import cache
from math import ceil, log, log1p, prod
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom

ROOT = Path(__file__).resolve().parent
DELTA = 0.05


@cache
def simes_table(n, delta=DELTA):
    """Bates et al. proposition 2, indexed by one-based conformal rank minus one."""
    bounds = np.ones(n + 1)
    if n:
        k = max(1, n // 2)
        i = np.arange(n, k, -1, dtype=float)
        log_product = np.r_[0.0, np.cumsum(np.log1p(-k / i))]
        bounds[: n - k + 1] = -np.expm1((log(delta) + log_product) / k)
    return bounds


def assert_formula():
    for n in (1, 2, 5, 10, 80):
        k = max(1, n // 2)
        direct = [
            1 - (DELTA * prod((i - shift) / (n - shift) for shift in range(k))) ** (1 / k) if i >= k else 1.0
            for i in range(n, -1, -1)
        ]
        np.testing.assert_allclose(simes_table(n), direct, rtol=1e-12, atol=1e-15)


def evaluate(frame):
    data = frame.copy()
    has_score = data.p.notna()
    n = data.bank.to_numpy(dtype=int)
    empirical = data.p.to_numpy(dtype=float)
    rank = np.rint(np.where(has_score, empirical, 1.0) * (n + 1)).astype(int)
    assert np.all((1 <= rank) & (rank <= n + 1))
    corrected = np.array([simes_table(m)[r - 1] for m, r in zip(n, rank, strict=True)])
    minimum_simes = np.array([simes_table(m)[0] for m in n])
    minimum_wilks = -np.expm1(n * np.log1p(-data.q.to_numpy(dtype=float))) >= 1.0 - DELTA
    wilks = binom.cdf(rank - 1, n, data.q)
    results = []
    for method, p, supported, crossed in (
        ("rank", empirical, 1.0 / (n + 1) <= data.q, empirical <= data.q),
        ("simes", corrected, minimum_simes <= data.q, corrected <= data.q),
        ("fixed_wilks", np.full(len(data), np.nan), minimum_wilks, wilks <= DELTA),
    ):
        results.append(
            data.assign(method=method, adjusted=p, supported=supported, alert=supported & crossed & has_score)
        )
    return pd.concat(results, ignore_index=True)


def weather_and_meters():
    columns = ["family", "site", "device", "begin", "scenario", "pool", "profile", "detector", "q", "bank", "p"]
    raw = pd.read_csv(ROOT / "results" / "replay.csv", usecols=columns)
    return raw[
        raw.pool.isin(["family", "site_family"])
        & raw.profile.eq("constant")
        & raw.detector.eq("ewma")
        & raw.scenario.eq("historical")
    ]


def labelled_episodes():
    raw = pd.read_csv(ROOT / "results" / "care-channels.csv")
    data = (
        raw[raw.policy.eq("raw_max") & raw.detector.eq("ewma")]
        .rename(columns={"tail": "p", "calibration": "bank"})
        .copy()
    )
    data.loc[data.measured < 101, "p"] = np.nan
    return data.rename(
        columns={"status": "rank_status", "crossing_at": "rank_crossing_at", "alarm_at": "rank_alarm_at"}
    )


def required_units():
    rows = []
    for q in (0.05, 0.01, 0.005, 0.0005):
        n = ceil(log(DELTA) / log1p(-q))
        rows.append({"q": q, "rank": ceil(1 / q) - 1, "simes": 2 * n, "fixed_wilks": n})
    return pd.DataFrame(rows)


def main():
    assert_formula()
    out = ROOT / "results"
    evaluate(weather_and_meters()).to_csv(out / "pvalue-real.csv", index=False)
    evaluate(labelled_episodes()).to_csv(out / "pvalue-care.csv", index=False)
    sizes = required_units()
    sizes.to_csv(out / "pvalue-support.csv", index=False)
    print(sizes.to_string(index=False))


if __name__ == "__main__":
    main()
