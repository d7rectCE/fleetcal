"""Verify a cheaper KS distance when no native iid p-value is needed."""

import json
from time import perf_counter

import numpy as np
import pandas as pd
from replay_distribution import CHECKPOINTS, ROOT, SEEDS, SENSORS, load, phase_residuals, rank_decisions


def distances(reference, windows):
    sorted_ref = np.sort(reference)
    obs = np.sort(windows, axis=-1)
    n, m = obs.shape[-1], len(sorted_ref)
    # The positive CDF gap peaks just after a test knot. The negative gap
    # peaks just before one. Use integer empirical counts to preserve ties.
    ref_left = np.searchsorted(sorted_ref, obs, side="left")
    ref_right = np.searchsorted(sorted_ref, obs, side="right")
    obs_left = (obs[..., None, :] < obs[..., :, None]).sum(axis=-1)
    obs_right = (obs[..., None, :] <= obs[..., :, None]).sum(axis=-1)
    positive = (obs_right * m - ref_right * n).max(axis=-1)
    negative = (ref_left * n - obs_left * m).max(axis=-1)
    return np.maximum(positive, negative) / (m * n)


def main():
    data = load()
    output = ROOT / "results/full"
    baseline = pd.read_csv(output / "ranks.csv.gz").query("detector == 'ks'")
    keys = ["seed", "scope", "unit", "level", "cooler", "setting"]
    rows = []
    for seed in SEEDS:
        order = np.random.default_rng(seed).permutation(48)
        fit, targets = order[:8], order[8:]
        inputs = []
        for values in data.values():
            residual = phase_residuals(values, fit)
            windows = np.lib.stride_tricks.sliding_window_view(residual, 10, axis=-1)[..., CHECKPOINTS - 10, :]
            inputs.append((residual[0, fit].ravel(), windows))
        with np.load(output / f"scores-{seed}.npz") as stored:
            reference = stored["ks"]
        elapsed = []
        for _ in range(7):
            started = perf_counter()
            observed = np.stack([distances(ref, windows) for ref, windows in inputs], axis=-1)
            elapsed.append(perf_counter() - started)
            np.testing.assert_allclose(observed, reference, rtol=0, atol=2e-16)
        derived = pd.DataFrame(rank_decisions(observed, fit, targets, targets, CHECKPOINTS, SENSORS, seed, "ks"))
        original = baseline.loc[baseline.seed.eq(seed)]
        comparable = original.merge(derived, on=keys, validate="one_to_one", suffixes=("_scipy", "_integer"))
        flag = comparable.alarm_at_scipy.fillna(-1).ne(comparable.alarm_at_integer.fillna(-1))
        group = comparable.scope.eq("group") & comparable.level.eq(0.05)
        rows.append(
            {
                "seed": seed,
                "count": reference.size,
                "elapsed_seconds": elapsed,
                "max_score_difference": float(np.max(np.abs(observed - reference))),
                "different_alarm_times_at_primary_group_level": int((flag & group).sum()),
                "different_alarm_times_all_scopes_and_levels": int(flag.sum()),
                "different_ranks": int(comparable.tail_scipy.ne(comparable.tail_integer).sum()),
            }
        )
    (output / "ks-cost.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"{row['seed']}: {row['count']} distances; {np.median(row['elapsed_seconds']):.6f} s median; {row}")


if __name__ == "__main__":
    main()
