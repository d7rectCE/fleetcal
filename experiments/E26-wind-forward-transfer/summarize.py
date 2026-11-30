"""Summarize forward SCADA replay by synchronized validation window."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
SEEDS = (72100, 72101)
REPEATS = 4000
TAIL_LEVELS = (0.05, 0.10, 0.20, 0.50)
KEYS = ["farm", "scope", "year", "detector", "release", "bank_policy", "budget"]
COMPARE = ["farm", "scope", "year", "budget"]


def ratio(count, total):
    return count / total if total else None


def clustered_intervals(records, denom, numerator):
    counts = records.assign(n=denom, hits=numerator).groupby("period")[["n", "hits"]].sum().to_numpy()
    if len(counts) < 4 or not counts[:, 0].any():
        return [[None, None] for _ in SEEDS]
    endpoints = []
    for seed in SEEDS:
        sample = np.random.default_rng(seed).integers(len(counts), size=(REPEATS, len(counts)))
        total = counts[sample].sum(axis=1)
        nonempty = total[:, 0] > 0
        estimates = total[nonempty, 1] / total[nonempty, 0]
        endpoints.append(np.quantile(estimates, [0.025, 0.975]).tolist() if estimates.size else [None, None])
    return endpoints


def estimates(records):
    use = records.available
    null = use & records.proxy_null
    false = null & records.flag
    timely = records.timely
    intervals = clustered_intervals(records, null, false)
    n, k = int(null.sum()), int(false.sum())
    iid_upper = float(beta.ppf(0.95, k + 1, n - k)) if 0 <= k < n else (1.0 if n else None)
    if records.scope.iloc[0] != "park":
        iid_upper = None
    return {
        "n": len(records),
        "bank_min": int(records.bank.min()),
        "bank_max": int(records.bank.max()),
        "n_available": int(use.sum()),
        "coverage": float(use.mean()),
        "n_proxy_total": int(records.proxy_null.sum()),
        "n_proxy": n,
        "proxy_flags": k,
        "proxy_rate": ratio(k, n),
        "proxy_flags_per_calendar_proxy": ratio(k, records.proxy_null.sum()),
        "proxy_intervals": json.dumps(intervals),
        "proxy_upper_iid_idealization": iid_upper,
        "flags_on_proxy_members": int(records.flag_on_proxy_member.sum()),
        "proxy_member_flags_per_available": ratio(records.flag_on_proxy_member.sum(), use.sum()),
        "event_windows": int(records.event.sum()),
        "event_opportunities": int(records.opportunity.sum()),
        "available_event_opportunities": int((use & records.opportunity).sum()),
        "timely": int(timely.sum()),
        "timely_rate": ratio(timely.sum(), records.event.sum()),
        "timely_intervals": json.dumps(clustered_intervals(records, records.event, timely)),
        "early": int(records.timing.eq("early").sum()),
        "late": int(records.timing.eq("after_end").sum()),
        "other_member": int(records.timing.eq("other_member").sum()),
        "median_event_offset_h": records.loc[timely, "delay_hours"].median() if timely.any() else None,
        "median_flag_hour": records.loc[records.flag, "hour"].median() if records.flag.any() else None,
    }


def compare(frame):
    cusum = frame[frame.detector.eq("cusum")]
    primary = cusum[cusum.release.eq("local10") & cusum.bank_policy.eq("no_stop_6h")]
    comparators = {
        "wide_local10": cusum[cusum.release.eq("local10") & cusum.bank_policy.eq("telemetry")],
        "same_bank_sync25": cusum[cusum.release.eq("sync25") & cusum.bank_policy.eq("no_stop_6h")],
        "same_bank_local25": cusum[cusum.release.eq("local25") & cusum.bank_policy.eq("no_stop_6h")],
    }
    rows = []
    for label, baseline in comparators.items():
        matched = primary.merge(baseline, on=COMPARE + ["unit", "period"], suffixes=("", "_base"), validate="1:1")
        for key, group in matched.groupby(COMPARE):
            common = group.available & group.available_base & group.opportunity & group.opportunity_base
            original = common & group.timely_base
            retained = original & group.timely & group.selected.eq(group.selected_base)
            n = int(original.sum())
            proxy = group.available & group.proxy_null
            coverage_ratio = ratio(group.available.sum(), group.available_base.sum())
            proxy_rate = ratio((proxy & group.flag).sum(), proxy.sum())
            retention = ratio(retained.sum(), n)
            rows.append(
                {
                    **dict(zip(COMPARE, key, strict=True)),
                    "comparator": label,
                    "n_common_events": int(common.sum()),
                    "base_timely_common": n,
                    "primary_timely_common": int((common & group.timely).sum()),
                    "retained_same_member": int(retained.sum()),
                    "retention": retention,
                    "coverage_ratio": coverage_ratio,
                    "primary_proxy_total": int(group.proxy_null.sum()),
                    "primary_proxy_n": int(proxy.sum()),
                    "primary_proxy_rate": proxy_rate,
                    "supports_primary": bool(
                        label == "wide_local10"
                        and coverage_ratio is not None
                        and coverage_ratio >= 0.90
                        and proxy_rate is not None
                        and proxy_rate <= 0.05
                        and retention is not None
                        and retention >= 0.70
                    ),
                }
            )
    return pd.DataFrame(rows)


def tail_grid(decisions):
    rows = []
    data = decisions[decisions.budget.eq("0.05")]
    for key, group in data.groupby(KEYS):
        proxy = group.proxy_null
        for level in TAIL_LEVELS:
            tested = proxy & group.empirical_tail.notna() & group.minimum_p.le(level)
            below = tested & group.empirical_tail.le(level)
            n, alarms = int(tested.sum()), int(below.sum())
            rows.append(
                {
                    **dict(zip(KEYS[:-1], key[:-1], strict=True)),
                    "nominal": level,
                    "n_proxy_total": int(proxy.sum()),
                    "n_at_level": n,
                    "below": alarms,
                    "rate": ratio(alarms, n),
                }
            )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=("legacy-smoke", "smoke", "full", "smoke-reconstructed", "full-reconstructed"))
    args = parser.parse_args()
    path = ROOT / "results" / args.run
    decisions = pd.read_csv(path / "decisions.csv")
    decisions["scope"] = np.where(decisions.unit.eq("park"), "park", "model")
    decisions["budget"] = np.where(decisions.level.eq(0.05), "0.05", "0.05/K")
    decisions = pd.concat([decisions, decisions.assign(year="all")], ignore_index=True)
    rows = [{**dict(zip(KEYS, key, strict=True)), **estimates(group)} for key, group in decisions.groupby(KEYS)]
    pd.DataFrame(rows).to_csv(path / "summary.csv", index=False)
    compare(decisions).to_csv(path / "paired.csv", index=False)
    tail_grid(decisions).to_csv(path / "tail_grid.csv", index=False)
    print(f"{args.run}: {len(rows)} grouped replay summaries")


if __name__ == "__main__":
    main()
