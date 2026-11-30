"""Compare fixed CUSUM restart schedules with one whole-period calibration."""

import argparse
import json
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from fleetcal import PeriodCalibration

ROOT = Path(__file__).resolve().parent
E44_PATH = ROOT.parent / "E44-monthly-rank-evidence"
sys.path[:0] = [str(E44_PATH), str(ROOT.parent / "E27-segmented-month")]
from segmented_replay import E26, HORIZON, MISSING, calendar, detector_paths, load_manifest, panel

E44 = runpy.run_path(str(E44_PATH / "run.py"), run_name="e44_summary")
LEVELS = E44["LEVELS"]
RECIPES = {"direct": (720, (0,)), "reset_144": (144, (0,)), "reset_72x2": (72, (0, 36)), "reset_24x2": (24, (0, 12))}
SHIFTS = (("pulse24", 140, 24, 1.5), ("pulse72", 280, 72, 0.75), ("step", 360, 360, 0.5))


def phase_paths(values, length, offset):
    periods, horizon, members = values.shape
    samples = values[:, offset:]
    extra = -samples.shape[1] % length
    padded = np.pad(samples, ((0, 0), (0, extra), (0, 0)), constant_values=np.nan) if extra else samples
    paths = detector_paths(padded.reshape(-1, length, members), length)
    result = {}
    for name, score in paths.items():
        path = np.full_like(values, -np.inf)
        path[:, offset:] = score.reshape(periods, -1, members)[:, : horizon - offset]
        result[name] = path
    return result


def score_paths(values, recipe):
    length, offsets = RECIPES[recipe]
    paths = phase_paths(values, length, offsets[0])
    for offset in offsets[1:]:
        shifted = phase_paths(values, length, offset)
        for name, score in paths.items():
            np.maximum(score, shifted[name], out=score)
    return paths


def first_crossings(scores, threshold):
    passes = scores > threshold
    return np.where(passes.any(axis=1), passes.argmax(axis=1) + 1, 0)


def injections(values, proxy, dates):
    truth = np.flatnonzero(proxy.all(axis=1))
    base = values[truth]
    paths, info = [], []
    for alternative, start, duration, amplitude in SHIFTS:
        for sign in (1, -1):
            changed = base.copy()
            changed[:, start : start + duration, 0] += sign * amplitude
            paths.append(changed)
            info.extend(
                (
                    dates[position].isoformat(),
                    alternative,
                    start,
                    start + duration,
                    sign * amplitude,
                    int(np.isfinite(base[test, start : start + duration, 0]).sum()),
                )
                for test, position in enumerate(truth)
            )
    return np.concatenate(paths), np.tile(truth, len(paths)), info


def injection_rows(farm, recipe, name, bank, original, altered, truth, info):
    for level in LEVELS:
        threshold = PeriodCalibration(bank, horizon=HORIZON, level=level).threshold
        before = first_crossings(original[truth], threshold)
        after = first_crossings(altered, threshold)
        for pos, (date, alternative, start, stop, shift, ticks) in enumerate(info):
            first = int(after[pos])
            timely = start < first <= stop
            yield {
                "farm": farm,
                "detector": name,
                "method": recipe,
                "period": date,
                "q": level,
                "alternative": alternative,
                "start": start,
                "stop": stop,
                "shift": shift,
                "changed_ticks": ticks,
                "original_hour": int(before[pos]),
                "hour": first,
                "timely": timely,
                "early": 0 < first <= start,
                "delay": first - start if timely else None,
                "capped_delay": first - start if timely else stop - start,
            }


def run_farm(farm, spec, quick):
    started = perf_counter()
    grid = calendar(quick)
    _, starts, _, split = grid
    members, values, historical_stops, test_stops, opening, ending, carry = panel(farm, spec, grid, quick)
    monthly_ok = (np.isfinite(values[:split]).mean(axis=1) >= 0.60) & ~historical_stops.any(axis=1)
    proxy = (np.isfinite(values[split:]).mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    dates = starts[split:]
    clear = ~carry.any(axis=1, keepdims=True)
    park = (dates, np.where(clear, opening, MISSING), np.where(clear, ending, MISSING), proxy)
    injected, truth, info = injections(values[split:], proxy, dates)
    timing = {"read_and_roles": perf_counter() - started, "injected_member": str(members[0])}
    field, alternatives = [], []
    for recipe in RECIPES:
        started = perf_counter()
        original = score_paths(values, recipe)
        altered = score_paths(injected, recipe) if len(injected) else original
        timing[f"{recipe}:paths"] = perf_counter() - started
        started = perf_counter()
        for name, paths in original.items():
            maxima = paths[:split].max(axis=1)
            eligible = monthly_ok & np.isfinite(maxima)
            test = paths[split:]
            group_bank = np.sort(maxima[eligible.all(axis=1)].max(axis=1))
            group = test.max(axis=2)
            args = [(group, group_bank, "park", park)]
            for col, member in enumerate(members):
                labels = (
                    dates,
                    opening[:, col : col + 1],
                    ending[:, col : col + 1],
                    proxy[:, col : col + 1],
                )
                args.append((test[:, :, col], np.sort(maxima[eligible[:, col], col]), member, labels))
            for source, bank, unit, labels in args:
                for row in E44["decisions"](farm, name, unit, 1, source[:, None, :], bank, labels, {}, len(members)):
                    field.append(dict(row, method=recipe, unit=str(row["unit"])))
            if len(injected):
                alternatives.extend(
                    injection_rows(farm, recipe, name, group_bank, group, altered[name].max(axis=2), truth, info)
                )
        timing[f"{recipe}:decisions"] = perf_counter() - started
    print(f"{farm}: {len(field)} field decisions, {len(alternatives)} injected decisions", flush=True)
    return field, alternatives, timing


KEYS = ["farm", "period", "detector", "scope", "unit", "q_fleet_or_model"]


def check_baseline(field, reference):
    direct = field[field.method.eq("direct")].set_index(KEYS).sort_index()
    baseline = reference[reference.method.eq("direct")].set_index(KEYS).sort_index()
    checks = ["available", "bank", "p_720", "hour", "proxy_null", "event", "opportunity", "timely", "offset"]
    pd.testing.assert_frame_equal(direct[checks], baseline[checks], check_exact=False, rtol=0, atol=1e-14)


def compare(field):
    direct = field[field.method.eq("direct")]
    paired = field[~field.method.eq("direct")].merge(direct, on=KEYS, suffixes=("", "_direct"), validate="m:1")
    available = paired.available & paired.available_direct
    null = paired.proxy_null & available
    event = paired.event & available & paired.opportunity & paired.opportunity_direct
    return (
        paired.assign(
            shared=available,
            null=null,
            null_new=null & paired.hour.gt(0),
            null_direct=null & paired.hour_direct.gt(0),
            matched_events=event,
            hits_new=event & paired.timely,
            hits_direct=event & paired.timely_direct,
        )
        .groupby(["farm", "detector", "method", "scope", "q_fleet_or_model"], as_index=False)[
            ["shared", "null", "null_new", "null_direct", "matched_events", "hits_new", "hits_direct"]
        ]
        .sum()
    )


def plot(summary, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sample = summary.query("detector == 'cusum' and scope == 'park' and epoch == 'all' and q > 0.001")
    fig, axes = plt.subplots(2, 2, figsize=(9.8, 6.5), layout="constrained")
    for col, (farm, rows) in enumerate(sample.groupby("farm")):
        axes[0, col].set_title(farm)
        for method, subset in rows.groupby("method"):
            valid = subset.available.gt(0)
            for axis, key in zip(axes[:, col], ("proxy_flags", "timely"), strict=True):
                axis.plot(subset.q, subset[key].where(valid), ".-", label=method)
        axes[1, col].set_xlabel("Nominal level in one 720-hour period")
    axes[0, 0].set_ylabel("Proxy-null flags")
    axes[1, 0].set_ylabel("Timely matches")
    axes[0, 0].legend(fontsize=8)
    for axis in axes.ravel():
        axis.set_xticks([0.05, 0.10, 0.20])
        axis.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
        axis.grid(alpha=0.25)
    fig.savefig(output, dpi=150)
    plt.close(fig)


def smoke():
    rng = np.random.default_rng(74700)
    values = rng.standard_normal((2, HORIZON, 2))
    values[:, 150:162] = np.nan
    changed = values.copy()
    changed[:, 144:] += 5
    for recipe in RECIPES:
        before = score_paths(values, recipe)
        after = score_paths(changed, recipe)
        for name in before:
            np.testing.assert_array_equal(before[name][:, :144], after[name][:, :144])
    lookup = phase_paths(values, 144, 0)
    blocks = detector_paths(values.reshape(-1, 144, 2), 144)
    for name in blocks:
        np.testing.assert_array_equal(lookup[name], blocks[name].reshape(values.shape))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    mode = "smoke" if args.smoke else "full"
    output = ROOT / "results" / mode
    output.mkdir(parents=True, exist_ok=True)
    farms = load_manifest(E26)
    rows, alternatives, timing = [], [], {}
    with ProcessPoolExecutor(max_workers=len(farms)) as executor:
        jobs = {farm: executor.submit(run_farm, farm, spec, args.smoke) for farm, spec in farms.items()}
        for farm, job in jobs.items():
            observations, perturbations, timing[farm] = job.result()
            rows.extend(observations)
            alternatives.extend(perturbations)
    field = pd.DataFrame(rows)
    reference = pd.read_csv(E44_PATH / "results" / mode / "field.csv", dtype={"unit": str})
    check_baseline(field, reference)
    summary = E44["summarize"](field)
    field.to_csv(output / "field.csv", index=False)
    summary.to_csv(output / "summary.csv", index=False)
    compare(field).to_csv(output / "matched.csv", index=False)
    E44["fleet_counts"](field).to_csv(output / "fleet_counts.csv", index=False)
    pd.DataFrame(alternatives).to_csv(output / "injections.csv", index=False)
    (output / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf8")
    plot(summary, output / "cusum.png")


if __name__ == "__main__":
    main()
