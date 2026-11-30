"""Calibrate the hour maximum after a correction using only pre-hour command history."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E34-metropt-scale"))
import replay_scale as scale

base, y2020, y2022 = scale.base, scale.y2020, scale.y2022
LOOKBACK = 12
MIN_CONTEXT = 9
HOUR = 3600


def command_context(mode, starts):
    indices = starts[:, None] // base.STEP + np.arange(-LOOKBACK, 0)
    before = np.where(indices >= 0, mode[np.maximum(indices, 0)], -1)
    observed = before >= 0
    valid_pairs = observed[:, 1:] & observed[:, :-1]
    counts, pairs = observed.sum(axis=1), valid_pairs.sum(axis=1)
    ready = (counts >= MIN_CONTEXT) & (pairs > 0)
    commands = np.maximum(before[ready], 0)
    features = np.full((len(starts), 3), np.nan)
    features[ready, 0] = (commands // 2).sum(axis=1) / counts[ready]
    features[ready, 1] = (commands % 2).sum(axis=1) / counts[ready]
    features[ready, 2] = ((before[:, 1:] != before[:, :-1]) & valid_pairs).sum(axis=1)[ready] / pairs[ready]
    return features, ready


def quantile_fit(x, y, penalty):
    n, columns = x.shape
    # Positive and negative parts represent the slopes and pinball residual.
    eye = sparse.eye(n, format="csc")
    constraints = sparse.hstack((np.ones((n, 1)), x, -x, eye, -eye), format="csc")
    objective = np.r_[0, np.full(2 * columns, penalty * n), np.full(n, 0.90), np.full(n, 0.10)]
    bounds = [(None, None)] + [(0, None)] * (len(objective) - 1)
    solution = linprog(objective, A_eq=constraints, b_eq=y, bounds=bounds, method="highs")
    if not solution.success:
        raise ValueError(f"quantile fit failed: {solution.message}")
    return float(solution.x[0]), solution.x[1 : columns + 1] - solution.x[columns + 1 : 2 * columns + 1]


def fit_scales(path, coverage, n_fit, context, ready, penalty):
    peaks = path[:n_fit].max(axis=1)
    scales = np.full(peaks.shape[1:2] + (len(context),), np.nan)
    coefficients = []
    for i, name in enumerate(base.SIGNALS):
        selected = ready[:n_fit] & coverage[:, i] & np.isfinite(peaks[:, i])
        x = context[:n_fit][selected]
        if len(x) < 40 or not np.ptp(x, axis=0).any():
            raise ValueError(f"insufficient variation or training hours for {name}: {len(x)}")
        intercept, slope = quantile_fit(x, np.log1p(peaks[selected, i]), penalty)
        center = float(np.median(x @ slope + intercept))
        scales[i, ready] = np.exp(context[ready] @ slope + intercept - center)
        coefficients.append(
            {
                "channel": name,
                "n": len(x),
                "intercept": intercept,
                "center": center,
                "coef": slope.tolist(),
            }
        )
    return scales.T, coefficients


def load(year, smoke):
    if year == "2020":
        values, mode, _, source = y2020.load()
        fit_end = base.START + (y2020.FIT_END - y2020.START)
        fit_ticks = y2020.seconds(y2020.FIT_END) // base.STEP

        def split(signal):
            return (*y2020.split_windows(signal, 60, smoke=smoke), None)
    else:
        values, mode, source = y2022.load(True)
        fit_end = y2022.FIT_END
        fit_ticks = y2022.offset(fit_end) // base.STEP

        def split(signal):
            return y2022.build_windows(signal, 60, smoke=smoke, include_events=True)

    return values, mode, source, fit_end, fit_ticks, split


def replay(year, smoke, penalty):
    values, mode, source, fit_end, fit_ticks, split = load(year, smoke)
    started = perf_counter()
    normalized, _ = base.profile(values, np.zeros_like(mode), fit_end)
    paths, n_fit, coverage, bank, starts, proxy = scale.branches(normalized, fit_ticks, split)
    fit_cov = np.isfinite(normalized[:fit_ticks].reshape(n_fit, scale.TICKS, len(base.SIGNALS))).mean(axis=1) >= 0.75
    context, ready = command_context(mode, np.concatenate((np.arange(n_fit) * HOUR, bank, starts)))
    usable = ready[n_fit:]
    source["preparation_seconds"] = perf_counter() - started
    command_sum = context[:, :2].sum(axis=1)
    source["command_support"] = {
        name: {
            "observed": int(ready[segment].sum()),
            "outside_sum_one": int((ready[segment] & ~np.isclose(command_sum[segment], 1)).sum()),
            "design_rank": int(
                np.linalg.matrix_rank(np.c_[np.ones(ready[segment].sum()), context[segment][ready[segment]]])
            ),
        }
        for name, segment in (
            ("fit", slice(0, n_fit)),
            ("bank", slice(n_fit, n_fit + len(bank))),
            ("test", slice(n_fit + len(bank), None)),
        )
    }
    frames, summaries, outcomes, parameters = [], [], [], []
    output_duty = context[-len(starts) :, 0]
    duty = np.where(np.isfinite(output_duty), np.searchsorted([0.25, 0.75], output_duty, side="right"), -1)
    for detector, path in paths.items():
        started = perf_counter()
        hour_scales, coefficients = fit_scales(path, fit_cov, n_fit, context, ready, penalty)
        parameters.extend({"detector": detector, **entry} for entry in coefficients)
        path = path[n_fit:]
        subset = np.where(usable[:, None, None], path, -np.inf)
        factors = np.where(usable[:, None], hour_scales[n_fit:], 1)
        corrected = subset / factors[:, None, :]
        matched_coverage = coverage & usable[:, None]
        source[f"{detector}_context_seconds"] = perf_counter() - started
        for name, data, valid in (
            ("pooled", path, coverage),
            ("context_subset", subset, matched_coverage),
            ("context_scale", corrected, matched_coverage),
        ):
            for meta, frame, stats, incidents in y2020.rank(
                data, valid, bank, starts, 60, phased=False, proxy_null=proxy, daily=year == "2022"
            ):
                tags = dict(year=year, candidate=name, detector=detector, **meta)
                frames.append(
                    frame.assign(
                        duty=duty, command_sum=command_sum[-len(starts) :], context_ready=usable[len(bank) :], **tags
                    )
                )
                if proxy is not None:
                    stats.update(base.summarize(frame.loc[proxy], starts[proxy], daily=True))
                    incidents = list(y2022.outcomes(frame, data[len(bank) :], starts, 60, meta))
                summaries.append({**tags, **stats})
                outcomes.extend({**tags, **row} for row in incidents)
    source.update(parameters=parameters, penalty=penalty)
    return pd.concat(frames, ignore_index=True), pd.DataFrame(summaries), pd.DataFrame(outcomes), source


def paired(frame):
    group = frame.loc[frame.scope.eq("group") & frame.proxy_null]
    keys = ["year", "detector", "level", "start_second"]
    baseline = group.loc[group.candidate.eq("pooled"), keys + ["available", "flag_second"]]
    merged = group.merge(baseline, on=keys, suffixes=("", "_baseline"), validate="many_to_one")
    common = merged.available & merged.available_baseline
    return (
        merged.assign(
            common=common,
            flags_common=common & merged.flag_second.notna(),
            baseline_flags_common=common & merged.flag_second_baseline.notna(),
        )
        .groupby(["year", "detector", "level", "candidate"], as_index=False)
        .agg(
            common=("common", "sum"),
            windows=("available", "sum"),
            baseline_windows=("available_baseline", "sum"),
            flags_common=("flags_common", "sum"),
            baseline_flags_common=("baseline_flags_common", "sum"),
        )
    )


def phase_summary(frame):
    group = frame.loc[frame.scope.eq("group") & frame.proxy_null & frame.available]
    return (
        group.assign(flag=group.flag_second.notna())
        .groupby(["year", "detector", "level", "candidate", "duty"], as_index=False)
        .agg(exposures=("flag", "size"), flags=("flag", "sum"))
    )


def validate_context():
    before = np.array([0, 0, -1, 1, 1, 2, 2, 2, 2, -1, 3, 3, 1])
    context, ready = command_context(before, np.array([0, 120]))
    assert ready.tolist() == [False, True]
    np.testing.assert_allclose(context[1], [6 / 10, 4 / 10, 1 / 7])
    before[-1] = 3
    np.testing.assert_allclose(context[1], command_context(before, np.array([120]))[0][0])
    x = np.linspace(0, 1, 50)[:, None]
    intercept, slope = quantile_fit(x, 3 + 2 * x[:, 0], 0.01)
    np.testing.assert_allclose([intercept, *slope], [3, 2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--unpenalized", action="store_true")
    args = parser.parse_args()
    validate_context()
    name = "smoke" if args.smoke else "full"
    if args.unpenalized:
        name += "-unpenalized"
    output = ROOT / "results" / name
    output.mkdir(parents=True, exist_ok=True)
    for year in ("2020", "2022"):
        frame, summary, events, source = replay(year, args.smoke, 0.0 if args.unpenalized else 0.01)
        np.testing.assert_array_equal(frame.flag_second.notna(), frame["tail"].le(frame.level))
        frame.to_csv(output / f"windows-{year}.csv.gz", index=False)
        summary.to_csv(output / f"summary-{year}.csv", index=False)
        events.to_csv(output / f"events-{year}.csv", index=False)
        paired(frame).to_csv(output / f"paired-{year}.csv", index=False)
        phase_summary(frame).to_csv(output / f"duty-{year}.csv", index=False)
        (output / f"source-{year}.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
        print(f"{year} · {len(frame):,} ranks and {len(events)} event tests", flush=True)


if __name__ == "__main__":
    main()
