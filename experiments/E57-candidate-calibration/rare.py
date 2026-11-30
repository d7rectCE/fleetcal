"""Fixed-reference 720-hour calibration and closed-period fleet evaluation."""

import argparse
from time import perf_counter

import numpy as np
import pandas as pd
from paths import ROOT, WARM, fit_signed_ar, simulate
from scipy import signal
from scipy.stats import binomtest

from fleetcal.fleet import bh, bonferroni

TRUTH = (0, 0.45, 4, 6)
HORIZON = 720


def maxima(rng, size, params, multiplier=1.0):
    batches = []
    for offset in range(0, size, 256):
        periods = simulate(rng, min(256, size - offset), params, multiplier, hours=HORIZON)
        batches.extend(max(flags, default=-np.inf) for flags in periods)
    return np.array(batches)


def ranks(bank, observed):
    return (1 + len(bank) - np.searchsorted(bank, observed, side="left")) / (1 + len(bank))


def main(smoke):
    B, n, k = (199, 400, 100) if smoke else (65535, 40000, 100)
    local, fleet = [], []
    for seed in (75710, 75711):
        start = perf_counter()
        train_rng, fitted_rng, oracle_rng, null_rng, alt_rng = [
            np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(5)
        ]
        training = signal.lfilter([1], [1, -TRUTH[1]], TRUTH[3] * train_rng.standard_t(TRUTH[2], WARM + 4096))[WARM:]
        fitted = fit_signed_ar(pd.Series(training))
        null = maxima(null_rng, n, TRUTH)
        alt = maxima(alt_rng, n // 10, TRUTH, 2)
        for label, rng, params in [("fitted_ar1_t", fitted_rng, fitted), ("known_law", oracle_rng, TRUTH)]:
            bank = np.sort(maxima(rng, B, params))
            p = ranks(bank, null)
            count = int(np.sum(p <= 0.0005))
            upper = binomtest(count, n, alternative="less").proportion_ci(confidence_level=0.95).high
            local.append(
                {
                    "seed": seed,
                    "method": label,
                    "B": B,
                    "n": n,
                    "false": count,
                    "upper": upper,
                    "center": params[0],
                    "phi": params[1],
                    "df": params[2],
                    "scale": params[3],
                }
            )
            panels = p.reshape(-1, k)
            for affected in (0, 10):
                mixed = panels.copy()
                if affected:
                    mixed[:, :affected] = ranks(bank, alt).reshape(-1, affected)
                for rule in [bonferroni, bh]:
                    rejects = np.stack([rule(row, 0.05) for row in mixed])
                    v = rejects[:, affected:].sum(axis=1)
                    r = rejects.sum(axis=1)
                    fleet.append(
                        {
                            "seed": seed,
                            "method": label,
                            "affected": affected,
                            "rule": rule.__name__,
                            "panels": len(v),
                            "false_total": int(v.sum()),
                            "ev": v.mean(),
                            "fdr": np.mean(v / np.maximum(1, r)),
                            "power": rejects[:, :affected].mean() if affected else np.nan,
                        }
                    )
        print(f"{seed} finished in {perf_counter() - start:.1f} s", flush=True)
    out = ROOT / ("smoke" if smoke else "results")
    out.mkdir(exist_ok=True)
    pd.DataFrame(local).to_csv(out / "rare.csv", index=False)
    pd.DataFrame(fleet).to_csv(out / "fleet.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    main(parser.parse_args().smoke)
