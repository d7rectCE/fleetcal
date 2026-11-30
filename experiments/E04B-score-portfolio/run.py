"""Screen robust scores on matched correlated null and power trajectories."""

import argparse
import json
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
H, TAU = 720, 72
LEVELS = np.array([0.0005, 0.005, 0.01, 0.025])
LABELS = ("raw_025", "raw_010", "log_025", "log_010", "clip_010", "rank_010", "log_and_raw")
KS = np.array([0.25, 0.10, 0.25, 0.10, 0.10, 0.10])


def statistics(config):
    ref = pd.read_csv(E04 / config["mask_bank"], usecols=["target_year", "healthy_soft", "loss_healthy_soft"])
    first = ref.loc[ref["target_year"].eq(2020)].iloc[:2000]
    losses = first.loc[first["healthy_soft"], "loss_healthy_soft"].dropna().to_numpy()
    available = ref.loc[ref["target_year"].eq(2021), "healthy_soft"].to_numpy(dtype=bool).reshape(-1, 24)
    median, cutoff = np.quantile(losses, [0.5, 0.95])
    sorted_loss = np.sort(losses)
    z = transform(losses, median, cutoff, sorted_loss)
    return sorted_loss, available, median, cutoff, z.mean(axis=0), z.std(axis=0)


def transform(loss, median, cutoff, sorted_loss):
    log = np.log1p(loss / median)
    rank = np.searchsorted(sorted_loss, loss, side="right") / len(sorted_loss)
    return np.column_stack([loss, loss, log, log, np.minimum(loss, cutoff), rank])


@nb.njit(cache=True)
def trajectories(z, observed):
    out = np.empty_like(z)
    state = np.zeros(z.shape[1])
    for hour in range(len(z)):
        for score in range(z.shape[1]):
            if observed[hour]:
                state[score] = max(0.0, state[score] + z[hour, score] - KS[score])
            out[hour, score] = state[score]
    return out


def sample(rng, config, mode, pack, utilities):
    synthetic_series, sample_mask = utilities
    sorted_loss, bank, median, cutoff, mean, spread = pack
    phase = int(rng.integers(24))
    change = {"kind": "scale", "magnitude": 1.5, "tau": TAU} if mode == "scale" else {"kind": "null"}
    _, signed = synthetic_series(rng, config, 0, H, phase, change)
    if mode == "ramp":
        healthy_center = config["unit_sd"] * config["location"]
        multiplier = 1 + 0.5 * np.minimum(1.0, np.arange(1, H - TAU + 1) / 168)
        signed[TAU:] = healthy_center + multiplier * (signed[TAU:] - healthy_center)
    loss = np.abs(signed)
    if mode == "rare":
        places = rng.choice(np.arange(TAU, H), size=5, replace=False)
        loss[places] += 0.5 * sorted_loss.mean() * (H - TAU) / 5
    mask = sample_mask(rng, bank, H, phase)
    return trajectories((transform(loss, median, cutoff, sorted_loss) - mean) / spread, mask)


def joined(values, weight):
    combined = np.maximum(values[..., 0] / weight[0], values[..., 3] / weight[1])
    return np.concatenate((values, combined[..., None]), axis=-1)


def thresholds(train):
    descending = np.sort(train, axis=0)[::-1]
    indices = np.floor(LEVELS * (len(train) + 1)).astype(int) - 1
    limits = np.full((len(LEVELS), train.shape[1]), np.inf)
    limits[indices >= 0] = descending[indices[indices >= 0]]
    return limits


def estimate(hits, mode, config):
    result = []
    count = len(hits)
    needed = 0 if mode == "null" else TAU
    for level, q in enumerate(LEVELS):
        for index, label in enumerate(LABELS):
            values = hits[:, level, index]
            timely = (values >= needed) & (values < H)
            successes = timely.sum()
            lower = beta.ppf(0.025, successes, count - successes + 1) if successes else 0.0
            upper = beta.ppf(0.975, successes + 1, count - successes) if successes < count else 1.0
            result.append(
                {
                    "case": config["name"],
                    "mode": mode,
                    "q": q,
                    "score": label,
                    "n": count,
                    "found": successes,
                    "fraction": successes / count,
                    "lower": lower,
                    "upper": upper,
                    "premature": int((values < needed).sum()),
                    "median_delay": np.median(values[timely] - needed) if successes and mode != "null" else np.nan,
                }
            )
    return result


def evaluate(config, scenario, sample_count, power_count, utilities):
    pack = statistics(config)
    training_rng = np.random.default_rng(np.random.SeedSequence([202611210901, scenario]))
    train = np.stack([sample(training_rng, config, "null", pack, utilities).max(axis=0) for _ in range(sample_count)])
    weight = np.maximum(np.quantile(train[:, [0, 3]], 0.95, axis=0), 1e-9)
    cuts = thresholds(joined(train, weight))
    records = []
    for i, mode in enumerate(("null", "scale", "ramp", "rare")):
        rng = np.random.default_rng(np.random.SeedSequence([202611210902 + i, scenario]))
        count = sample_count if mode == "null" else power_count
        hits = np.full((count, len(LEVELS), len(LABELS)), H, dtype=np.int16)
        for trial in range(count):
            path = joined(sample(rng, config, mode, pack, utilities), weight)
            crossing = path[:, None, :] > cuts[None, :, :]
            hits[trial] = np.where(crossing.any(axis=0), crossing.argmax(axis=0), H)
        records.extend(estimate(hits, mode, config))
        print(config["name"], mode, count, flush=True)
    return records


def write_report(table, path):
    main = table.loc[table["q"].isin([0.005, 0.01])]
    wide = main.pivot_table(index=["case", "q", "score"], columns="mode", values="fraction")
    lines = [
        "# E04B. Скоры на опоре и независимых траекториях",
        "",
        "Нулевые пороги обучены на известном генераторе. Числа диагностические и условны на зафиксированной опоре.",
        "",
        "| Сценарий | q | Скор | Нулевой уровень | Рост масштаба | Постепенный рост | Редкие потери |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for index, row in wide.iterrows():
        case, q, name = index
        lines.append(
            f"| {case} | {q} | {name} | {row['null']:.4f} | {row['scale']:.1%} | {row['ramp']:.1%} | {row['rare']:.1%} |"
        )
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(E04))
    from scenarios import sample_mask, synthetic_series

    sample_count, power = (100, 20) if args.smoke else (40000, 1600)
    config = json.loads((E04 / "design-development.json").read_text())
    cases = [x for x in config["scenarios"] if x["name"] in {"kel_garch", "pen_garch"}]
    rows = []
    for idx, case in enumerate(cases):
        rows.extend(evaluate(case, idx, sample_count, power, (synthetic_series, sample_mask)))
    table = pd.DataFrame(rows)
    directory = ROOT / ("smoke" if args.smoke else "results")
    directory.mkdir(exist_ok=True)
    table.to_csv(directory / "scores.csv", index=False)
    write_report(table, (directory if args.smoke else ROOT / "report") / "REPORT.md")


if __name__ == "__main__":
    main()
