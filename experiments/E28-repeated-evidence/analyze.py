"""Summarize measured coverage, marginal false flags and causal timing."""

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
SEEDS = (72800, 72801)
REPEATS = 4000
WIND_KEYS = ["farm", "year", "detector", "scope", "parts", "confirmations", "nominal"]


def ratio(a, b):
    return a / b if b else None


def resample(counts):
    if not counts.size or not counts[:, 0].any():
        return "[null, null]"
    limits = []
    for seed in SEEDS:
        idx = np.random.default_rng(seed).integers(len(counts), size=(REPEATS, len(counts)))
        sums = counts[idx].sum(axis=1)
        sums = sums[sums[:, 0] > 0]
        limits.append(np.quantile(sums[:, 1] / sums[:, 0], [0.025, 0.975]).tolist() if len(sums) else None)
    return json.dumps(limits)


def wind_counts(group):
    null = group.proxy_null & group.available
    flag = group.hour.gt(0)
    event_flag = flag & group.event
    denom = int(null.sum())
    errors = int((null & flag).sum())
    detected = int(group.timely.sum())
    units = group.assign(n=null, y=null & flag, e=group.event, t=group.timely)
    counts = units.groupby("period")[["n", "y", "e", "t"]].sum().to_numpy()
    upper = None
    if denom and group.scope.iloc[0].startswith("park"):
        upper = float(beta.ppf(0.95, errors + 1, denom - errors)) if errors < denom else 1.0
    return {
        "calendar": len(group),
        "bank_min": int(group.bank.min()),
        "bank_max": int(group.bank.max()),
        "available": int(group.available.sum()),
        "proxy_total": int(group.proxy_null.sum()),
        "proxy_available": denom,
        "proxy_flags": errors,
        "proxy_rate": ratio(errors, denom),
        "proxy_iid_upper": upper,
        "proxy_ci": resample(counts[:, :2]),
        "flags": int(flag.sum()),
        "flags_on_proxy_member_outside_full_proxy": (
            int((~group.proxy_null & group.on_proxy_member.eq(True)).sum())
            if group.scope.iloc[0] != "park_global"
            else None
        ),
        "events": int(group.event.sum()),
        "opportunities": int((group.available & group.opportunity).sum()),
        "event_flags": int(event_flag.sum()),
        "timely": detected,
        "timely_ci": resample(counts[:, 2:]),
        "median_first": group.loc[flag, "hour"].median(),
        "median_offset": group.loc[group.timely, "offset"].median(),
    }


def paired_wind(frame):
    addressed = frame[frame.scope.eq("park_addressed")]
    keys = ["farm", "period", "year", "detector", "nominal"]
    new = addressed[addressed.parts.eq(5) & addressed.confirmations.eq(2)]
    results = []
    variants = {
        "direct": addressed[addressed.parts.eq(1)],
        "one_of_five": addressed[addressed.parts.eq(5) & addressed.confirmations.eq(1)],
    }
    by = ["farm", "year", "detector", "nominal"]
    for name, base in variants.items():
        paired = new.merge(base, on=keys, suffixes=("", "_base"), validate="1:1")
        for identity, g in paired.groupby(by):
            shared = g.available & g.available_base
            null = shared & g.proxy_null & g.proxy_null_base
            before = null & g.hour_base.gt(0)
            after = null & g.hour.gt(0)
            event = shared & g.event & g.opportunity & g.opportunity_base
            results.append(
                {
                    **dict(zip(by, identity, strict=True)),
                    "benchmark": name,
                    "common_proxy": int(null.sum()),
                    "proxy_before": int(before.sum()),
                    "proxy_after": int(after.sum()),
                    "extra_proxy": int((after & ~before).sum()),
                    "common_events": int(event.sum()),
                    "timely_before": int((event & g.timely_base).sum()),
                    "timely_after": int((event & g.timely).sum()),
                }
            )
    return pd.DataFrame(results)


def wind_bonferroni(frame):
    key = ["farm", "year", "detector", "parts", "confirmations", "nominal"]
    local = frame[frame.scope.eq("bonferroni")].assign(flag=lambda x: x.hour.gt(0))
    months = local.groupby([*key, "period"]).agg(
        proxy=("proxy_null", "all"),
        any_ready=("available", "any"),
        all_ready=("available", "all"),
        flags=("flag", "sum"),
        achievable=("available", "sum"),
    )
    summary = []
    for group, g in months.groupby(key):
        proxy = g.proxy
        active = proxy & g.any_ready
        summary.append(
            {
                **dict(zip(key, group, strict=True)),
                "months": len(g),
                "any_ready": int(g.any_ready.sum()),
                "all_ready": int(g.all_ready.sum()),
                "max_models_ready": int(g.achievable.max()),
                "proxy_months": int(proxy.sum()),
                "proxy_ready_months": int(active.sum()),
                "proxy_flags": int(g.loc[proxy, "flags"].sum()),
                "flags_per_proxy_month": g.loc[proxy, "flags"].mean(),
                "flags_per_ready_proxy_month": g.loc[active, "flags"].mean(),
            }
        )
    return pd.DataFrame(summary)


def hydraulic_summary(frame):
    keys = ["case", "parts", "confirmations", "level", "address"]
    rows = []
    for key, group in frame.groupby(keys):
        defined = group.false_alert.notna()
        false = group.false_alert.eq(True)
        true = group.true_assignment.eq(True)
        role_counts = group.assign(n=defined, y=false).groupby(["seed", "draw"])[["n", "y"]].sum().to_numpy()
        expected = np.divide(
            role_counts[:, 1], role_counts[:, 0], out=np.zeros(len(role_counts)), where=role_counts[:, 0] > 0
        )
        rows.append(
            {
                **dict(zip(keys, key, strict=True)),
                "roles": len(group),
                "available": int(group.available.sum()),
                "alarm_rate": float(group.alarm.mean()),
                "false_rate": ratio(int(false.sum()), int(defined.sum())),
                "max_false_per_draw": float(expected.max()) if defined.any() else None,
                "false_ci": resample(role_counts),
                "true_assignment_rate": float(true.mean())
                if group.address.iloc[0] and group.case.iloc[0] != "normal"
                else None,
                "true_median_first": group.loc[true, "hour"].median(),
            }
        )
    return pd.DataFrame(rows)


def plot(summary, hydro, path):
    fig, (left, right) = plt.subplots(1, 2, figsize=(11.7, 4.5), layout="constrained")
    winds = summary[
        summary.year.eq("all")
        & summary.detector.eq("cusum")
        & summary.scope.eq("park_addressed")
        & summary.parts.eq(5)
        & summary.confirmations.eq(1)
    ]
    for farm, group in winds.groupby("farm"):
        a = group.sort_values("nominal")
        (line,) = left.plot(a.nominal, a.event_flags / a.events, "o--", label=f"{farm}, закрытие")
        left.plot(a.nominal, a.timely / a.events, "s-", color=line.get_color(), label=f"{farm}, вовремя")
    for method, parts, order in (("Целый цикл", 1, 1), ("Два отрезка из трёх", 3, 2)):
        a = hydro[hydro.case.eq("pressure") & hydro.address & hydro.parts.eq(parts) & hydro.confirmations.eq(order)]
        right.plot(a.level, a.true_assignment_rate, "o-", label=method)
    for ax in (left, right):
        ax.set_xticks([0.05, 0.1, 0.2], ["0,05", "0,10", "0,20"])
        ax.legend(frameon=False)
        ax.set_xlabel("Бюджет за период")
        ax.set_ylim(-0.03, 1.03)
        ax.grid(alpha=0.25)
    left.set_title("SCADA, события журнала")
    left.set_ylabel("Доля выделенных событий")
    right.set_title("ZeMA, замена измеренного давления")
    right.set_ylabel("Доля правильных назначений")
    fig.savefig(path, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    folder = ROOT / "results" / ("smoke" if args.smoke else "full")
    wind = pd.read_csv(folder / "wind.csv", dtype={"year": str})
    periods = pd.concat([wind, wind.assign(year="all")], ignore_index=True)
    summary = pd.DataFrame(
        [{**dict(zip(WIND_KEYS, key, strict=True)), **wind_counts(g)} for key, g in periods.groupby(WIND_KEYS)]
    )
    hydro = hydraulic_summary(pd.read_csv(folder / "hydraulic.csv"))
    summary.to_csv(folder / "wind_summary.csv", index=False)
    paired_wind(periods).to_csv(folder / "wind_paired.csv", index=False)
    wind_bonferroni(periods).to_csv(folder / "wind_bonferroni.csv", index=False)
    hydro.to_csv(folder / "hydraulic_summary.csv", index=False)
    plot(summary, hydro, folder / "timing-and-hits.png")
    print(f"{len(summary)} SCADA summaries, {len(hydro)} ZeMA summaries")


if __name__ == "__main__":
    main()
