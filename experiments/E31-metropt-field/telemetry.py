"""Audit MetroPT v1 timestamps and aggregate each channel on a physical clock."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from acquire import CSV, MD5, verify

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
START = pd.Timestamp("2022-01-01")
FIT_END = pd.Timestamp("2022-01-15")
BANK_END = pd.Timestamp("2022-02-27")
TEST_START = pd.Timestamp("2022-02-28")
END = pd.Timestamp("2022-07-01")
STEP = 10
SIGNALS = ("TP3", "Oil_temperature", "Motor_current")
COMMANDS = ("COMP", "DV_eletric")
FIELDS = [*SIGNALS, *COMMANDS]
JANUARY_PREFIX_BYTES = 284_622_848
JANUARY_PREFIX_SHA256 = "2efe9cce96891ea2b7d6082d22d1766a71fa43fe0ccc16d55ee10832e98fd444"
EVENTS = tuple(
    (pd.Timestamp(start), pd.Timestamp(end), total)
    for start, end, total in (
        ("2022-02-28 21:53", "2022-03-01 02:00", 14820),
        ("2022-03-23 14:54", "2022-03-23 15:24", 1800),
        ("2022-05-30 12:00", "2022-06-02 06:18", 281800),
    )
)


def offset(timestamp):
    return (timestamp - START) // pd.Timedelta(seconds=1)


def bin_telemetry(csv):
    n = offset(END)
    values = np.full((n, len(FIELDS)), np.nan, dtype=np.float32)
    present = np.zeros(n, dtype=bool)
    records = inversions = duplicate = conflicting = 0
    event_raw = np.zeros(len(EVENTS), dtype=int)
    last = None
    for frame in pd.read_csv(csv, usecols=["timestamp", *FIELDS], chunksize=200_000):
        dates = pd.DatetimeIndex(pd.to_datetime(frame["timestamp"], format="%Y-%m-%d %H:%M:%S"))
        ns = dates.as_unit("ns").asi8 - START.value
        if dates.hasnans or (ns % 10**9).any():
            raise ValueError("missing or non-second timestamp")
        sec = ns // 10**9
        if sec.min() < 0 or sec.max() >= n:
            raise ValueError(
                f"timestamps outside the registered 2022-01-01 through 2022-06-30 interval: {dates.min()}–{dates.max()}"
            )
        data = frame[FIELDS].to_numpy(dtype=np.float32)
        records += len(sec)
        inversions += (last is not None and sec[0] < last) + np.count_nonzero(np.diff(sec) < 0)
        last = sec[-1]
        for i, (start, end, _) in enumerate(EVENTS):
            event_raw[i] += ((sec >= offset(start)) & (sec < offset(end))).sum()
        same = pd.Index(sec).duplicated(keep="last")
        hit = present[sec] & ~same
        duplicate += np.count_nonzero(same | hit)
        if same.any():
            last_value = pd.DataFrame(data[~same], index=sec[~same]).loc[sec[same]].to_numpy()
            conflicting += np.count_nonzero(
                ~np.isclose(data[same], last_value, rtol=0, atol=0, equal_nan=True).all(axis=1)
            )
        if hit.any():
            conflicting += np.count_nonzero(
                ~np.isclose(data[hit], values[sec[hit]], rtol=0, atol=0, equal_nan=True).all(axis=1)
            )
        values[sec[~same]] = data[~same]
        present[sec] = True
    observed = np.flatnonzero(present)
    steps = np.diff(observed)
    observed_by_event = []
    for (start, end, article), total in zip(EVENTS, event_raw, strict=True):
        i, j = offset(start), offset(end)
        section = observed[(observed >= i) & (observed < j)]
        observed_by_event.append(
            {
                "start": start.isoformat(),
                "end": end.isoformat(),
                "physical_seconds": j - i,
                "article_count": article,
                "csv_rows": int(total),
                "unique_seconds": len(section),
                "first_observed": (START + pd.Timedelta(seconds=int(section[0]))).isoformat() if len(section) else None,
            }
        )

    coverage_end = min(END, START + pd.Timedelta(days=int(observed[-1] // 86400) + 1))
    values = values[: offset(coverage_end)]
    columns = values[:, : len(SIGNALS)].reshape(-1, STEP, len(SIGNALS))
    valid = np.isfinite(columns)
    counts = valid.sum(axis=1)
    total = np.where(valid, columns, 0).sum(axis=1, dtype=np.float64)
    # The count floor both prevents division by zero and encodes the declared bin availability.
    means = np.divide(total, np.maximum(counts, 1), out=np.full_like(total, np.nan), where=counts >= 7)
    command = values[:, len(SIGNALS) :].reshape(-1, STEP, len(COMMANDS))
    binary = np.isin(command, (0, 1)).all(axis=2)
    last_index = STEP - 1 - binary[:, ::-1].argmax(axis=1)
    latest = command[np.arange(len(command)), last_index]
    mode = np.full(len(command), -1, dtype=np.int8)
    command_ready = binary.sum(axis=1) >= 7
    mode[command_ready] = latest[command_ready] @ np.array([2, 1], dtype=int)
    metadata = {
        "md5": MD5,
        "rows": records,
        "unique_seconds": len(observed),
        "inversions": int(inversions),
        "duplicate_rows": int(duplicate),
        "conflicting_duplicates_float32": int(conflicting),
        "first": (START + pd.Timedelta(seconds=int(observed[0]))).isoformat(),
        "last": (START + pd.Timedelta(seconds=int(observed[-1]))).isoformat(),
        "calendar_end_exclusive": coverage_end.isoformat(),
        "adjacent_step_bands": dict(
            zip(
                ("1", "2–5", "6–10", "11–60", "61–300", ">300"),
                np.histogram(steps, bins=[1, 2, 6, 11, 61, 301, np.inf])[0].tolist(),
                strict=True,
            )
        ),
        "maximum_gap_seconds": int(steps.max()),
        "command_pairs_observed": int(binary.sum()),
        "nonbinary_finite_command_samples": int((np.isfinite(command).all(axis=2) & ~binary).sum()),
        "signal_seconds": dict(zip(SIGNALS, counts.sum(axis=0).tolist(), strict=True)),
        "events": observed_by_event,
    }
    return means, mode, metadata


def coverage_audit(means, mode):
    report = []
    coverage_end = START + pd.Timedelta(seconds=len(means) * STEP)
    for name, start, end in (
        ("fit", START, FIT_END),
        ("calibration", FIT_END, BANK_END),
        ("test", TEST_START, coverage_end),
    ):
        i = min(len(means), offset(start) // STEP)
        j = min(len(means), offset(end) // STEP)
        m = mode[i:j]
        for minutes in (10, 60, 43200):
            ticks = minutes * 60 // STEP
            windows = (j - i) // ticks
            segment = means[i : i + windows * ticks].reshape(windows, ticks, len(SIGNALS))
            per_channel = np.isfinite(segment).mean(axis=1) >= 0.75
            report.append(
                {
                    "part": name,
                    "minutes": minutes,
                    "windows": windows,
                    "joint_signal_coverage": int(per_channel.all(axis=1).sum()),
                    **{f"{s}_coverage": int(per_channel[:, k].sum()) for k, s in enumerate(SIGNALS)},
                    "command_available_bins": int((m >= 0).sum()),
                    "comp1_dv0_pairs": int((m == 2).sum()),
                    "comp0_dv1_pairs": int((m == 1).sum()),
                    "other_pairs": int(np.isin(m, (0, 3)).sum()),
                    "bins": j - i,
                }
            )
    return pd.DataFrame(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=CSV)
    args = parser.parse_args()
    started = perf_counter()
    verify(args.csv)
    means, mode, metadata = bin_telemetry(args.csv)
    RESULTS.mkdir(parents=True, exist_ok=True)
    np.savez(RESULTS / "telemetry-10s.npz", means=means, mode=mode)
    coverage_audit(means, mode).to_csv(RESULTS / "coverage.csv", index=False)
    metadata["audit_s"] = perf_counter() - started
    (RESULTS / "telemetry.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"{metadata['rows']:,} rows · {metadata['unique_seconds']:,} seconds · {len(means):,} bins")


if __name__ == "__main__":
    main()
