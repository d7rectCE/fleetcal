"""Evaluate a fitted joint calibration on fixed synthetic references."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from evaluation import final_bh, proportion_upper, summarize_park
from joint import JointNull, bootstrap_joint, first_hits, fit_joint, thresholds, traces
from panels import add_scale_shift, sample_panel_mask

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
DATA = ROOT.parent / "E03-scada-residuals" / "results"
N, H, TAU = 2000, 720, 72
MARGIN = 2
POLICIES = ("raw", "centered", "dual", "bh")


def mask_bank(site):
    masks = []
    for path in sorted(DATA.glob(site + "_*.csv.gz")):
        data = pd.read_csv(path, usecols=["target_year", "healthy_soft"])
        masks.append(data.loc[data["target_year"] == 2021, "healthy_soft"].to_numpy())
    matrix = np.column_stack(masks)
    if matrix.shape[0] != 8760:
        raise ValueError("Each turbine needs a UTC mask for the development year")
    return matrix.reshape(-1, 24, matrix.shape[1])


def build_truth(site, count):
    kelmarsh = site == "Kelmarsh"
    return JointNull(
        phi=np.linspace(0.03, 0.08, count) if kelmarsh else np.linspace(0.12, 0.25, count),
        alpha=np.full(count, 0.20 if kelmarsh else 0.25),
        beta=np.full(count, 0.70 if kelmarsh else 0.65),
        loadings=np.linspace(0.78 if kelmarsh else 0.85, 0.95 if kelmarsh else 0.98, count),
        location=np.linspace(0.04, 0.14, count) if kelmarsh else np.linspace(-0.03, 0.06, count),
        scale=np.linspace(0.085, 0.13, count) if kelmarsh else np.linspace(0.11, 0.16, count),
        df=4,
    )


def evaluate(site, seed, bootstrap_count, repeats, score, fit_individual):
    bank = mask_bank(site)
    count = bank.shape[2]
    minimum = (count + 1) // 2
    families = np.random.SeedSequence([seed, count, 81003]).spawn(3)
    reference_rng, bootstrap_rng, rng = (np.random.default_rng(child) for child in families)
    truth = build_truth(site, count)
    ref_mask = sample_panel_mask(reference_rng, bank, N, 0)
    reference = np.where(ref_mask, truth.sample(reference_rng, N), np.nan)
    calibrated = fit_joint(reference, fit_individual)
    maxima, common_maxima = bootstrap_joint(bootstrap_rng, calibrated, ref_mask, 0, H, bootstrap_count, minimum, score)
    threshold = thresholds(maxima, 0.05 / (count * MARGIN))
    dual_threshold = thresholds(maxima[:, 1], 0.04 / (count * MARGIN))
    global_threshold = thresholds(common_maxima, 0.01 / MARGIN)
    null_correlation = pd.DataFrame(np.abs(reference)).corr().to_numpy()
    observed_dependence = np.nanmedian(null_correlation[np.triu_indices(count, 1)])
    results = []
    for fraction in (0, 0.10, 0.60, 1.0):
        affected = int(np.ceil(count * fraction))
        indices = np.full((len(POLICIES), repeats, count), H, dtype=np.int16)
        alarm = np.full(repeats, H, dtype=np.int16)
        changed = np.zeros((repeats, count), dtype=bool)
        for rep in range(repeats):
            changed[rep, rng.choice(count, size=affected, replace=False)] = True
            signed = add_scale_shift(truth.sample(rng, H), changed[rep], TAU, 1.5, truth.location)
            mask = sample_panel_mask(rng, bank, H, N % 24)
            local, common = traces(reference, np.where(mask, signed, np.nan), score, minimum)
            indices[0, rep] = first_hits(local[0], threshold[0])
            indices[1, rep] = first_hits(local[1], threshold[1])
            indices[2, rep] = first_hits(local[1], dual_threshold)
            decisions, _ = final_bh(local[0].max(axis=0), maxima[:, 0], 0.05, MARGIN)
            indices[3, rep, decisions] = H - 1
            alarm[rep] = int(first_hits(common[:, None], global_threshold)[0])
        for i, name in enumerate(POLICIES):
            row = {
                "site": site,
                "reference_seed": seed,
                "k": count,
                "affected": affected,
                "mode": name,
                "reference_absolute_corr": observed_dependence,
                **summarize_park(indices[i], changed, H, TAU, count - affected),
            }
            if name == "dual":
                hit = (alarm >= TAU) & (alarm < H) if affected else alarm < H
                row["common_fraction"] = hit.mean()
                if not affected:
                    row["common_false_upper"] = proportion_upper(int(hit.sum()), repeats, 0.025)
                    row["total_false_including_common"] = row["expected_false"] + hit.mean()
            results.append(row)
        print(site, seed, affected, "done", flush=True)
    return results


def write_report(metrics, folder):
    lines = [
        "# E05C. Совместная калибровка и календарные пропуски",
        "",
        "Числа условны на двух закреплённых опорах для каждого K. Столбцы содержат диапазон точечных оценок.",
        "",
        "| Парк | K | Изменилось | Политика | E[V] | Доля найденных | Общая тревога |",
        "|---|---:|---:|---|---|---|---|",
    ]
    for (site, count, changed, mode), group in metrics.groupby(["site", "k", "affected", "mode"]):
        display = []
        for name in ["expected_false", "detection_fraction", "common_fraction"]:
            column = group[name].dropna()
            display.append(f"{column.min():.3f}–{column.max():.3f}" if len(column) else "—")
        lines.append(f"| {site} | {count} | {changed} | {mode} | " + " | ".join(display) + " |")
    lines.extend(
        [
            "",
            "Общая тревога в здоровом парке — частота ложного общего сигнала. В остальных строках — доля своевременных сигналов.",
            "Для BH приводится закрывающее решение. Научная приёмка по итогам поискового пилота не выполняется.",
            "Если изменились все модели, V=0 по определению. Смысл этой ячейки — обнаружение общего ухудшения.",
            "",
        ]
    )
    folder.mkdir(exist_ok=True)
    (folder / "JOINT-REPLAY.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(E04))
    from model import fit_null, score_paths

    def score(standardized_loss):
        return score_paths(standardized_loss, 168, 0.8, 0.25)[:, 0]

    bootstrap, repeats = (255, 25) if args.smoke else (4095, 1200)
    results = []
    for site in ("Kelmarsh", "Penmanshiel"):
        for seed in (202611210801, 202611210802):
            results.extend(evaluate(site, seed, bootstrap, repeats, score, fit_null))
    folder = ROOT / ("smoke" if args.smoke else "results")
    folder.mkdir(exist_ok=True)
    metrics = pd.DataFrame(results)
    metrics.to_csv(folder / "joint-replay.csv", index=False)
    write_report(metrics, folder if args.smoke else ROOT / "report")


if __name__ == "__main__":
    main()
