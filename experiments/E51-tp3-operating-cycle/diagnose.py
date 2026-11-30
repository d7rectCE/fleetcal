"""Describe operating phases and test chronological TP3 forecast profiles."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
E48 = runpy.run_path(str(ROOT.parent / "E48-metropt-pressure-native/replay.py"), run_name="pressure_baseline")
SEEDS = (75100, 75101)
PROFILES = {
    "persistence": [],
    "level": ["level"],
    "phase": ["level", "mode", "age"],
    "phase_clock": ["level", "mode", "age", "clock"],
}


def phases(mode):
    known = mode >= 0
    transition = np.r_[False, known[:-1] & known[1:] & (mode[1:] != mode[:-1])]
    tick = np.arange(len(mode))
    started = np.maximum.accumulate(np.where(transition, tick, -1))
    interrupted = np.maximum.accumulate(np.where(~known, tick, -1))
    return np.where(started > interrupted, tick - started + 1, -1), transition


def smoke():
    mode = np.array([-1, 1, 1, 2, 2, -1, 1, 1, 2, 1])
    age, starts = phases(mode)
    np.testing.assert_array_equal(age, [-1, -1, -1, 1, 2, -1, -1, -1, 1, 1])
    np.testing.assert_array_equal(np.flatnonzero(starts), [3, 8, 9])
    changed = mode.copy()
    changed[4:] = 8
    np.testing.assert_array_equal(phases(changed)[0][:4], age[:4])
    dated = pd.DataFrame({"day": [0] * 116 + [1, 2, 3, 4], "delta": [1.0] * 120, "level": 0})
    assert len(fit_profile(dated, ["level"])) == 1
    assert fit_profile(dated.iloc[:-1], ["level"]).empty


def phase_table(x, mode, age, switches, ticks):
    start, end = np.flatnonzero(switches)[:-1], np.flatnonzero(switches)[1:]
    valid = (age[end - 1] == end - start) & ((ticks[start] < E48["FIT_END"]) == (ticks[end] < E48["FIT_END"]))
    start, end = start[valid], end[valid]
    return pd.DataFrame(
        {
            "start": ticks[start],
            "end_exclusive": ticks[end],
            "mode": mode[start],
            "seconds": (end - start) * 10,
            "first_pressure": x[start],
            "last_pressure": x[end - 1],
            "pressure_change": x[end - 1] - x[start],
            "role": np.where(ticks[start] < E48["FIT_END"], "development", "test"),
        }
    )


def frame_for(x, mode, age, ticks):
    time = ticks[1:]
    age_code = np.select([age[:-1] < 0, age[:-1] <= 3, age[:-1] <= 12], [-1, 0, 1], default=2)
    level = np.floor(x[:-1] / 0.5)
    return pd.DataFrame(
        {
            "time": time,
            "day": time.normalize(),
            "level": level,
            "mode": mode[:-1],
            "age": age_code,
            "clock": time.hour // 6,
            "delta": np.diff(x),
        }
    )


def fit_profile(training, keys):
    if not keys:
        return list(training.delta.quantile([0.05, 0.5, 0.95]))
    groups = training.groupby(keys, sort=True)
    fits = groups.delta.quantile([0.05, 0.5, 0.95]).unstack()
    fits.columns = ["lo", "center", "hi"]
    counts = groups.agg(bins=("delta", "size"), days=("day", "nunique"))
    fits = fits.join(counts)
    supported = (fits.bins >= 120) & (fits.days >= 5)
    if "age" in keys:
        supported &= (fits.index.get_level_values("age") >= 0) & (fits.index.get_level_values("mode") >= 0)
    return fits[supported]


def losses(test, fit, keys):
    if keys:
        frame = test.join(fit[["lo", "center", "hi"]], on=keys)
    else:
        lo, _, hi = fit
        frame = test.assign(lo=lo, center=0.0, hi=hi)
    x = frame.delta.to_numpy()
    residual = x - frame.center.to_numpy()
    low = x - frame.lo.to_numpy()
    high = x - frame.hi.to_numpy()
    available = np.isfinite(residual)
    pinball = (np.maximum(0.05 * low, -0.95 * low) + np.maximum(0.95 * high, -0.05 * high)) / 2
    pinball[~available] = np.nan
    return pd.DataFrame(
        {
            "day": frame.day,
            "residual": residual,
            "absolute": np.abs(residual),
            "quantile_loss": pinball,
            "lower": (low < 0) & available,
            "upper": (high > 0) & available,
        }
    )


def physical_acf(x, lag):
    valid = np.isfinite(x)
    gaps = np.r_[0, np.cumsum(~valid)]
    paired = gaps[lag + 1 :] == gaps[: -(lag + 1)]
    return float(np.corrcoef(x[:-lag][paired], x[lag:][paired])[0, 1])


def pair_result(model, base, first, second):
    ready = first.absolute.notna()
    common = ready & second.absolute.notna()
    weeks = first.day.dt.to_period("W-SUN")
    sums = pd.DataFrame({"new": first.absolute[common], "base": second.absolute[common]}).groupby(weeks[common]).sum()
    values = sums.to_numpy()
    low, high = [], []
    for seed in SEEDS:
        indices = np.random.default_rng(seed).integers(0, len(values), (4000, len(values)))
        samples = values[indices].sum(axis=1)
        left, right = np.quantile(1 - samples[:, 0] / samples[:, 1], [0.025, 0.975])
        low.append(float(left))
        high.append(float(right))
    return {
        "model": model,
        "alternative": base,
        "paired": int(common.sum()),
        "base_available": int(second.absolute.notna().sum()),
        "relative_coverage": float(common.sum() / second.absolute.notna().sum()),
        "mae_model": float(first.loc[common, "absolute"].mean()),
        "mae_base": float(second.loc[common, "absolute"].mean()),
        "mae_gain": float(1 - values[:, 0].sum() / values[:, 1].sum()),
        "gain_low_75100": low[0],
        "gain_high_75100": high[0],
        "gain_low_75101": low[1],
        "gain_high_75101": high[1],
        "quantile_loss_model": float(first.loc[common, "quantile_loss"].mean()),
        "quantile_loss_base": float(second.loc[common, "quantile_loss"].mean()),
    }


def plot(table, x, mode, ticks, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(9.6, 6.2), layout="constrained")
    choose = (ticks >= pd.Timestamp("2022-01-15 06:00")) & (ticks < pd.Timestamp("2022-01-15 08:00"))
    ax = axes[0]
    ax.plot(ticks[choose], x[choose], color="#203b55", lw=1.1, label="TP3")
    for value, color in ((1, "#e4ae63"), (2, "#83baba")):
        ax.fill_between(
            ticks[choose],
            0,
            1,
            where=mode[choose] == value,
            transform=ax.get_xaxis_transform(),
            color=color,
            alpha=0.18,
            label=f"Код {value}",
        )
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.set(ylabel="Давление, бар", title="15 января · пример наблюдаемого цикла")
    ax.legend(frameon=False, ncols=3)
    ax = axes[1]
    for index, row in table.iterrows():
        interval = [row.gain_low_75100 * 100, row.gain_high_75100 * 100]
        ax.plot(interval, [index, index], color="#7997a8", lw=2)
        ax.plot(100 * row.mae_gain, index, "o", color="#234d61")
    ax.axvline(0, color="#737b87", lw=0.8)
    ax.axvline(10, color="#aa6129", lw=1.1, ls="--")
    names = {"persistence": "Ровный уровень", "level": "Уровень", "phase": "Фаза", "phase_clock": "Фаза + календарь"}
    ax.set_yticks(range(len(table)), [f"{names[r.model]} / {names[r.alternative]}" for r in table.itertuples()])
    ax.set(xlabel="Уменьшение MAE на общих бинах, %", title="Хронологическая проверка · неделю сохраняем целиком")
    ax.grid(axis="x", alpha=0.20)
    fig.savefig(output / "cycle-profile.png", dpi=155, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    smoke()
    if parser.parse_args().smoke:
        return
    started = perf_counter()
    pressure, mode, _ = E48["load"](False)
    n = int((E48["BANK_END"] - E48["START"]).total_seconds() / 10)
    pressure, mode = pressure[:n], mode[:n]
    ticks = pd.date_range(E48["START"], periods=n, freq="10s")
    age, switches = phases(mode)
    cycles = phase_table(pressure, mode, age, switches, ticks)
    coverage = pd.DataFrame(
        {"hour": ticks.hour, "week": ticks.to_period("W-SUN").astype(str), "present": np.isfinite(pressure)}
    )
    view = frame_for(pressure, mode, age, ticks)
    training = view[(view.time < E48["FIT_END"]) & view.delta.notna()]
    test = view[view.time >= E48["FIT_END"]]
    results, details, fitted = {}, [], []
    for name, keys in PROFILES.items():
        fit = fit_profile(training, keys)
        current = losses(test, fit, keys)
        results[name] = current
        if keys:
            fitted.append(fit.reset_index().assign(model=name))
        details.append(
            {
                "method": name,
                "test_available": int(current.residual.notna().sum()),
                "test_pairs": int(test.delta.notna().sum()),
                "mae": float(current.absolute.mean()),
                "quantile_loss": float(current.quantile_loss.mean()),
                "below": int(current.lower.sum()),
                "above": int(current.upper.sum()),
                **{f"acf_{lag * 10}s": physical_acf(current.residual.to_numpy(), lag) for lag in (1, 6)},
                **{f"abs_acf_{lag * 10}s": physical_acf(current.absolute.to_numpy(), lag) for lag in (1, 6)},
            }
        )
    paired = pd.DataFrame(
        [
            pair_result(a, b, results[a], results[b])
            for a, b in zip(list(PROFILES)[1:], list(PROFILES)[:-1], strict=True)
        ]
    )
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    cycles.to_csv(output / "completed-phases.csv", index=False)
    coverage.groupby(["week", "hour"]).present.agg(["sum", "size"]).to_csv(output / "coverage.csv")
    pd.DataFrame(details).to_csv(output / "profiles.csv", index=False)
    pd.concat(fitted, ignore_index=True).to_csv(output / "fit-cells.csv", index=False)
    paired.to_csv(output / "paired.csv", index=False)
    (output / "metadata.json").write_text(
        json.dumps({"seconds": perf_counter() - started, "binned_observations": n}, indent=2) + "\n", encoding="utf8"
    )
    plot(paired, pressure, mode, ticks, output)


if __name__ == "__main__":
    main()
