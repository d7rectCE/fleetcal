"""Known-null control-chart sensitivity to replacement of healthy wind regimes."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
E03 = ROOT.parent / "E03-scada-residuals"
E04 = ROOT.parent / "E04-dependent-calibration"
E04C = ROOT.parent / "E04C-fitted-portfolio"
sys.path[:0] = [str(E03), str(E04C), str(E04)]
from context_quantiles import estimate, groups_for, read_data
from portfolio import TAU, H, N, observed_paths
from run import read_bank
from scenarios import sample_mask, synthetic_series

LEVELS = np.array([0.005, 0.01])
BASE_SEED = 202611211701


def context_banks(case):
    source = E04 / case["mask_bank"]
    history, _ = read_data(source)
    losses = history["loss_healthy_soft"].to_numpy()
    labels = groups_for(history)["wind"]
    days = history["time"].dt.normalize().to_numpy()
    fallback = np.tile(np.quantile(losses, [0.5, 0.9]), (5, 1))
    true = estimate(losses, days, labels, fallback, 5)[:, 1].copy()
    true /= np.quantile(losses, 0.9)

    frame = pd.read_csv(source, usecols=["target_year", "lag_wind", "healthy_soft"])
    ref = frame.loc[frame["target_year"].eq(2020)].iloc[:N]
    available = ref["healthy_soft"].to_numpy() & ref["lag_wind"].notna().to_numpy()
    reference_guides = np.searchsorted([4, 7, 10, 13], ref["lag_wind"].fillna(7), side="right")
    develop = frame.loc[frame["target_year"].eq(2021), "lag_wind"].to_numpy().reshape(-1, 24)
    categories = np.searchsorted([4, 7, 10, 13], develop[np.isfinite(develop).all(axis=1)], side="right")
    severity = true[categories].mean(axis=1)
    high = categories[np.argsort(severity)[-(len(severity) // 3) :]]
    if len(high) < 30:
        raise ValueError("Insufficient wind-regime bank")
    return true, reference_guides, available, categories, high


def fixed_reference(rng, case, truth, guide, mask):
    _, base = synthetic_series(rng, case, 0, N, 0, {"kind": "null"})
    raw = np.abs(base[mask]) * truth[guide[mask]]
    date = (np.arange(N) // 24)[mask]
    fallback = np.tile(np.quantile(raw, [0.5, 0.9]), (5, 1))
    fitted = estimate(raw, date, guide[mask], fallback, 5)[:, 1]
    return fitted, (np.sort(raw), np.sort(raw / fitted[guide[mask]]))


def scores(path, mask, labels, true, fitted, references):
    signed = np.where(mask, path * true[labels], np.nan)
    return np.column_stack(
        (observed_paths(references[0], signed)[:, 0], observed_paths(references[1], signed / fitted[labels])[:, 0])
    )


def sample(rng, case, typical, severe, mask_bank, kind):
    phase = int(rng.integers(24))
    alternative = {"kind": "scale", "tau": TAU, "magnitude": 1.5} if kind == "scale" else {"kind": "null"}
    _, path = synthetic_series(rng, case, 0, H, phase, alternative)
    mask = sample_mask(rng, mask_bank, H, phase)
    days = (H + phase + 23) // 24
    categories = tuple(
        bank[rng.integers(len(bank), size=days)].ravel()[phase : phase + H] for bank in (typical, severe)
    )
    return path, mask, categories


def evaluate(job):
    case, reference_id, train_count, null_count, power = job
    scenario = ("kel_garch", "pen_garch").index(case["name"])
    truth, guide, mask, typical, severe = context_banks(case)
    mask_bank = read_bank(case["mask_bank"])
    rng = np.random.default_rng(np.random.SeedSequence([BASE_SEED, scenario, reference_id, 0]))
    q90, refs = fixed_reference(rng, case, truth, guide, mask)
    rng = np.random.default_rng(np.random.SeedSequence([BASE_SEED, scenario, reference_id, 1]))
    train = np.empty((train_count, 2))
    for rep in range(train_count):
        path, present, labels = sample(rng, case, typical, severe, mask_bank, "null")
        train[rep] = scores(path, present, labels[0], truth, q90, refs).max(axis=0)
    order = np.floor(LEVELS * (train_count + 1)).astype(int)
    limits = np.sort(train, axis=0)[-order]
    result = []
    for i, (kind, repeats) in enumerate((("null", null_count), ("scale", power))):
        rng = np.random.default_rng(np.random.SeedSequence([BASE_SEED, scenario, reference_id, i + 2]))
        alarm = np.full((repeats, 2, len(LEVELS), 2), H, dtype=np.int16)
        for rep in range(repeats):
            path, present, labels = sample(rng, case, typical, severe, mask_bank, kind)
            for context, bins in enumerate(labels):
                values = scores(path, present, bins, truth, q90, refs)
                crossed = values[:, None, :] > limits[None, :, :]
                alarm[rep, context] = np.where(crossed.any(axis=0), crossed.argmax(axis=0), H)
        tau = 0 if kind == "null" else TAU
        for j, context in enumerate(("typical", "high_wind_risk")):
            for k, q in enumerate(LEVELS):
                for channel, method in enumerate(("rank_raw", "rank_context")):
                    first = alarm[:, j, k, channel]
                    valid = (tau <= first) & (first < H)
                    found = int(valid.sum())
                    result.append(
                        {
                            "case": case["name"],
                            "reference": reference_id,
                            "mode": kind,
                            "context": context,
                            "method": method,
                            "q": q,
                            "found": found,
                            "n": repeats,
                            "fraction": found / repeats,
                            "upper": float(beta.ppf(0.95, found + 1, repeats - found)) if found < repeats else 1.0,
                            "premature": int((first < tau).sum()),
                            "delay": float(np.median(first[valid] - tau)) if found and tau else None,
                            "normal_mean_scale": float(truth[typical].mean()),
                            "changed_mean_scale": float(truth[severe].mean()),
                        }
                    )
    print(case["name"], reference_id, "done", flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    config = json.loads((E04 / "design-development.json").read_text(encoding="utf-8"))
    cases = [point for point in config["scenarios"] if point["name"] in {"kel_garch", "pen_garch"}]
    counts = (1000, 100, 20) if args.smoke else (20000, 30000, 1000)
    jobs = [(case, replicate, *counts) for case in cases for replicate in range(1 if args.smoke else 4)]
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        frame = pd.DataFrame(record for rows in executor.map(evaluate, jobs) for record in rows)
    target = output / ("smoke.csv" if args.smoke else "wind-context.csv")
    frame.to_csv(target, index=False)


if __name__ == "__main__":
    main()
