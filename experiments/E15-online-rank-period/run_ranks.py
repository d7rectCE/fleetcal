"""Compare online insertion ranks, frozen-rank betting, and marginal aggregation."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E14-daily-evidence-720"))
from run_month import AHU, BUILDINGS, DAYS, FIRST_TEST_DAY, ahu, daily_paths, evidence_tail, window_truth

LEVELS = (0.05, 0.025, 0.005, 0.0005)
METHODS = ("online_bet", "frozen_bet", "marginal_mean")
SEEDS = (202611221501, 202611221502)
U = 0.025
MIN_REFERENCE = 39
BET_RATES = np.array([0.10, 0.25, 0.50])
CHANGE_INDX = 4


def ranks(reference, scores):
    tests = np.where(np.isfinite(scores), scores, -np.inf)
    reference = np.broadcast_to(reference, (len(tests), reference.shape[-1]))
    history = np.concatenate((reference, tests), axis=1)
    n = reference.shape[1]
    frozen_order = np.empty(tests.shape, dtype=float)
    online_order = np.empty_like(frozen_order)
    for day in range(DAYS):
        values = tests[:, day, None]
        initial = (reference >= values).sum(axis=1)
        past = (history[:, n : n + day] >= values).sum(axis=1)
        frozen_order[:, day] = (1 + initial) / (n + 1)
        online_order[:, day] = (1 + initial + past) / (n + day + 1)
    return online_order, frozen_order


def product_tail(hits):
    sums = np.zeros((len(hits), len(BET_RATES)))
    highest = np.ones(len(hits))
    running = np.empty(hits.shape)
    for day in range(DAYS):
        factor = np.where(hits[:, day, None], BET_RATES / U, (1 - BET_RATES) / (1 - U))
        sums = (sums + 1) * factor
        wealth = (sums.mean(axis=1) + DAYS - day - 1) / DAYS
        highest = np.maximum(highest, wealth)
        running[:, day] = 1 / highest
    return running


def tail_paths(online, frozen):
    fixed_hits = frozen <= U
    return {
        "online_bet": product_tail(online <= U),
        "frozen_bet": product_tail(fixed_hits),
        "marginal_mean": evidence_tail(fixed_hits.cumsum(axis=1), U),
    }


def first_day(path, q, observed=None):
    crossed = path <= q
    if observed is not None:
        crossed &= observed
    return np.where(crossed.any(axis=1), crossed.argmax(axis=1) + 1, 0)


def interval95(count, n):
    lower = beta.ppf(0.025, count, n - count + 1) if count else 0.0
    upper = beta.ppf(0.975, count + 1, n - count) if count < n else 1.0
    return [lower, upper]


def simulation(seed, size):
    rng = np.random.default_rng(seed)
    reference = rng.random((size, MIN_REFERENCE))
    scores = rng.random((size, DAYS))
    clustered = scores.copy()
    repeats = rng.random((size, DAYS - 1)) < 0.85
    for day in range(1, DAYS):
        clustered[:, day] = np.where(repeats[:, day - 1], clustered[:, day - 1], clustered[:, day])
    acute = scores.copy()
    acute[:, CHANGE_INDX] += 1
    sustained = scores.copy()
    sustained[:, CHANGE_INDX:] += rng.random(sustained[:, CHANGE_INDX:].shape) < 0.30
    tables = []
    for scenario, values in (("iid", scores), ("clustered", clustered), ("acute", acute), ("sustained", sustained)):
        changed = scenario in {"acute", "sustained"}
        online, frozen = ranks(reference, values)
        for method, path in tail_paths(online, frozen).items():
            for q in LEVELS:
                first = first_day(path, q)
                alarm = first > 0
                early = alarm & (first <= CHANGE_INDX) if changed else np.zeros(size, dtype=bool)
                detected = alarm & ~early
                count = int(detected.sum())
                interval = interval95(count, size)
                tables.append(
                    {
                        "seed": seed,
                        "scenario": scenario,
                        "method": method,
                        "q": q,
                        "total": size,
                        "detections": count,
                        "early": int(early.sum()),
                        "lower_95": interval[0],
                        "upper_95": interval[1],
                        "median_days_from_first_changed_day": float(np.median(first[detected] - CHANGE_INDX))
                        if changed and count
                        else np.nan,
                    }
                )
    return tables


def assess_unit(building, unit, frame):
    calendar_days = len(frame) // ahu.HORIZON
    starts = np.arange(0, calendar_days - FIRST_TEST_DAY - DAYS + 1, DAYS)
    if not len(starts):
        return []
    truth, onset_hours, fault = window_truth(frame, FIRST_TEST_DAY, starts)
    historical_start = ahu.FIT_DAYS + ahu.SCALE_DAYS
    roles, _ = ahu.classification(frame)
    normal = roles[historical_start:FIRST_TEST_DAY] == "normal"
    future = FIRST_TEST_DAY + starts[:, None] + np.arange(DAYS)
    result = []
    for (detector, channel), daily in daily_paths(frame).items():
        refs = daily[historical_start:FIRST_TEST_DAY][normal]
        fitted = np.isfinite(refs).sum() >= MIN_REFERENCE
        scores = daily[future]
        observed = np.isfinite(scores)
        if fitted:
            online, frozen = ranks(refs, scores)
            paths = tail_paths(online, frozen)
        else:
            paths = dict.fromkeys(METHODS, np.ones(scores.shape))
        optimistic = product_tail(observed)
        optimistic_mean = evidence_tail(observed.cumsum(axis=1), U)
        opportunities = (fault[:, ahu.HORIZON - 1 :: ahu.HORIZON] & observed).any(axis=1)
        for name, path in paths.items():
            best = optimistic_mean if name == "marginal_mean" else optimistic
            for q in LEVELS:
                first = first_day(path, q, observed)
                close = first * ahu.HORIZON
                active = fault[np.arange(len(first)), np.maximum(0, close - 1)]
                hit = (first > 0) & (truth == "onset") & active
                result.append(
                    pd.DataFrame(
                        {
                            "building": building,
                            "unit": unit,
                            "detector": detector,
                            "channel": channel,
                            "method": name,
                            "q": q,
                            "state": truth,
                            "test_day": starts,
                            "daily_reference_slots": len(refs),
                            "daily_reference_observed": np.isfinite(refs).sum(),
                            "observed": observed.sum(axis=1),
                            "available": fitted & (first_day(best, q, observed) > 0),
                            "flag": first > 0,
                            "first_day": first,
                            "tail": np.where(fitted & observed.any(axis=1), path[:, -1], np.nan),
                            "onset_hour": onset_hours,
                            "calendar_opportunity": opportunities & (truth == "onset"),
                            "timely": hit,
                            "early": (first > 0) & (truth == "onset") & (close <= onset_hours),
                            "delay_hours": np.where(hit, close - onset_hours, np.nan),
                        }
                    )
                )
    return result


def field_replay(smoke):
    frames = []
    for building in BUILDINGS[:1] if smoke else BUILDINGS:
        data, dates, _ = ahu.load(AHU / "input" / f"{building}.csv", building)
        grid = pd.date_range(dates[0], dates[-1] + pd.Timedelta(hours=23), freq="h")
        for count, (unit, source) in enumerate(data.groupby("unit"), start=1):
            frame = source.set_index("start").reindex(grid)
            frames.extend(assess_unit(building, unit, frame))
            if smoke and count == 3:
                break
    return pd.concat(frames, ignore_index=True)


def summaries(field):
    normal = field[field.state.eq("normal")]
    locals_at_budget = normal[normal.channel.ne("group") & normal.q.eq(0.025)]
    keys = ["building", "detector", "method"]
    blocks = locals_at_budget.groupby([*keys, "unit", "test_day"], as_index=False).agg(
        available=("available", "all"), count=("flag", "sum")
    )
    blocks["jointly_available_count"] = blocks["count"].where(blocks.available, 0)
    fleet = blocks.groupby(keys, as_index=False).agg(
        blocks=("unit", "size"),
        available=("available", "sum"),
        false=("count", "sum"),
        jointly_available_false=("jointly_available_count", "sum"),
    )
    field = field.assign(analysis_rows=1)
    tables = field.groupby([*keys, "channel", "q", "state"], as_index=False).agg(
        blocks=("analysis_rows", "sum"),
        available=("available", "sum"),
        flags=("flag", "sum"),
        timely=("timely", "sum"),
        early=("early", "sum"),
        possible_day_close=("calendar_opportunity", "sum"),
        median_delay_hours=("delay_hours", "median"),
    )
    return tables, fleet


def smoke_checks():
    reference = np.arange(39, dtype=float)
    scores = np.array([[40, 40, 41, *([-np.inf] * 27)]])
    online, frozen = ranks(reference, scores)
    assert online[0, :4].tolist() == [1 / 40, 2 / 41, 1 / 42, 1.0]
    assert frozen[0, :4].tolist() == [1 / 40, 1 / 40, 1 / 40, 1.0]
    hits = online <= U
    explicit = np.ones((DAYS, len(BET_RATES)))
    highest = 1.0
    tails = product_tail(hits)[0]
    for day in range(DAYS):
        factor = BET_RATES / U if hits[0, day] else (1 - BET_RATES) / (1 - U)
        explicit[: day + 1] *= factor
        highest = max(highest, explicit.mean())
        assert abs(1 / highest - tails[day]) < 1e-14


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_checks()
    start = perf_counter()
    measured = field_replay(args.smoke)
    summary, fleet = summaries(measured)
    field_seconds = perf_counter() - start
    start = perf_counter()
    simulations = [
        row for seed in (SEEDS[:1] if args.smoke else SEEDS) for row in simulation(seed, 1000 if args.smoke else 40000)
    ]
    simulation_seconds = perf_counter() - start
    metadata = {"field_rows": len(measured), "field_seconds": field_seconds, "simulation_seconds": simulation_seconds}
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        measured.to_csv(out / "field.csv", index=False)
        summary.to_csv(out / "summary.csv", index=False)
        fleet.to_csv(out / "fleet.csv", index=False)
        pd.DataFrame(simulations).to_csv(out / "simulation.csv", index=False)
        (out / "runtime.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata))


if __name__ == "__main__":
    main()
