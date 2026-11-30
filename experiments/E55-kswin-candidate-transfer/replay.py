"""Apply the same phase evidence and hourly rank to stock KSWIN candidates."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from native_replay import E48, SEEDS, SETTINGS, load_or_run
from scipy.stats import ks_2samp

HERE = Path(__file__).resolve().parent
E53 = runpy.run_path(str(HERE.parent / "E53-tp3-phase-duration/replay.py"), run_name="duration")
E52, E51, E49 = (E53[key] for key in ("E52", "E51", "E49"))
E50 = E52["E50"]
HOUR, STEP = E52["HOUR"], E52["STEP"]


def normalize_residual(distance, score, allowed, development):
    learn = allowed & development & np.isfinite(distance)
    split = np.median(score[learn]) if learn.any() else np.nan
    lower, upper = learn & (score <= split), learn & (score > split)
    if min(lower.sum(), upper.sum()) < 19:
        return np.full(len(distance), np.nan), {"development_counts": [int(lower.sum()), int(upper.sum())]}
    normalized, details = E50["normalize"](distance[:, None], score, allowed & np.isfinite(distance), development)
    return normalized[:, 0], details


def combine(residual, duration, development):
    present = [np.isfinite(values[development]).any() for values in (residual, duration)]
    if all(present):
        scores, scales = E53["combine"](residual, duration, development)
        return scores, scales.tolist()
    if not any(present):
        return np.full(len(duration), np.nan), [None, None]
    available = residual if present[0] else duration
    scale = max(0.01, float(np.nanquantile(available[development], 0.9)))
    return available / scale, [scale if present[0] else None, scale if present[1] else None]


def smoke():
    slots = np.array([0, 0, 1, 2, 3])
    allowed, bank = np.ones(4, bool), np.array([True, True, True, False])
    native = np.array([2.0, 3.0, 2.5, 3.0, 4.5])
    _, tail = E49["bank_and_tails"](native, slots, allowed, bank)
    _, transformed = E49["bank_and_tails"](5 + np.exp(native), slots, allowed, bank)
    np.testing.assert_array_equal(tail, transformed)
    residual, _ = normalize_residual(native, native, np.ones(5, bool), np.ones(5, bool))
    assert np.isnan(residual).all()
    joint, scales = combine(residual, native, np.ones(5, bool))
    np.testing.assert_array_equal(joint, native / scales[1])
    no_evidence, _ = combine(residual, residual, np.ones(5, bool))
    assert np.isnan(no_evidence).all()


def summarize(pressure, ticks, events, indices, score, seed, residual, ages, duration_seconds, profile_seconds):
    flags = np.zeros(len(pressure), bool)
    flags[indices] = True
    hours = E48["hours_table"](pressure, flags, np.isfinite(pressure), events).rename(
        columns={"scored_bins": "native_updates"}
    )
    slots = indices // HOUR
    allowed = np.r_[False, hours.covered.to_numpy()[:-1]]
    roles = hours.role.to_numpy()[slots]
    development, bank_role = roles == "development", hours.role.eq("bank").to_numpy()
    candidate_started = perf_counter()
    residual_distance = E49["check_distance"](residual, indices)
    phase, normalization = normalize_residual(residual_distance, score, allowed[slots], development)
    duration, visible, _ = E53["at_candidates"](ages, indices)
    duration[~allowed[slots]] = np.nan
    joint, scales = combine(phase, duration, development)
    candidate_seconds = perf_counter() - candidate_started
    phase_available, duration_available = np.isfinite(phase), np.isfinite(duration)
    candidate = pd.DataFrame(
        {
            "index": indices,
            "time": ticks[indices] + STEP,
            "role": roles,
            "native_score": score,
            "known_age_bins": visible,
            "status": np.select(
                [phase_available & duration_available, phase_available, duration_available],
                ["both", "residual", "duration"],
                default="unavailable",
            ),
        }
    )
    inputs = {
        "native_rank": np.where(allowed[slots], score, np.nan),
        "residual": phase,
        "duration": duration,
        "joint": joint,
    }
    totals = [E48["load_summary"](hours).query("role == 'test'").assign(method="native")]
    hits = [E48["event_summary"](pressure, flags, ticks + STEP, events).assign(method="native")]
    banks, rank_seconds = [], 0.0
    stat_size = SETTINGS["stat_size"]
    native_ceiling = float(-np.log10(ks_2samp(np.zeros(stat_size), np.ones(stat_size)).pvalue))
    for name, statistic in inputs.items():
        started = perf_counter()
        bank, tail = E49["bank_and_tails"](statistic, slots, allowed, bank_role)
        rank_seconds += perf_counter() - started
        candidate[f"statistic_{name}"] = statistic
        candidate[f"tail_{name}"] = tail
        banks.append(
            {
                "method": name,
                "hours": len(bank),
                "nonempty_hours": int(np.isfinite(bank).sum()),
                "minimum_tail": 1 / (len(bank) + 1),
                "kswin_ceiling": native_ceiling if name == "native_rank" else None,
                "hours_at_kswin_ceiling": int((bank == native_ceiling).sum()) if name == "native_rank" else None,
                "tail_at_kswin_ceiling": (1 + int((bank >= native_ceiling).sum())) / (1 + len(bank))
                if name == "native_rank"
                else None,
            }
        )
        for summary, event in E49["summarize"](pressure, hours, indices, flags, tail, name, ticks + STEP, events):
            totals.append(summary)
            hits.append(event)
    path = HERE / f"results/{seed}"
    candidate.to_csv(path / "candidates.csv", index=False)
    hours.to_csv(path / "hours.csv", index=False)
    pd.DataFrame(banks).to_csv(path / "banks.csv", index=False)
    results = pd.concat(totals, ignore_index=True)
    outcomes = pd.concat(hits, ignore_index=True)
    results.to_csv(path / "summary.csv", index=False)
    outcomes.to_csv(path / "events.csv", index=False)
    data = {
        "normalization": normalization,
        "combined_scales_residual_duration": scales,
        "age_profile_seconds": duration_seconds,
        "residual_profile_seconds": profile_seconds,
        "candidate_seconds": candidate_seconds,
        "four_ranks_seconds": rank_seconds,
    }
    (path / "calibration.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    return results, outcomes


def plot(data):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = {
        "native": "Штатный KSWIN",
        "native_rank": "Ранг скора KSWIN",
        "residual": "Остаток по фазе",
        "duration": "Длительность фазы",
        "joint": "Совместная надстройка",
    }
    _, axes = plt.subplots(1, len(data), figsize=(10.6, 4.0), sharey=True, squeeze=False, layout="constrained")
    for ax, (seed, (summary, events)) in zip(axes[0], data.items(), strict=True):
        chosen = summary.seed.eq(E48["SEEDS"][0]) & (summary.level.eq(0.05) | summary.method.eq("native"))
        rates = summary.loc[chosen].set_index("method").loc[list(labels)]
        chosen_events = events.level.eq(0.05) | events.method.eq("native")
        detections = (
            events.loc[chosen_events].groupby("method").early_flags.apply(lambda values: int((values > 0).sum()))
        )
        share = 100 * rates.flagged_proxy_hours / rates.proxy_hours
        bars = ax.barh(list(labels.values()), share, color=["#667d91"] * 4 + ["#326e64"])
        ax.bar_label(
            bars,
            labels=[f"{share[m]:.1f}% · {detections[m]}/3".replace(".", ",") for m in labels],
            padding=4,
            fontsize=8,
        )
        ax.set(
            title=f"Сид KSWIN {seed}", xlabel="Покрытые прокси-часы с флагом, %", xlim=(0, max(10, share.max() * 1.4))
        )
        ax.grid(axis="x", alpha=0.2)
    axes[0, 0].invert_yaxis()
    axes[0, 0].figure.savefig(HERE / "results/kswin-transfer.png", facecolor="white", dpi=160)
    plt.close(axes[0, 0].figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    pressure, mode, events = E48["load"](False)
    ticks = pd.date_range(E48["START"], periods=len(pressure), freq=STEP)
    started = perf_counter()
    residual = E52["innovations"](pressure, mode, ticks, E48["FIT_END"])[:, 2]
    profile_seconds = perf_counter() - started
    started = perf_counter()
    cutoff = (E48["FIT_END"] - E48["START"]) // STEP
    age, _ = E51["phases"](mode)
    ages = E53["duration_series"](mode, age, E53["training_phases"](mode[:cutoff]))
    duration_seconds = perf_counter() - started
    results = {}
    for seed in SEEDS if args.seed is None else (args.seed,):
        indices, score, _ = load_or_run(pressure, seed)
        results[seed] = summarize(
            pressure, ticks, events, indices, score, seed, residual, ages, duration_seconds, profile_seconds
        )
    plot(results)


if __name__ == "__main__":
    main()
