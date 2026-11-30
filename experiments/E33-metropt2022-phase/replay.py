"""Replay the frozen E33 calibration on late-prefix hours and optional sourced incident slices."""

import argparse
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
E31 = ROOT.parent / "E31-metropt-field"
sys.path[:0] = [str(ROOT.parent / "E32-metropt3-transfer"), str(E31)]
from analyze_2020 import matched, plt
from audit_prefix import snapshot
from replay_2020 import base, matched_bonferroni, rank
from telemetry import EVENTS, SIGNALS, STEP, bin_telemetry, offset

PREFIX_BYTES = 399_551_424
PREFIX_SHA256 = "01d0b26c5c5e4e7da9d7495e5b0fe9422b44ae7c350363f6413bed3f23e99855"
FIT_END, BANK_END, TEST_START, TEST_END = map(pd.Timestamp, ("2022-01-08", "2022-01-25", "2022-01-26", "2022-02-04"))


def event_blocks():
    return [(begin.floor("h"), (begin + pd.Timedelta(hours=1)).ceil("h")) for begin, _, _ in EVENTS]


def load(include_events):
    source = E31 / "input" / "dataset_train.csv"
    if not source.exists():
        source = source.with_suffix(".csv.part")
    full = E31 / "results"
    with TemporaryDirectory() as temporary:
        snapshot_path = Path(temporary) / "observed.csv"
        digest = snapshot(source, snapshot_path, PREFIX_BYTES)
        if digest != PREFIX_SHA256:
            raise ValueError("the local bytes do not match the frozen E33 prefix")
        complete_slices = all(
            (ROOT / "input" / f"incident-{i}.{suffix}").exists()
            for i in range(1, len(EVENTS) + 1)
            for suffix in ("csv", "json")
        )
        if (
            include_events
            and not complete_slices
            and (full / "telemetry-10s.npz").exists()
            and (full / "telemetry.json").exists()
            and (E31 / "input/dataset_train.csv").exists()
        ):
            metadata = json.loads((full / "telemetry.json").read_text(encoding="utf-8"))
            if metadata["md5"] != "83c713c0f8a6c2f24418cca999b2a8eb" or metadata["inversions"]:
                raise ValueError("full telemetry does not match the audited MetroPT input")
            with np.load(full / "telemetry-10s.npz") as raw:
                return raw["means"], raw["mode"], {**metadata, "prefix_sha256": digest, "event_source": "full_csv"}
        if include_events:
            from acquire_slices import verify_slice

            with snapshot_path.open("ab") as output:
                for i, (start, stop) in enumerate(event_blocks(), start=1):
                    path = verify_slice(i, start - pd.Timedelta(seconds=140), stop)
                    with path.open("rb") as raw:
                        shutil.copyfileobj(raw, output)
        values, mode, metadata = bin_telemetry(snapshot_path)
    metadata.pop("md5")
    if metadata["inversions"] or metadata["duplicate_rows"]:
        raise ValueError("overlap or invalid ordering in the joined source ranges")
    return (
        values,
        mode,
        {
            **metadata,
            "prefix_sha256": digest,
            "event_source": "ranges" if include_events else "not_scored",
        },
    )


def build_windows(series, minutes, *, smoke, include_events):
    period = minutes * 60
    calibration = np.arange(offset(FIT_END), offset(BANK_END), period)
    end = TEST_START + pd.Timedelta(days=2) if smoke else TEST_END
    test = np.arange(offset(TEST_START), offset(end), period)
    if include_events:
        test = np.concatenate((test, *(np.arange(offset(a), offset(b), period) for a, b in event_blocks())))
    if not (calibration[-1] + period <= test[0] and (np.diff(test) >= period).all()):
        raise ValueError("invalid chronological partition or overlapping test windows")
    indices = np.concatenate((calibration, test))[:, None] // STEP + np.arange(period // STEP)[None, :]
    return series[indices], calibration, test, test < offset(end)


def outcomes(frame, path, starts, minutes, meta):
    select = (
        slice(None) if meta["scope"] == "group" else slice(SIGNALS.index(meta["unit"]), SIGNALS.index(meta["unit"]) + 1)
    )
    for i, (start, stop, _) in enumerate(EVENTS, start=1):
        begin, deadline = offset(start), min(offset(stop), offset(start) + minutes * 60)
        mask = (starts < deadline) & (starts + minutes * 60 > begin)
        if not mask.any():
            raise ValueError("missing scheduled calendar window for an incident")
        (summary,) = base.event_results(frame.loc[mask], path[mask, :, select], starts[mask], [(begin, deadline)])
        yield {**summary, "event": i, "event_start": start.isoformat(), "event_end": stop.isoformat()}


def plot_phases(phase, output):
    rates = phase.reset_index()
    rates = rates[rates.detector.eq("cusum") & rates.minutes.eq(60) & rates.level.eq(0.05)]
    matrix = rates.assign(rate=100 * rates["flags"] / rates["windows"]).pivot(
        index="clock_phase", columns="profile", values="rate"
    )
    fig, ax = plt.subplots(figsize=(9.2, 4.1), layout="constrained")
    for i, (name, label, color) in enumerate(
        (
            ("fixed", "Общий банк", "#4b6882"),
            ("fixed_phase", "Фазовый банк", "#bb7558"),
            ("fixed_guard", "Два порога", "#588f82"),
            ("mode", "Норма по команде", "#8b6d93"),
        )
    ):
        ax.bar(np.arange(len(matrix)) + (i - 1.5) * 0.18, matrix[name], width=0.17, label=label, color=color)
    ax.axhline(5, color=".4", linestyle="--", linewidth=1)
    ax.set_xticks(range(4), ("00–06", "06–12", "12–18", "18–24"))
    ax.set_xlabel("Время начала окна")
    ax.set_ylabel("Флаги вне журнала, %")
    ax.set_title("Часовой групповой CUSUM, номинал 0,05")
    ax.legend(frameon=False, loc="upper right", ncols=2)
    ax.set_ylim(0, max(14, float(matrix.max().max()) + 3))
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", action="store_true", help="include all three audited incident regions")
    parser.add_argument("--smoke", action="store_true", help="limit the proxy replay to its first two calendar days")
    args = parser.parse_args()
    tag = "with-events" if args.events else "prefix"
    output = ROOT / "results" / (f"smoke-{tag}" if args.smoke else tag)
    output.mkdir(parents=True, exist_ok=True)
    values, mode, source = load(args.events)
    (output / "source.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    keys = base.profile_keys(mode)
    rows, summaries, events, timings = [], [], [], []
    for profile in ("fixed", "mode"):
        started = perf_counter()
        normalized, _ = base.profile(values, keys[profile], FIT_END)
        fit_s = perf_counter() - started
        for minutes in (10, 60):
            started = perf_counter()
            blocks, bank, starts, proxy = build_windows(
                normalized, minutes, smoke=args.smoke, include_events=args.events
            )
            covered = np.isfinite(blocks).mean(axis=1) >= 0.75
            paths = base.detector_paths(blocks, blocks.shape[1], require_consecutive=False)
            paths_s = perf_counter() - started
            policies = ("fixed", "fixed_phase", "fixed_guard") if profile == "fixed" else ("mode",)
            for policy in policies:
                started = perf_counter()
                for detector, path in paths.items():
                    name = "mean_60s" if detector == "mean_6h" else detector
                    for meta, frame, stats, _ in rank(
                        path,
                        covered,
                        bank,
                        starts,
                        minutes,
                        phased=policy in ("fixed_phase", "fixed_guard"),
                        pool_guard=policy == "fixed_guard",
                        proxy_null=proxy,
                        daily=True,
                    ):
                        tags = dict(profile=policy, detector=name, minutes=minutes, **meta)
                        rows.append(frame.assign(**tags))
                        proxy_stats = (
                            base.summarize(frame.loc[proxy], starts[proxy], daily=True) if args.events else stats
                        )
                        summaries.append({**tags, **stats, **proxy_stats})
                        if args.events:
                            events.extend(
                                {**tags, **event} for event in outcomes(frame, path[len(bank) :], starts, minutes, meta)
                            )
                timings.append(
                    {
                        "profile": policy,
                        "minutes": minutes,
                        "fit_s": fit_s,
                        "paths_s": paths_s,
                        "rank_summary_s": perf_counter() - started,
                    }
                )
    raw = pd.concat(rows, ignore_index=True)
    raw.to_csv(output / "windows.csv.gz", index=False)
    if events:
        pd.DataFrame(events).to_csv(output / "events.csv", index=False)
    pd.DataFrame(summaries).to_csv(output / "summary.csv", index=False)
    pd.DataFrame(timings).to_csv(output / "timing.csv", index=False)
    group = raw[raw.scope.eq("group")]
    matched(group).to_csv(output / "paired.csv", index=False)
    matched_bonferroni(raw[raw.scope.eq("bonferroni")]).to_csv(output / "address_burden.csv", index=False)
    phase = group[group.available & group.proxy_null].assign(
        clock_phase=lambda d: (d.start_second % 86400) // 21600, flagged=lambda d: d.flag_second.notna()
    )
    phase_counts = phase.groupby(["profile", "detector", "minutes", "level", "clock_phase"]).flagged.agg(
        flags="sum", windows="size"
    )
    phase_counts.to_csv(output / "phase_counts.csv")
    plot_phases(phase_counts, output / "hourly_phases.png")
    print(f"{len(raw):,} raw ranks · {len(summaries)} summaries · {len(events)} scored incident tests", flush=True)


if __name__ == "__main__":
    main()
