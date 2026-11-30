"""Chronological fixed-horizon replay on the SKAB valve experiments."""

import argparse
import hashlib
import json
import sys
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from time import perf_counter
from urllib.request import urlretrieve
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
sys.path[:0] = [str(PARENT / "E28-repeated-evidence"), str(PARENT / "E27-segmented-month")]
from repeat_rule import replay
from segmented_replay import detector_paths

PIN = "b2c0d46c2971dcbfe71e26087b6d231998bb91c2"
SHA256 = "45ac11b460e495ba2c1301c3f8e871b688b5ecfa6cd0770b4225594fe45efc80"
SOURCE = f"https://codeload.github.com/waico/SKAB/zip/{PIN}"
ARCHIVE = ROOT / "input" / "skab-b2c0d46.zip"
SENSORS = (
    "Accelerometer1RMS",
    "Accelerometer2RMS",
    "Current",
    "Pressure",
    "Temperature",
    "Thermocouple",
    "Voltage",
    "Volume Flow RateRMS",
)
H = 120
SLOTS = 5
EPISODE = (SLOTS + 1) * H
BANK_EPISODES = 8
FIT = 1800
BANK_START = 2400
AUDIT_START = 8520
PROFILES = ("fixed", "startup_median", "startup_iqr")


@dataclass(frozen=True)
class Episode:
    case: str
    run: str
    start: pd.Timestamp
    values: np.ndarray
    labels: np.ndarray
    onset: int | None


def verify_archive(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError("SKAB ZIP checksum does not match the pinned benchmark")


def acquire():
    if not ARCHIVE.exists():
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        partial = ARCHIVE.with_suffix(".part")
        urlretrieve(SOURCE, partial)
        verify_archive(partial)
        partial.replace(ARCHIVE)
    verify_archive(ARCHIVE)


def display_name(member):
    return member.split("/data/", maxsplit=1)[-1]


def read_series(archive, member):
    with archive.open(member) as stream:
        df = pd.read_csv(stream, sep=";")
    dates = pd.DatetimeIndex(pd.to_datetime(df.pop("datetime"), format="%Y-%m-%d %H:%M:%S"))
    if dates.tz is not None or not dates.is_monotonic_increasing or dates.has_duplicates:
        raise ValueError(f"{member}: expected unique increasing naive case times")
    if df[list(SENSORS)].isin([np.inf, -np.inf]).any().any():
        raise ValueError(f"{member}: nonfinite numeric values other than missing")
    return df.set_index(dates)


def record(frame, case, run, start):
    dates = pd.date_range(start, periods=EPISODE, freq="s")
    if dates[-1] > frame.index[-1]:
        raise ValueError(f"{run}: not enough physical seconds in the declared episode")
    grid = frame.reindex(dates)
    if case.startswith("valve"):
        if not frame.anomaly.isin((0, 1)).all() or not frame.anomaly.eq(1).any():
            raise ValueError(f"{run}: invalid anomaly labels")
        onset = (frame.index[frame.anomaly.eq(1)][0] - start) // pd.Timedelta(seconds=1)
        if not H <= onset < EPISODE:
            raise ValueError(f"{run}: onset falls outside the registered decision timeline")
        labels = grid.anomaly.to_numpy()
    else:
        onset = None
        assumed_normal = grid[list(SENSORS)].notna().any(axis=1)
        labels = np.where(assumed_normal, 0.0, np.nan)
    return Episode(case, run, start, grid[list(SENSORS)].to_numpy(dtype=float), labels, onset)


def load_case(smoke):
    acquire()
    prefix = f"SKAB-{PIN}/data/"
    with ZipFile(ARCHIVE) as archive:
        normal = read_series(archive, prefix + "anomaly-free/anomaly-free.csv")
        names = sorted(
            name
            for name in archive.namelist()
            if name.startswith((prefix + "valve1/", prefix + "valve2/")) and name.endswith(".csv")
        )
        selected = [(name, read_series(archive, name)) for name in names]
    selected.sort(key=lambda pair: pair[1].index[0])
    if len(selected) != 20 or selected[0][1].index[0] <= normal.index[-1]:
        raise ValueError("wrong chronological alignment between the known normal session and valve runs")
    if any(left.index[-1] >= right.index[0] for (_, left), (_, right) in pairwise(selected)):
        raise ValueError("original valve data ranges overlap")
    if smoke:
        selected = selected[:2] + selected[16:17]
    start = normal.index[0]
    fit = normal.reindex(pd.date_range(start, periods=FIT, freq="s"))[list(SENSORS)].to_numpy(dtype=float)
    bank = [
        record(normal, "bank", f"bank_{i + 1}", start + pd.Timedelta(seconds=BANK_START + i * EPISODE))
        for i in range(BANK_EPISODES)
    ]
    tests = [
        record(normal, "normal_audit", f"audit_{i + 1}", start + pd.Timedelta(seconds=AUDIT_START + i * EPISODE))
        for i in range(2)
    ]
    tests.extend(
        record(frame, display_name(name).split("/")[0], display_name(name), frame.index[0]) for name, frame in selected
    )
    return fit, bank + tests


def fit_profile(fit):
    if (np.isfinite(fit).mean(axis=0) < 0.75).any():
        raise ValueError("global scale fit has insufficient telemetry")
    low, q25, med, q75, high = np.nanquantile(fit, [0.05, 0.25, 0.50, 0.75, 0.95], axis=0)
    spread = np.maximum.reduce((q75 - q25, 0.1 * (high - low), np.abs(med) * 1e-6, np.full(len(med), 1e-12)))
    amplitude = np.nanmedian(np.abs((fit - med) / spread), axis=0)
    return med, spread, amplitude


def normalize(episodes, center, scale, name):
    full = np.stack([episode.values for episode in episodes])
    prefix = full[:, :H]
    usable = np.isfinite(prefix).mean(axis=1) >= 0.75
    if name != "fixed":
        q25, center, q75 = np.nanquantile(prefix, [0.25, 0.5, 0.75], axis=1)
        if name == "startup_iqr":
            scale = np.maximum(q75 - q25, 0.25 * scale)
    scaled = (full[:, H:] - np.broadcast_to(center, usable.shape)[:, None, :]) / np.broadcast_to(scale, usable.shape)[
        :, None, :
    ]
    normalized = np.where(usable[:, None, :], scaled, np.nan).reshape(-1, H, len(SENSORS))
    return normalized, usable


def compute_scores(values, amplitude, *, require_consecutive=True):
    scores = detector_paths(values, H, require_consecutive=require_consecutive)
    scales = detector_paths(np.abs(values) - amplitude, H, require_consecutive=require_consecutive)
    scores["mean_6s"] = scores.pop("mean_6h")
    scores["ewma_scale"] = scales["ewma"]
    return scores


def evaluate(profile, detector, scores, eligible, tests, usable):
    split = BANK_EPISODES * SLOTS
    peaks = scores[:split].max(axis=1)
    included = eligible & np.isfinite(peaks)
    bank = np.sort(peaks[included.all(axis=1)].max(axis=1))[None, :]
    decisions = []
    test_paths = scores[split:, None]
    observed = np.isfinite(test_paths[:, 0])
    for nominal in (0.05, 0.10, 0.20):
        result = replay(test_paths, bank, 1, nominal, address=True)
        decisions.extend(
            outcomes(
                profile, detector, "group", "park", nominal, bank.shape[1], result, tests, usable, observed.any(axis=2)
            )
        )
    for k, sensor in enumerate(SENSORS):
        bank = np.sort(peaks[included[:, k], k])[None, :]
        for scope, level in (("local", 0.05), ("bonferroni", 0.05 / len(SENSORS))):
            result = replay(test_paths[:, :, :, k : k + 1], bank, 1, level, address=True)
            decisions.extend(
                outcomes(
                    profile, detector, scope, sensor, level, bank.shape[1], result, tests, usable, observed[:, :, k]
                )
            )
    return decisions


def outcomes(profile, detector, scope, unit, level, size, replayed, tests, usable, observed):
    for i, episode in enumerate(tests):
        for slot in range(SLOTS):
            row = i * SLOTS + slot
            hour = int(replayed.hour[row])
            position = int(replayed.selected[row])
            first = H * (slot + 1)
            end = first + H
            onset = episode.onset
            interval = np.arange(first, end)
            target = (
                (interval >= onset) & (interval < onset + H) & (episode.labels[interval] == 1)
                if onset is not None
                else np.zeros(H, dtype=bool)
            )
            timely = bool(hour and target[hour - 1])
            tick = first + hour - 1 if hour else None
            yield {
                "case": episode.case,
                "run": episode.run,
                "start": episode.start.isoformat(),
                "profile": profile,
                "detector": detector,
                "scope": scope,
                "unit": unit,
                "level": level,
                "slot": slot + 1,
                "bank": size,
                "minimum_p": 1 / (size + 1),
                "tail": replayed.tail[row],
                "anchor_channels": int(usable[i].sum()),
                "available": bool(replayed.available[row]),
                "null_window": onset is None or end <= onset,
                "event_window": bool(target.any()),
                "opportunity": bool(replayed.available[row] and (target & observed[row]).any()),
                "event_onset_s": onset,
                "flag_s": tick,
                "flag_in_slot_s": hour if hour else None,
                "selected": (SENSORS[position] if scope == "group" else unit) if position >= 0 else None,
                "timely": timely,
                "delay_s": tick - onset if timely else None,
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--score-clock", choices=("consecutive", "observed"), default="consecutive")
    args = parser.parse_args()
    tag = "smoke" if args.smoke else "full"
    if args.score_clock == "observed":
        tag += "-observed"
    out = ROOT / "results" / tag
    out.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    fit, episodes = load_case(args.smoke)
    timing = {"load_s": perf_counter() - start, "profiles": {}}
    center, scale, amplitude = fit_profile(fit)
    rows = []
    for name in PROFILES:
        start = perf_counter()
        signal, usable = normalize(episodes, center, scale, name)
        scores = compute_scores(signal, amplitude, require_consecutive=args.score_clock == "consecutive")
        elapsed = perf_counter() - start
        eligible = np.isfinite(signal[: BANK_EPISODES * SLOTS]).mean(axis=1) >= 0.60
        start = perf_counter()
        for detector, path in scores.items():
            rows.extend(evaluate(name, detector, path, eligible, episodes[BANK_EPISODES:], usable[BANK_EPISODES:]))
        timing["profiles"][name] = {"paths_s": elapsed, "rank_and_rows_s": perf_counter() - start}
    pd.DataFrame(rows).to_csv(out / "windows.csv", index=False)
    audit = [
        {
            "case": e.case,
            "run": e.run,
            "start": e.start.isoformat(),
            "onset_seconds": e.onset,
            "readings": int(np.isfinite(e.values).any(axis=1).sum()),
            "anchor_readings_min": int(np.isfinite(e.values[:H]).sum(axis=0).min()),
            "observed_zeros_in_anchor": int((e.labels[:H] == 0).sum()),
        }
        for e in episodes
    ]
    pd.DataFrame(audit).to_csv(out / "calendar.csv", index=False)
    (out / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} decision windows from {len(episodes) - BANK_EPISODES} test episodes")


if __name__ == "__main__":
    main()
