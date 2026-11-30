"""Audit calendar-stratified ranks and archive support for fixed SCADA thresholds."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy
from scipy.stats import binom

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E108_ROOT = HERE.parent / "E108-scada-confirmed-path"
E108 = runpy.run_path(str(E108_ROOT / "replay.py"))
E88, E107 = E108["E88"], E108["E107"]
SCORES, TEST, NOMINAL = (E108[name] for name in ("SCORES", "TEST", "NOMINAL"))
LABELS = {
    "all": ("Весь год",),
    "half": ("Ноябрь–апрель", "Май–октябрь"),
    "quarter": ("I квартал", "II квартал", "III квартал", "IV квартал"),
}


def groups(calendar):
    month = calendar.month.to_numpy()
    return {
        "all": np.zeros(len(month), dtype=int),
        "half": ((month >= 5) & (month <= 10)).astype(int),
        "quarter": (month - 1) // 3,
    }


def fixed_rank(n, level, delta):
    ranks = np.arange(n)
    supported = binom.cdf(ranks, n, level) <= delta
    return int(supported.sum())


def zero_minimum(level, delta):
    n = int(np.ceil(np.log(delta) / np.log1p(-level)))
    assert binom.cdf(0, n, level) <= delta and binom.cdf(0, n - 1, level) > delta
    return n


def support(healthy, early, regimes, members):
    number = 20 * members
    nominal = 1 / number
    output = {}
    for family, selector in regimes.items():
        labels = LABELS[family]
        delta = 0.05 / (members * len(labels))
        output[family] = [
            {
                "label": label,
                "bank": size.tolist(),
                "marginal_rank": ((size + 1) // number).tolist(),
                "fixed_rank": [fixed_rank(int(n), nominal, delta) for n in size],
                "minimum_with_zero": zero_minimum(nominal, delta),
                "iid_joint_delta_cell": delta,
            }
            for j, label in enumerate(labels)
            for size in [(healthy & early & (selector == j)).sum(axis=1)]
        ]
    return output


def determine(maxima, healthy, early, regimes, audit, members):
    limits = {}
    for name, regime in regimes.items():
        threshold = np.empty_like(maxima)
        finite = []
        for j, group in enumerate(audit[name]):
            days = regime == j
            cut, count = E108["calibrate"](maxima, healthy & early & days, members)
            assert [record["bank"] for record in count] == group["bank"]
            threshold[:, days] = cut[:, None]
            finite.append(count)
        limits[name] = threshold, finite

    adjusted = []
    pooled = audit["all"][0]
    for row, use, rank in zip(maxima, healthy & early, pooled["fixed_rank"], strict=True):
        ordered = np.sort(row[use])
        adjusted.append(ordered[-rank] if rank else np.inf)
    count = []
    for observed, use, cut, allowance in zip(maxima, healthy & early, adjusted, pooled["fixed_rank"], strict=True):
        n = int(use.sum())
        # Each held role has n-1 other observations. Recompute the fixed-bank
        # allowed rank for that size when auditing the finite collection.
        delta = pooled["iid_joint_delta_cell"]
        limit_rank = fixed_rank(n - 1, NOMINAL / members, delta)
        ranks = n - np.searchsorted(np.sort(observed[use]), observed[use], side="left")
        held = int((ranks <= limit_rank).sum())
        assert held <= limit_rank and (np.isfinite(cut) == (allowance > 0))
        count.append({"bank": n, "held_false": held, "held_quota": limit_rank})
    limits["wilks"] = np.broadcast_to(np.asarray(adjusted)[:, None], maxima.shape), [count]
    return limits


def summarize(calendar, healthy, forced, emitted, reachable, regime, labels, smoke):
    result = E108["labeled_summary"](calendar, healthy, forced, emitted)
    result["available_normal_by_address"] = (healthy & reachable).sum(axis=1).tolist()
    result["by_regime"] = {}
    for i, label in enumerate(labels):
        choose = regime == i
        if not choose.any() or smoke:
            continue
        period = healthy[:, choose]
        forced_here = forced[:, choose]
        mixed = forced_here.any(axis=0) & period.any(axis=0)
        normal = period.all(axis=0)
        alerts = ((emitted[:, choose] > 0) & period).sum(axis=0)
        result["by_regime"][label] = {
            "global_days": int(normal.sum()),
            "mixed_days": int(mixed.sum()),
            "global_false": int(alerts[normal].sum()),
            "mixed_false": int(alerts[mixed].sum()),
            "available_normal_by_address": (period & reachable[:, choose]).sum(axis=1).tolist(),
        }
    return result


def outcomes(calendar, healthy, forced, variants, regimes, contract, members, count, smoke):
    by_policy = {}
    arrays = {}
    for name, cell in variants.items():
        releases = {clock: result["release"] for clock, result in cell.items()}
        events = E108["events_for"](
            contract["events"], members, contract["baseline_mae"], E88["hours_to_alarms"](releases, calendar)
        )
        regime = "all" if name == "wilks" else name
        info = {}
        for clock, result in cell.items():
            first, thresholds = result["release"], result["threshold"]
            usable = np.isfinite(thresholds)
            labels = LABELS[regime]
            years = {}
            for year in TEST:
                select = calendar.year == year
                record = summarize(
                    calendar[select],
                    healthy[:, select],
                    forced[:, select],
                    first[:, select],
                    usable[:, select],
                    regimes[regime][select],
                    labels,
                    smoke,
                )
                record["targets"] = E108["event_pool"](events, members, clock, year=year)
                years[str(year)] = record
            choose = calendar.year >= min(TEST)
            pooled = summarize(
                calendar[choose],
                healthy[:, choose],
                forced[:, choose],
                first[:, choose],
                usable[:, choose],
                regimes[regime][choose],
                labels,
                smoke,
            )
            targets = E108["event_pool"](events, members, clock)
            full_ready = usable[:, choose].all(axis=1)
            criteria = E88["accept"](
                years, pooled, targets["primary"], [1.0 if r else None for r in full_ready], NOMINAL / count
            )
            for field, values in (("cutoff", thresholds), ("release", first)):
                arrays[f"{name}_{clock}_{field}"] = values
            info[clock] = {
                "years": years,
                "pooled": pooled,
                "targets": targets,
                "criteria": criteria,
                "rank_record": result["held"],
            }
        by_policy[name] = {"events": events, "schedules": info}
    return by_policy, arrays


def replay(farm, contract, source, flags, saved, smoke):
    members = contract["members"][:3] if smoke else contract["members"]
    count = len(contract["members"])
    calendar, values, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, contract, not smoke)
    regime = groups(calendar)
    early = calendar.year <= 2022
    assert not (early & (calendar.year >= min(TEST))).any()
    supports = support(healthy, early, regime, count)
    variants = {}
    for clock, ticks, minimum in SCORES:
        _, paths = E88["score"](values, ticks, minimum)
        maxima = paths.max(axis=-1)
        for name, (thresholds, finite) in determine(maxima, healthy, early, regime, supports, count).items():
            above = paths > thresholds[..., None]
            release = np.where(above.any(axis=-1), above.argmax(axis=-1) + 1, 0).astype(np.uint8)
            np.testing.assert_array_equal(release > 0, maxima > thresholds)
            assert np.isin(release, (0, *ticks)).all()
            variants.setdefault(name, {})[clock] = {"threshold": thresholds, "release": release, "held": finite}
            if name == "all":
                np.testing.assert_array_equal(release, saved[f"{farm}_2020-2022_{clock}_first"][: len(members)])
    results, arrays = outcomes(calendar, healthy, forced, variants, regime, contract, members, count, smoke)
    return {
        "members": members,
        "support": supports,
        "policies": results,
    }, {"calendar": calendar.asi8, "healthy": healthy, "forced": forced, **arrays}


def chart(result, file):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.65), layout="constrained", sharey=True)
    names = ("Весь год", "Полугодия", "Кварталы", "Wilks, весь год")
    x = np.arange(4)
    for ax, (farm, data) in zip(axes, result.items(), strict=True):
        for j, ((rule, entry), label) in enumerate(zip(data["policies"].items(), names, strict=True)):
            years = entry["schedules"]["hourly"]["years"]
            rates = np.concatenate([r["park_observed"] for r in years.values()])
            ax.bar(x + 0.19 * (j - 1.5), rates, width=0.17, label=label)
        ax.axhline(0.05, ls="--", color="0.5")
        ax.set_title(farm)
        ax.set_xticks(x, ("2023\nОбщий", "2023\nСмешанный", "2024\nОбщий", "2024\nСмешанный"), fontsize=8)
    axes[0].set_ylabel("Ложных адресов за сутки")
    axes[1].legend(fontsize=8)
    fig.savefig(file, dpi=145)
    plt.close(fig)


def check_small():
    dates = pd.DatetimeIndex(["2020-04-30", "2020-05-01", "2020-12-31", "2021-01-01"])
    labels = groups(dates)
    np.testing.assert_array_equal(labels["half"], [0, 1, 0, 0])
    np.testing.assert_array_equal(labels["quarter"], [1, 1, 3, 0])
    q, delta = 0.05 / 6, 0.05 / 6
    least = zero_minimum(q, delta)
    assert fixed_rank(least, q, delta) == 1 and fixed_rank(least - 1, q, delta) == 0
    E108["small_checks"]()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    status = json.loads((E107 / "summary.json").read_text(encoding="utf-8"))["farms"]
    results, arrays = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
        np.load(E108_ROOT / "results/paths.npz", allow_pickle=False) as saved,
    ):
        for farm, contract in status.items():
            results[farm], data = replay(farm, contract, source, flags, saved, args.smoke)
            arrays.update({f"{farm}_{key}": val for key, val in data.items()})
    if args.smoke:
        print("Passed calendar edges, Wilks readiness, E108 parity and first releases.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    versions = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    snapshot = {"versions": versions, "farms": results}
    (out / "summary.json").write_text(json.dumps(snapshot, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(results, out / "comparison.png")


if __name__ == "__main__":
    main()
