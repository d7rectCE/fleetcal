"""Compare three causal likelihood scans with the same renewal and risk budget."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
E65 = runpy.run_path(str(HERE.parent / "E65-daily-scale-fleet" / "replay.py"))
HOURS, WARM, DURATION, PHI, SCALES = (E65[key] for key in ("HOURS", "WARM", "DURATION", "PHI", "SCALES"))
fleet_paths = E65["fleet_paths"]
log_density = E65["log_density"]
strict_threshold = E65["strict_threshold"]
first_crossing = E65["first_crossing"]
summarize = E65["summarize"]
plt = E65["plt"]
SEEDS = ((76601, 76602, 76603), (76611, 76612, 76613))
NAMES = ("full12", "sum", "max")
LEVEL = 0.021


def scans(paths, scale):
    current = paths[:, -HOURS:]
    previous = paths[:, -HOURS - 1 : -1]
    innovations = current - PHI * previous
    null = log_density(innovations, scale)
    begin = log_density(current / 2 - PHI * previous, scale) - null - np.log(2)
    ongoing = log_density(innovations / 2, scale) - null - np.log(2)
    prefix = np.pad(np.cumsum(ongoing, axis=1), ((0, 0), (1, 0)))

    maximum = begin.copy()
    total = begin.copy()
    full = np.full_like(begin, -np.inf)
    for length in range(2, DURATION + 1):
        stop = HOURS - length + 1
        values = begin[:, :stop] + prefix[:, length:] - prefix[:, 1 : stop + 1]
        np.maximum(maximum[:, length - 1 :], values, out=maximum[:, length - 1 :])
        np.logaddexp(total[:, length - 1 :], values, out=total[:, length - 1 :])
    full[:, DURATION - 1 :] = values
    return {"full12": full, "sum": total, "max": maximum}


def evaluate(seeds, bank_size, test_size, alt_size):
    train = fleet_paths(seeds[0], bank_size)
    test = fleet_paths(seeds[1], test_size)
    alt = test[:alt_size].copy()
    starts = np.random.default_rng(seeds[2]).integers(0, HOURS - DURATION + 1, size=alt_size)
    positions = WARM + starts[:, None] + np.arange(DURATION)
    alt[np.arange(alt_size)[:, None, None], np.arange(2)[None, :, None], positions[:, None, :]] *= 2

    rows = {name: [] for name in NAMES}
    for k, scale in enumerate(SCALES):
        bank_scores = scans(train[:, k], scale)
        null_scores = scans(test[:, k], scale)
        alt_scores = scans(alt[:, k], scale)
        for name in NAMES:
            maxima = bank_scores[name].max(axis=1)
            threshold = float(strict_threshold(np.sort(maxima), LEVEL))
            rows[name].append(
                (
                    maxima,
                    threshold,
                    first_crossing(null_scores[name], threshold),
                    first_crossing(alt_scores[name], threshold),
                )
            )

    result = {"seeds": seeds, "methods": {}}
    raw = {"starts": starts}
    for name in NAMES:
        bank, cut, null, changed = zip(*rows[name])
        null = np.column_stack(null)
        changed = np.column_stack(changed)
        result["methods"][name] = summarize(null, changed, starts, cut)
        raw[f"{name}_null"] = null
        raw[f"{name}_alt"] = changed
        raw[f"{name}_bank"] = np.column_stack(bank)
    return result, raw


def small_checks():
    paths = fleet_paths(76600, 2)[:, 0]
    scores = scans(paths, SCALES[0])
    assert np.isneginf(scores["full12"][:, : DURATION - 1]).all()
    np.testing.assert_allclose(scores["max"], E65["likelihood"](paths, SCALES[0]))
    assert np.all(scores["sum"] >= scores["max"])
    for endpoint in (DURATION - 1, HOURS - 1):
        segment = paths[:, WARM + endpoint - DURATION : WARM + endpoint + 1]
        adjusted = segment.copy()
        adjusted[:, 1:] /= 2
        lr = log_density(adjusted[:, 1:] - PHI * adjusted[:, :-1], SCALES[0])
        lr -= log_density(segment[:, 1:] - PHI * segment[:, :-1], SCALES[0])
        np.testing.assert_allclose(scores["full12"][:, endpoint], lr.sum(axis=1) - DURATION * np.log(2))
    future = paths.copy()
    future[:, WARM + 16 :] *= 2
    future_scores = scans(future, SCALES[0])
    for name in NAMES:
        np.testing.assert_array_equal(scores[name][:, :16], future_scores[name][:, :16])


def plot(rows, path):
    labels = {"full12": "Полное окно", "sum": "Сумма", "max": "Максимум"}
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 3.3), layout="constrained")
    for index, name in enumerate(NAMES):
        records = [row["methods"][name] for row in rows]
        x = np.arange(1, 3) + (index - 1) * 0.16
        axes[0].scatter(x, [r["global_null"]["upper95"] for r in records], label=labels[name])
        axes[1].scatter(x, [100 * min(a["timely"]["ci95"][0] for a in r["both_changed"]) for r in records])
    axes[0].axhline(0.05, linestyle="--", color="#75848d")
    axes[1].axhline(60, linestyle="--", color="#75848d")
    axes[0].set(title="Верхняя граница E[V]", ylabel="Ложные адреса за сутки")
    axes[1].set(title="Нижняя граница обнаружения", ylabel="Доля в срок, %")
    for axis in axes:
        axis.set(xticks=[1, 2], xlabel="Когорта", xlim=(0.5, 2.5))
    axes[0].legend(fontsize=8)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    small_checks()
    if args.smoke:
        for size in (59, 119, 199):
            row, _ = evaluate(SEEDS[0], size, 80, 25)
            json.dumps(row, allow_nan=False)
        print("Smoke passed.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    rows, arrays = [], {}
    for index, seeds in enumerate(SEEDS, start=1):
        row, raw = evaluate(seeds, 9999, 24000, 6000)
        rows.append(row)
        arrays.update({f"cohort_{index}_{k}": v for k, v in raw.items()})
    plot(rows, out / "comparison.png")
    np.savez_compressed(out / "paths.npz", **arrays)
    (out / "summary.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(rows, allow_nan=False))


if __name__ == "__main__":
    main()
