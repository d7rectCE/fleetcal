"""Compute common-support and duration-matched diagnostics for the frozen E32 replay."""

import math

import matplotlib
import numpy as np
import pandas as pd
import replay_2020 as exp

matplotlib.use("Agg")
from matplotlib import pyplot as plt

OUTPUT = exp.ROOT / "results" / "full"
HOUR = 3600
DAY = 86400


def group_results():
    fields = [
        "scope",
        "profile",
        "detector",
        "minutes",
        "level",
        "start_second",
        "available",
        "flag_second",
        "proxy_null",
    ]
    chunks = []
    for frame in pd.read_csv(OUTPUT / "windows.csv.gz", usecols=fields, chunksize=250_000):
        chunks.append(frame[frame.scope.eq("group") & frame.level.isin((0.05, 0.20))])
    return pd.concat(chunks, ignore_index=True)


def matched(frame):
    by = ["profile", "detector", "minutes", "level"]
    identity = [*by[1:], "start_second"]
    current = frame.loc[~frame.profile.eq("fixed")]
    fixed = frame[frame.profile.eq("fixed")]
    joined = current.merge(fixed, how="inner", on=identity, suffixes=("", "_fixed"), validate="many_to_one")
    common = joined.proxy_null & joined.proxy_null_fixed & joined.available & joined.available_fixed
    rows = joined.loc[common].assign(
        day=lambda d: d.start_second // DAY,
        alarms=lambda d: d.flag_second.notna(),
        alarms_fixed=lambda d: d.flag_second_fixed.notna(),
    )
    by_day = rows.groupby([*by, "day"]).agg(
        windows=("alarms", "size"), candidate_flags=("alarms", "sum"), fixed_flags=("alarms_fixed", "sum")
    )
    days = by_day.assign(candidate_flag_day=by_day.candidate_flags > 0, fixed_flag_day=by_day.fixed_flags > 0)
    return (
        days.groupby(by)
        .agg(
            common_proxy=("windows", "sum"),
            candidate_flags=("candidate_flags", "sum"),
            fixed_flags=("fixed_flags", "sum"),
            common_days=("windows", "size"),
            candidate_flag_days=("candidate_flag_day", "sum"),
            fixed_flag_days=("fixed_flag_day", "sum"),
        )
        .reset_index()
    )


def control_counts(frame, observed):
    origin = exp.seconds(exp.TEST_START)
    stop = exp.seconds(exp.END)
    assert np.array_equal(frame.start_second, np.arange(origin, stop, HOUR))
    usable_tick = np.r_[False, (observed & frame.available.to_numpy()[:, None]).ravel()]
    alarms = np.sort(frame.flag_second.dropna().to_numpy())
    clean = frame.proxy_null.to_numpy()
    for i, (onset, end) in enumerate(exp.EVENTS, start=1):
        start = exp.seconds(onset)
        duration = exp.seconds(end) - start
        for span, delay in (("early", min(duration, HOUR)), ("documented", duration)):
            step = math.ceil(delay / DAY) * DAY
            null = opportunities = hits = 0
            for control in range(origin + start % DAY, stop - delay + 1, step):
                endpoint = control + delay
                # All windows intersecting the half-open control interval must be free of the event buffer.
                touching = slice((control - origin) // HOUR, math.ceil((endpoint - origin) / HOUR))
                if not clean[touching].all():
                    continue
                null += 1
                first = (control - origin) // exp.STEP + 1
                last = math.ceil((endpoint - origin) / exp.STEP)
                if not usable_tick[first:last].any():
                    continue
                opportunities += 1
                j = np.searchsorted(alarms, control, side="right")
                hits += int(j < len(alarms) and alarms[j] < endpoint)
            yield {
                "event": i,
                "span": span,
                "duration_s": delay,
                "control_intervals": null,
                "control_opportunities": opportunities,
                "control_hits": hits,
            }


def phase_support(values, keys, fit_end):
    for name in ("fixed", "clock", "mode", "mode_clock"):
        normalized, fitted = exp.base.profile(values, keys[name], fit_end)
        sizes = pd.DataFrame(fitted, columns=["key", "channel", "n", "center", "scale"]).groupby("key").n.min()
        for i, (start, end) in enumerate(exp.EVENTS, start=1):
            a, b = exp.seconds(start), exp.seconds(end)
            bins = np.arange(a // exp.STEP + 1, math.ceil(min(b, a + HOUR) / exp.STEP)) - 1
            raw = np.isfinite(values[bins]).all(axis=1)
            supported = np.isfinite(normalized[bins]).all(axis=1)
            classes = pd.Series(keys[name][bins][raw & ~supported]).value_counts()
            yield {
                "profile": name,
                "event": i,
                "raw_joint_bins": int(raw.sum()),
                "profile_joint_bins": int(supported.sum()),
                "unsupported_groups": ", ".join(
                    f"{key}:{count} (fit={sizes.get(key, 0)})" for key, count in classes.items()
                ),
            }


def render(summary, events):
    selected = summary[
        summary.detector.eq("cusum") & summary.scope.eq("group") & summary.minutes.eq(60) & summary.level.eq(0.05)
    ]
    hits = events[
        events.detector.eq("cusum")
        & events.scope.eq("group")
        & events.minutes.eq(60)
        & events.level.eq(0.05)
        & events.span.eq("early")
    ]
    order = exp.POLICIES
    names = [
        "Постоянная",
        "Календарь",
        "По командам",
        "Команды +\nкалендарь",
        "Постоянная +\nфазовый банк",
        "Команды +\nфазовый банк",
    ]
    position = np.arange(len(order))
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 6.1), sharex=True, layout="constrained")
    axes[0].bar(position, 100 * selected.set_index("profile").loc[list(order), "proxy_rate"], color="#98634f")
    axes[0].axhline(5, color=".35", linewidth=1, linestyle="--", label="Номинал 5%")
    axes[0].set_ylabel("Флаги вне журнала, %")
    axes[0].legend(frameon=False)
    totals = hits.groupby("profile")[["opportunity", "timely"]].sum().loc[list(order)]
    axes[1].bar(position, totals.opportunity, color="#c4d3d8", label="Была возможность выпустить скор")
    axes[1].bar(position, totals.timely, color="#326963", label="Флаг в первый час")
    axes[1].set_ylabel("Утечки из четырёх")
    axes[1].set_ylim(0, 5.3)
    axes[1].set_yticks(range(5))
    axes[1].set_xticks(position, names)
    axes[1].legend(frameon=False, loc="upper right")
    fig.suptitle("MetroPT-3, часовой групповой CUSUM при 0,05")
    fig.savefig(OUTPUT / "hourly_cusum.png", dpi=165)
    plt.close(fig)


def main():
    raw = group_results()
    matched(raw).to_csv(OUTPUT / "paired_levels.csv", index=False)
    proxy = raw[raw.proxy_null & raw.available].assign(
        phase=lambda data: data.start_second % DAY // (6 * HOUR), flagged=lambda data: data.flag_second.notna()
    )
    proxy.groupby(["profile", "detector", "minutes", "level", "phase"]).flagged.agg(windows="size", flags="sum").to_csv(
        OUTPUT / "phase_counts.csv"
    )
    values, mode, grid, _ = exp.load()
    keys = exp.base.profile_keys(mode)
    keys["clock"] = (grid.day_of_week.to_numpy() >= 5) * 4 + grid.hour.to_numpy() // 6
    keys["mode_clock"] = np.where(keys["mode"] >= 0, keys["mode"] * 8 + keys["clock"], -1)
    fit_end = exp.base.START + (exp.FIT_END - exp.START)
    pd.DataFrame(phase_support(values, keys, fit_end)).to_csv(OUTPUT / "event_support.csv", index=False)

    fixed, _ = exp.base.profile(values, keys["fixed"], fit_end)
    blocks, bank, _ = exp.split_windows(fixed, 60, smoke=False)
    path = exp.base.detector_paths(blocks, blocks.shape[1], require_consecutive=False)["cusum"]
    observed = np.isfinite(path[len(bank) :]).any(axis=2)
    eligible = raw[raw.profile.isin(("fixed", "fixed_phase")) & raw.detector.eq("cusum") & raw.minutes.eq(60)]
    rows = []
    for (profile, level), frame in eligible.groupby(["profile", "level"]):
        rows.extend({"profile": profile, "level": level, **row} for row in control_counts(frame, observed))
    pd.DataFrame(rows).to_csv(OUTPUT / "duration_controls.csv", index=False)
    render(pd.read_csv(OUTPUT / "summary.csv"), pd.read_csv(OUTPUT / "events.csv"))


if __name__ == "__main__":
    main()
