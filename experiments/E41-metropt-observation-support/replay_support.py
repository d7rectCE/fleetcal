"""Evaluate the observation rule of a fixed MetroPT monitoring window."""

import argparse
import gzip
import hashlib
import json
import platform
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
import pandas as pd

from fleetcal.period import strict_threshold

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(ROOT.parent / "E31-metropt-field"))

from acquire import CSV, verify

from replay_metropt import (  # isort: skip
    PROFILES,
    Calendar,
    aligned,
    detector_paths,
    event_results,
    event_roles,
    profile,
    profile_keys,
    summarize,
)
from telemetry import EVENTS, FIT_END, SIGNALS, START, STEP, bin_telemetry, coverage_audit, offset

TEST_END = pd.Timestamp("2022-03-25")
EARLY_CALENDAR = Calendar(test_end=TEST_END)
INCIDENTS = EVENTS[:2]
POLICIES = ("legacy", "shared_any", "shared_sync", "shared_sync_context")
SCOPES = (
    ("group", "park", slice(None), (0.05, 0.10, 0.20)),
    *(("local", name, slice(i, i + 1), (0.05,)) for i, name in enumerate(SIGNALS)),
    *(("bonferroni", name, slice(i, i + 1), (0.05 / len(SIGNALS),)) for i, name in enumerate(SIGNALS)),
)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_file():
    if CSV.is_file():
        verify(CSV)
        return CSV, True
    return CSV.with_suffix(".csv.part"), False


def copy_before(source, destination):
    """Freeze the file length at open and keep only complete rows before the calendar cutoff."""
    probe = TEST_END.strftime("%Y-%m-%d %H:%M:%S").encode("ascii")
    with source.open("rb") as origin:
        size = origin.seek(0, 2)
        origin.seek(max(0, size - 32768))
        ending = origin.read(min(size, 32768)).split(b"\n")
        if len(ending) < 3 or ending[-2][:19] < probe:
            raise ValueError("The saved file does not reach the registered March 25 cutoff")
        origin.seek(0)
        digest = hashlib.sha256()
        with destination.open("wb") as output:
            header = origin.readline()
            output.write(header)
            digest.update(header)
            for line in origin:
                if not line.endswith(b"\n"):
                    break
                if line[:19] >= probe:
                    return digest.hexdigest(), output.tell(), line[:19].decode("ascii")
                output.write(line)
                digest.update(line)
    raise RuntimeError("The required cutoff row was not found")


def prepare():
    started = perf_counter()
    file, published_verified = source_file()
    RESULTS.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=RESULTS) as temporary:
        clipped = Path(temporary) / "before-cutoff.csv"
        digest, bytes_before_cut, first_excluded = copy_before(file, clipped)
        values, mode, meta = bin_telemetry(clipped)
    expected = offset(TEST_END) // STEP
    if meta["inversions"] or len(values) > expected or not all(row["csv_rows"] for row in meta["events"][:2]):
        raise ValueError("Unexpected ordering or incomplete incident data in the clipped prefix")
    missing = expected - len(values)
    values = np.pad(values, ((0, missing), (0, 0)), constant_values=np.nan)
    mode = np.pad(mode, (0, missing), constant_values=-1)
    meta.pop("md5")
    meta.update(
        published_md5_verified=published_verified,
        prefix_sha256=digest,
        prefix_bytes=bytes_before_cut,
        first_excluded=first_excluded,
        cutoff=TEST_END.isoformat(),
        audit_s=perf_counter() - started,
    )
    telemetry_path = RESULTS / "telemetry.npz"
    np.savez(telemetry_path, means=values, mode=mode)
    meta["telemetry_sha256"] = sha256(telemetry_path)
    coverage_audit(values, mode).to_csv(RESULTS / "coverage.csv", index=False)
    (RESULTS / "telemetry.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")
    print(f"{meta['rows']:,} rows and {meta['unique_seconds']:,} seconds through {meta['last']}", flush=True)


def previous_panel(values, starts):
    n = 600 // STEP
    joint = np.r_[0, np.cumsum(np.isfinite(values).all(axis=1))]
    end = starts // STEP
    return joint[end] - joint[end - n] >= 45


def bank_group(select, policy, paths, synchronous, coverage, split, recent):
    chosen = synchronous if policy.startswith("shared_sync") and select == slice(None) else paths
    selected = chosen[:, :, select]
    score = selected.max(axis=2)
    peak = score.max(axis=1)
    valid = np.isfinite(peak[:split])
    if policy == "legacy":
        valid &= coverage[:split, select].all(axis=1) & np.isfinite(selected[:split]).any(axis=1).all(axis=1)
    if policy == "shared_sync_context":
        contexts = recent
        banks = {k: sorted(peak[:split][valid & (recent[:split] == k)]) for k in (0, 1)}
    else:
        contexts = np.full(len(peak), -1, dtype=int)
        banks = {-1: sorted(peak[:split][valid])}
    return score[split:], banks, contexts[split:]


def decide(path, banks, contexts, starts, level, clean, raw_coverage, recent):
    peak = path.max(axis=1)
    has_score = np.isfinite(peak)
    tail = np.full(len(starts), np.nan)
    first = np.full_like(tail, np.nan)
    availability = np.zeros(starts.size, dtype=bool)
    ready = []
    for state, bank in banks.items():
        group = contexts == state
        chosen = group & has_score
        count = len(bank)
        threshold = strict_threshold(bank, level)
        ready.append({"context": state, "bank": count, "threshold": threshold, "minimum_p": 1 / (count + 1)})
        if count:
            denominator = count + 1
            tail[chosen] = (denominator - np.searchsorted(bank, peak[chosen], side="left")) / denominator
        availability[chosen] = np.isfinite(threshold)
        hits = path[chosen] > threshold
        first[chosen] = np.where(hits.any(axis=1), starts[chosen] + STEP * (hits.argmax(axis=1) + 1), np.nan)
    np.testing.assert_array_equal(np.isfinite(first), tail <= level)
    return pd.DataFrame(
        {
            "start_second": starts,
            "available": availability,
            "telemetry_covered": raw_coverage,
            "has_score": has_score,
            "tail": tail,
            "flag_second": first,
            "proxy_null": clean,
            "prior_panel_75": recent,
        }
    ), ready


def compare(rows):
    keys = ["profile", "detector", "minutes", "start_second"]
    focus = rows[rows.policy.ne("legacy")].merge(
        rows[rows.policy.eq("legacy")], on=keys, suffixes=("", "_legacy"), validate="many_to_one"
    )
    common = focus.proxy_null & focus.available & focus.available_legacy
    focus = focus.assign(
        common_proxy=common,
        proxy_available=focus.proxy_null & focus.available,
        legacy_proxy_available=focus.proxy_null & focus.available_legacy,
        flags_common=common & focus.flag_second.notna(),
        legacy_flags_common=common & focus.flag_second_legacy.notna(),
    )
    fields = ["common_proxy", "proxy_available", "legacy_proxy_available", "flags_common", "legacy_flags_common"]
    return focus.groupby(["policy", *keys[:-1]], as_index=False)[fields].sum()


def replay(values, mode, output, smoke, *, calendar=EARLY_CALENDAR, incidents=INCIDENTS):
    keys = profile_keys(mode)
    tables = {name: [] for name in ("summary", "events", "banks", "address", "timing")}
    common_group = []
    with gzip.open(output / "windows.csv.gz", "wt", compresslevel=3, encoding="utf8", newline="") as stream:
        first_batch = True
        for name in ("mode",) if smoke else PROFILES:
            begin = perf_counter()
            normalized, _ = profile(values, keys[name], FIT_END)
            built = perf_counter()
            for minutes in (60,) if smoke else (10, 60):
                start = perf_counter()
                blocks, split, starts = aligned(normalized, minutes, smoke, calendar)
                prepared = detector_paths(blocks, blocks.shape[1], require_consecutive=False)
                raw_coverage = np.isfinite(blocks).mean(axis=1) >= 0.75
                bank_starts = offset(FIT_END) + np.arange(split) * minutes * 60
                recent = previous_panel(values, np.r_[bank_starts, starts])
                clean, events = event_roles(starts, minutes, incidents)
                prepared_at = perf_counter()
                for detector, paths in prepared.items():
                    if smoke and detector != "cusum":
                        continue
                    detector = "mean_60s" if detector == "mean_6h" else detector
                    synchronous = np.where(np.isfinite(paths).all(axis=2, keepdims=True), paths, -np.inf)
                    for policy in POLICIES:
                        address = []
                        work = {"profile": name, "minutes": minutes, "detector": detector, "policy": policy}
                        for scope, unit, select, levels in SCOPES:
                            path, banks, context = bank_group(
                                select, policy, paths, synchronous, raw_coverage, split, recent
                            )
                            covered = raw_coverage[split:, select].all(axis=1)
                            for level in levels:
                                identifier = {**work, "scope": scope, "unit": unit, "level": level}
                                window, bank_info = decide(
                                    path, banks, context, starts, level, clean, covered, recent[split:]
                                )
                                window = window.assign(**identifier)
                                window.to_csv(stream, index=False, header=first_batch)
                                first_batch = False
                                targets = list(event_results(window, path[:, :, None], starts, events))
                                stats = summarize(window, starts, daily=False)
                                tables["summary"].append(
                                    {
                                        **identifier,
                                        **stats,
                                        "first_timely": sum(t["first_alarm_timely"] for t in targets),
                                    }
                                )
                                tables["events"].extend({**identifier, **row} for row in targets)
                                tables["banks"].extend({**identifier, **row} for row in bank_info)
                                if scope == "group" and level == 0.05:
                                    common_group.append(window)
                                if scope == "bonferroni":
                                    address.append((window.available.to_numpy(), window.flag_second.notna().to_numpy()))
                        observed = np.logical_and.reduce([ready for ready, _ in address]) & clean
                        flags = np.column_stack([alarms for _, alarms in address]).sum(axis=1)
                        tables["address"].append(
                            {
                                **work,
                                "proxy_windows": int(clean.sum()),
                                "complete_address_panels": int(observed.sum()),
                                "raw_flags": int(flags[clean].sum()),
                                "complete_panel_flags": int(flags[observed].sum()),
                                "flags_per_complete_panel": float(flags[observed].mean()) if observed.any() else None,
                            }
                        )
                tables["timing"].append(
                    {
                        "profile": name,
                        "minutes": minutes,
                        "profile_s": built - begin,
                        "paths_and_masks_s": prepared_at - start,
                        "calibration_summary_io_s": perf_counter() - prepared_at,
                    }
                )
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(output / f"{name}.csv", index=False)
    groups = pd.concat(common_group, ignore_index=True)
    compare(groups).to_csv(output / "paired.csv", index=False)
    groups = groups.assign(
        release=groups.proxy_null & groups.available,
        flag=groups.proxy_null & groups.flag_second.notna(),
        date=(START + pd.to_timedelta(groups.start_second, unit="s")).dt.strftime("%Y-%m-%d"),
    )
    groups.groupby(["profile", "minutes", "detector", "policy", "date", "prior_panel_75"], as_index=False)[
        ["proxy_null", "release", "flag"]
    ].sum().to_csv(output / "group_daily.csv", index=False)
    print(f"{len(tables['summary'])} summaries and {len(tables['events'])} incident checks", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--prepare", action="store_true")
    opts.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        prepare()
        return
    metadata = json.loads((RESULTS / "telemetry.json").read_text(encoding="utf8"))
    source = RESULTS / "telemetry.npz"
    if metadata["cutoff"] != TEST_END.isoformat() or metadata["telemetry_sha256"] != sha256(source):
        raise ValueError("Prepared telemetry disagrees with the protocol")
    output = RESULTS / ("smoke" if args.smoke else "full")
    output.mkdir(exist_ok=True)
    started = perf_counter()
    with np.load(source) as loaded:
        replay(loaded["means"], loaded["mode"], output, args.smoke)
    manifest = {
        "prefix_sha256": metadata["prefix_sha256"],
        "telemetry_sha256": metadata["telemetry_sha256"],
        "seconds": perf_counter() - started,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
