"""Summarize coverage, empirical proxy risk, timing and phase diagnostics."""

import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy.stats import beta

matplotlib.use("Agg")
from matplotlib import pyplot as plt

ROOT = Path(__file__).resolve().parent
KEY = ["farm", "scope", "year", "detector", "policy", "divisions"]
BUDGET = 0.05
SEEDS = (72700, 72701)
REPEATS = 4000


def frac(numerator, denominator):
    return numerator / denominator if denominator else None


def interval(frame, denominator, hits):
    data = frame.assign(n=denominator, y=hits).groupby("period")[["n", "y"]].sum().to_numpy()
    if len(data) < 4 or not data[:, 0].any():
        return [None, None]
    result = []
    for seed in SEEDS:
        idx = np.random.default_rng(seed).integers(len(data), size=(REPEATS, len(data)))
        sums = data[idx].sum(axis=1)
        positive = sums[:, 0] != 0
        values = sums[:, 1][positive] / sums[:, 0][positive]
        result.append(np.quantile(values, [0.025, 0.975]).tolist() if len(values) else None)
    return result


def summarize(frame):
    eligible = frame.available
    proxy = frame.proxy_null
    null = eligible & proxy
    hit = null & frame.flag
    n, k = int(null.sum()), int(hit.sum())
    iid_upper = None
    if n and frame.scope.iloc[0] == "park":
        iid_upper = float(beta.ppf(0.95, k + 1, n - k)) if k < n else 1.0
    timely = frame.timely
    div = int(frame.divisions.iloc[0])
    extra = {}
    for level in (0.1, 0.2):
        usable = frame.empirical_tail.notna() & frame.minimum_p.le(level)
        small = usable & frame.empirical_tail.le(level)
        suffix = int(100 * level)
        extra[f"proxy_n_at_{suffix}"] = int((usable & proxy).sum())
        extra[f"proxy_below_{suffix}"] = int((small & proxy).sum())
        extra[f"event_n_at_{suffix}"] = int((usable & frame.event).sum())
        extra[f"event_below_{suffix}"] = int((small & frame.event).sum())
    return {
        "horizon": 720 // div,
        "total": len(frame),
        "bank_min": int(frame.bank.min()),
        "bank_max": int(frame.bank.max()),
        "needed": 20 * div - 1,
        "available": int(eligible.sum()),
        "coverage": float(eligible.mean()),
        "slot_coverage": float(frame.covered_slots.mean() / div),
        "proxy_total": int(proxy.sum()),
        "proxy_available": n,
        "proxy_flags": k,
        "rate_on_available": frac(k, n),
        "flags_per_proxy_month": frac(k, int(proxy.sum())),
        "proxy_interval": json.dumps(interval(frame, null, hit)),
        "proxy_upper_iid": iid_upper,
        "events": int(frame.event.sum()),
        "opportunity": int((frame.opportunity & eligible).sum()),
        "timely": int(timely.sum()),
        "timely_rate": frac(int(timely.sum()), int(frame.event.sum())),
        "timely_interval": json.dumps(interval(frame, frame.event, timely)),
        "median_release_hour": frame.loc[frame.flag, "hour"].median(),
        "median_event_offset": frame.loc[timely, "offset"].median(),
        "flags_on_proxy_member": int(frame.flag_on_proxy_member.sum()),
        "proxy_member_flags_outside_full_proxy": int((~proxy & frame.flag_on_proxy_member).sum()),
        **extra,
    }


def paired(frame):
    park = frame[frame.scope.eq("park") & frame.detector.eq("cusum")].copy()
    candidate = park[park.policy.eq("no_stop_6h") & park.divisions.ne(1)]
    primary = ["farm", "year", "period"]
    rows = []
    for policy in ("telemetry", "no_stop_6h"):
        baseline = park[park.divisions.eq(1) & park.policy.eq(policy)]
        match = candidate.merge(baseline, on=primary, suffixes=("", "_direct"), validate="m:1")
        for key, group in match.groupby(["farm", "year", "divisions"]):
            common = group.available & group.available_direct
            proxy = common & group.proxy_null & group.proxy_null_direct
            events = common & group.opportunity & group.opportunity_direct
            kept = group.timely & group.selected.eq(group.selected_direct)
            before = proxy & group.flag_direct
            after = proxy & group.flag
            rows.append(
                {
                    **dict(zip(("farm", "year", "divisions"), key, strict=True)),
                    "direct_policy": policy,
                    "common_proxy": int(proxy.sum()),
                    "direct_proxy_flags": int(before.sum()),
                    "segmented_proxy_flags": int(after.sum()),
                    "additional_proxy_months": int((after & ~before).sum()),
                    "common_event_opportunities": int(events.sum()),
                    "direct_timely": int((events & group.timely_direct).sum()),
                    "segmented_timely": int((events & group.timely).sum()),
                    "lost_direct_timely": int((events & group.timely_direct & ~kept).sum()),
                    "equal_observed_level": bool(proxy.any() and int(before.sum()) == int(after.sum())),
                }
            )
    return pd.DataFrame(rows)


def slot_checks(slots):
    tails = slots["tail"]
    level = BUDGET / slots.divisions
    admitted = slots.proxy & tails.notna() & slots.floor.le(level)
    slots = slots.assign(
        admitted=admitted,
        alarm=admitted & tails.le(level),
    )
    key = ["farm", "year", "detector", "policy", "divisions"]
    output = []
    for field in ("slot", "quarter"):
        counts = (
            slots.groupby([*key, field])[["proxy", "admitted", "alarm"]]
            .sum()
            .reset_index()
            .rename(columns={field: "stratum"})
            .assign(group=field)
        )
        output.append(counts)
    return pd.concat(output, ignore_index=True)


def figure(summary, path):
    target = summary[
        summary.scope.eq("park")
        & summary.year.eq("all")
        & summary.detector.eq("cusum")
        & summary.policy.eq("no_stop_6h")
    ]
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    divisions = sorted(target.divisions.unique())
    positions = np.arange(len(divisions))
    for farm, part in target.groupby("farm"):
        part = part.set_index("divisions").loc[divisions]
        left.plot(positions, part.bank_min / part.needed, "o-", label=farm)
        right.plot(positions, part.timely.where(part.available.gt(0)), "o-", label=farm)
    left.axhline(1, color="0.4", linestyle="--")
    left.set_ylabel("Совместная опора / минимум для 0,05")
    right.set_ylabel("Своевременные парковые попадания")
    right.set_yticks(np.arange(target.timely.max() + 1))
    for ax in (left, right):
        ax.set_xticks(positions, [str(720 // d) for d in divisions])
        ax.set_xlabel("Длина отрезка, ч")
        ax.grid(alpha=0.2)
    left.legend(frameon=False)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    root = ROOT / "results" / ("smoke" if args.smoke else "full")
    raw = pd.read_csv(root / "decisions.csv", dtype={"year": str})
    raw = pd.concat([raw, raw.assign(year="all")], ignore_index=True)
    summary = pd.DataFrame(
        [{**dict(zip(KEY, key, strict=True)), **summarize(group)} for key, group in raw.groupby(KEY)]
    )
    summary.to_csv(root / "summary.csv", index=False)
    paired(raw).to_csv(root / "paired.csv", index=False)
    slot_checks(pd.read_csv(root / "slots.csv")).to_csv(root / "slot_checks.csv", index=False)
    figure(summary, root / "bank-and-events.png")
    print(f"{len(summary)} summary rows")


if __name__ == "__main__":
    main()
