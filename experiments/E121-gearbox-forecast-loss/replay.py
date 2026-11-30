"""Test the E69 path calibration on two frozen forecasts of gearbox acoustics."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
SECTIONS = ("00", "01", "02")
SCHEDULES = {
    "0.1s": np.arange(2, 101),
    "1s": np.arange(10, 101, 10),
    "close": np.array([100]),
}
SEEDS = (20261127121, 20261127122)
STRENGTHS = (1.25, 1.50)


def acoustic_reader():
    path = ROOT.parent / "E07B-real-labelled-regimes" / "replay.py"
    spec = spec_from_file_location("e07b_acoustics", path)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader


def stack(entries):
    return np.stack([sound for _, sound in entries])


def fit(train):
    parameters = []
    for sound in train.transpose(1, 0, 2):
        previous = sound[:, :-1].ravel()
        design = np.column_stack((np.ones(len(previous)), previous))
        response = sound[:, 1:].ravel()
        coefficients, _, rank, _ = np.linalg.lstsq(design, response, rcond=None)
        if rank != 2:
            raise ValueError("The forecast needs nonconstant training values")
        parameters.append(coefficients)
    return np.asarray(parameters)


def loss(clips, parameters):
    offset, slope = parameters.T
    forecast = offset[None, :, None] + slope[None, :, None] * clips[..., :-1]
    return np.abs(clips[..., 1:] - forecast)


def scores(losses):
    accumulated = np.cumsum(losses, axis=-1)
    prefixes = accumulated / np.arange(1, losses.shape[-1] + 1)
    lower_bound = accumulated / losses.shape[-1]
    return {"prefix": prefixes, "final_bound": lower_bound}


def interval(count, size, coverage):
    tail = (1 - coverage) / 2
    lower = beta.ppf(tail, count, size - count + 1) if count else 0.0
    upper = beta.ppf(1 - tail, count + 1, size - count) if count < size else 1.0
    return lower, upper


def roles(table, section):
    source_train = table[section, "source", "train", "normal"]
    source_bank = source_train[153:]
    source_development = source_train[96:153]
    target_development = table[section, "target", "train", "normal"]
    source_normal = table[section, "source", "test", "normal"]
    source_affected = table[section, "source", "test", "anomaly"]
    target_normal = table[section, "target", "test", "normal"]
    target_affected = table[section, "target", "test", "anomaly"]
    expected = (192, 39, 57, 10, 50, 50, 50, 50)
    groups = (
        source_train,
        source_bank,
        source_development,
        target_development,
        source_normal,
        source_affected,
        target_normal,
        target_affected,
    )
    if tuple(map(len, groups)) != expected:
        raise ValueError(f"Incomplete roles in section {section}")
    yield "source", 0, source_train[:96], source_development, source_bank, source_normal, source_affected
    for seed in SEEDS:
        order = np.random.default_rng(seed).permutation(len(target_normal))
        local_bank = [target_normal[index] for index in order[:39]]
        held_normal = [target_normal[index] for index in order[39:]]
        yield "target_matched", seed, source_train[:96], target_development, local_bank, held_normal, target_affected
        yield (
            "target_transferred",
            seed,
            source_train[:96],
            target_development,
            source_bank,
            held_normal,
            target_affected,
        )


def first_crossings(paths, bank, ticks, quota):
    indices = ticks - 2
    bank_maxima = np.sort(bank[..., indices].max(axis=-1), axis=0)
    scheduled = paths[..., indices]
    thresholds = np.array([strict_threshold(column, quota) for column in bank_maxima.T])
    exceeded = scheduled > thresholds[None, :, None]
    first = np.where(exceeded.any(axis=-1), ticks[exceeded.argmax(axis=-1)], 0)
    maxima = scheduled.max(axis=-1)
    ranks = np.array(
        [[empirical_tail(column, vector) for column, vector in zip(bank_maxima.T, row, strict=True)] for row in maxima]
    )
    if not np.array_equal(first > 0, ranks <= quota):
        raise AssertionError("Strict thresholds and ranks disagree")
    return first, ranks, thresholds


def model_rows(section, policy, seed, entries, features, smoke):
    train, dev, calibration, normal, affected = entries
    names = [name for group in entries for name, _ in group]
    if len(names) != len(set(names)):
        raise ValueError("Forecast, development, calibration or test roles overlap")
    if smoke:
        normal, affected = normal[:3], affected[:5]
    train_clips = stack(train)
    fitted = fit(train_clips)
    baseline = np.median(loss(stack(dev), fitted).mean(axis=-1), axis=0)
    if not np.all(baseline > 0):
        raise ValueError("MAE-ratio targets need positive baseline errors")
    test_entries = normal + affected
    test_clips = stack(test_entries)
    test_losses = loss(test_clips, fitted)
    test_scores = scores(test_losses)
    bank_scores = scores(loss(stack(calibration), fitted))
    measured = test_scores["prefix"][..., -1]
    if smoke:
        changed = test_clips.copy()
        changed[..., 50:] += 10.0
        actual_prefix = loss(changed, fitted)[..., :49]
        np.testing.assert_array_equal(actual_prefix, test_losses[..., :49])
    records = []
    for fleet_size, quota in ((1, 0.05), (2, 0.025)):
        closing, _, _ = first_crossings(test_scores["prefix"], bank_scores["prefix"], SCHEDULES["close"], quota)
        for score, paths in test_scores.items():
            for schedule, ticks in SCHEDULES.items():
                first, ranks, thresholds = first_crossings(paths, bank_scores[score], ticks, quota)
                if score == "final_bound":
                    np.testing.assert_array_equal(first > 0, closing > 0)
                if fleet_size == 2:
                    for address in range(len(features)):
                        validate_mixed(paths, bank_scores[score], ticks, quota, len(normal), address, first)
                for i, (name, _) in enumerate(test_entries):
                    for address, feature in enumerate(features):
                        records.append(
                            {
                                "section": section,
                                "policy": policy,
                                "seed": seed,
                                "fleet_size": fleet_size,
                                "score": score,
                                "schedule": schedule,
                                "clip": name,
                                "address": feature,
                                "physical_anomaly": i >= len(normal),
                                "final_mae": measured[i, address],
                                "mae_ratio": measured[i, address] / baseline[address],
                                "first_tick": first[i, address],
                                "rank": ranks[i, address],
                                "threshold": thresholds[address],
                                "quota": quota,
                            }
                        )
    audit = []
    for group_name, group in zip(
        ("train", "development", "calibration", "normal_test", "affected_test"), entries, strict=True
    ):
        for name, _ in group:
            audit.append({"section": section, "policy": policy, "seed": seed, "role": group_name, "clip": name})
    parameters = [
        {
            "section": section,
            "policy": policy,
            "seed": seed,
            "address": feature,
            "intercept": fitted[address, 0],
            "slope": fitted[address, 1],
            "baseline_mae": baseline[address],
        }
        for address, feature in enumerate(features)
    ]
    return records, audit, parameters


def validate_mixed(paths, bank, ticks, quota, n_normal, clean_address, first):
    """Check all mixed assignments while retaining unique clean roles in the count."""
    affected_address = 1 - clean_address
    clean_indices = np.tile(np.arange(n_normal), len(paths) - n_normal)
    affected_indices = np.repeat(np.arange(n_normal, len(paths)), n_normal)
    mixed = paths[affected_indices].copy()
    mixed[:, clean_address] = paths[clean_indices, clean_address]
    mixed_first, _, _ = first_crossings(mixed, bank, ticks, quota)
    np.testing.assert_array_equal(mixed_first[:, clean_address], first[clean_indices, clean_address])
    np.testing.assert_array_equal(mixed_first[:, affected_address], first[affected_indices, affected_address])


CASE = ["section", "policy", "seed", "fleet_size", "score", "schedule"]


def summarize(frame):
    output = []
    for values, case in frame.groupby(CASE, sort=False):
        addresses = []
        for address, data in case.groupby("address", sort=False):
            normal = data[~data.physical_anomaly]
            affected = data[data.physical_anomaly]
            assert normal["clip"].is_unique and affected["clip"].is_unique
            errors = int((normal.first_tick > 0).sum())
            lower95, upper95 = interval(errors, len(normal), 0.95)
            lower975, upper975 = interval(errors, len(normal), 0.975)
            quota = float(data.quota.iloc[0])
            addresses.append((errors, len(normal), lower975, upper975, quota))
            for strength in STRENGTHS:
                selected = affected.mae_ratio >= strength
                targets = affected[selected]
                timely = (targets.first_tick > 0) & (targets.first_tick <= 50)
                output.append(
                    {
                        **dict(zip(CASE, values, strict=True)),
                        "address": address,
                        "strength": strength,
                        "normal_count": len(normal),
                        "false_count": errors,
                        "local_lower95": lower95,
                        "local_upper95": upper95,
                        "local_budget": quota,
                        "local_within": errors / len(normal) <= quota,
                        "target_count": len(targets),
                        "timely_5s": int(timely.sum()),
                        "timely_10s": int((targets.first_tick > 0).sum()),
                        "other_affected_count": int((~selected).sum()),
                        "release_other_affected": int((affected[~selected].first_tick > 0).sum()),
                    }
                )
        if values[3] == 2:
            n = addresses[0][1]
            assert all(size == n for _, size, _, _, _ in addresses)
            false_count = sum(errors for errors, _, _, _, _ in addresses)
            for row in output[-len(addresses) * len(STRENGTHS) :]:
                row.update(
                    {
                        "fleet_false_count": false_count,
                        "fleet_lower95": sum(item[2] for item in addresses),
                        "fleet_upper95": sum(item[3] for item in addresses),
                        "fleet_within": false_count / n <= 0.05,
                    }
                )
    return pd.DataFrame(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    sections = SECTIONS[:1] if args.smoke else SECTIONS
    reader = acoustic_reader()
    table = reader.read(sections)
    raw, audit, parameters = [], [], []
    for section in sections:
        for policy, seed, *entries in roles(table, section):
            rows, ids, fitted = model_rows(section, policy, seed, entries, reader.FEATURES, args.smoke)
            raw.extend(rows)
            audit.extend(ids)
            parameters.extend(fitted)
    frame = pd.DataFrame(raw)
    summary = summarize(frame)
    if args.smoke:
        print(f"Smoke passed: {len(frame)} clip/address decisions and {len(summary)} summary rows")
        return
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    for name, data in (
        ("decisions", frame),
        ("summary", summary),
        ("roles", pd.DataFrame(audit)),
        ("parameters", pd.DataFrame(parameters)),
    ):
        data.to_csv(results / f"{name}.csv", index=False, lineterminator="\n")
    print(f"{len(frame)} clip/address decisions; {len(summary)} summary rows")


if __name__ == "__main__":
    main()
