"""Check directional weighting of frozen CARE forecast residuals."""

import argparse
import json
import runpy
from collections.abc import Iterable
from itertools import islice
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy, PeriodCalibration, PeriodMonitor

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E97 = runpy.run_path(str(EXPERIMENTS / "E97-care-log-loss" / "replay.py"))
E96, E95, E75, E13 = (E97[name] for name in ("E96", "E95", "E75", "E13"))
SITES, ADDRESSES = E96["SITES"], E96["ADDRESSES"]
DAY = E96["DAY"]
CLOCKS = {"hourly": range(1, DAY + 1), "six_hourly": (6, 12, 18, 24)}


class DirectionalPolicy(LossPathPolicy):
    """Score the larger direction with a common observation denominator."""

    def scores(self, losses):
        values = tuple(losses)
        positive = super().scores(None if x is None else max(x, 0.0) for x in values)
        negative = super().scores(None if x is None else max(-x, 0.0) for x in values)
        for a, b in zip(positive, negative, strict=True):
            yield None if a is None else max(a, b)

    def calibrate(self, reference_losses, *, level):
        maxima = [max((x for x in self.scores(row) if x is not None), default=-1.0) for row in reference_losses]
        period = PeriodCalibration(
            maxima, horizon=self.horizon, level=level, maximum_replacements=sum(m < 0 for m in maxima)
        )
        return DirectionalCalibration(self, period)


class DirectionalCalibration:
    def __init__(self, policy, period):
        self.policy = policy
        self.period = period

    def first(self, losses: Iterable[float | None]):
        values = tuple(losses)
        padded = values + (None,) * (self.policy.horizon - len(values))
        monitor = PeriodMonitor(self.period)
        for score in islice(self.policy.scores(padded), len(values)):
            monitor.observe(score)
        return monitor.result().alarm_at


def replay_directional(calibration, day):
    return calibration.first(E75["loss_values"](day))


def options(clock):
    return {
        "scaled": (
            LossPathPolicy(DAY, clock, minimum_targets=6),
            LossPathPolicy(DAY, (DAY,), minimum_targets=18),
        ),
        "directional": (
            DirectionalPolicy(DAY, clock, minimum_targets=6),
            DirectionalPolicy(DAY, (DAY,), minimum_targets=18),
        ),
    }


def sign_scaled(args, fit_stop, *, changed=None):
    source, _, hourly, _, channels, exogenous = args
    frame = hourly[0] if changed is None else changed
    residual, count = source["residuals"](frame, fit_stop)
    assert count >= 1296
    signed = residual["context"][:, :2]
    context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
    scaled, records = E95["scaled_losses"](context, np.abs(signed), fit_stop)
    return np.copysign(scaled, signed), records


def episode(args, archived, profile, smoke):
    source, meta, hourly, flags, _, _ = args
    frame, split, onset, _ = hourly
    output = {}
    signed = None
    if archived["available"]:
        signed, settings = sign_scaled(args, source["FIT_HOURS"])
        assert settings == profile
        if smoke:
            first = split + 3
            altered = frame.copy()
            altered.iloc[first:] += 10
            other, other_settings = sign_scaled(args, source["FIT_HOURS"], changed=altered)
            assert other_settings == settings
            np.testing.assert_array_equal(signed[:first], other[:first])

    for schedule, clock in CLOCKS.items():
        for name, policies in options(clock).items():
            monitored = signed if name == "directional" or signed is None else np.abs(signed)
            case, days, bank = E75["episode"](
                source,
                meta,
                hourly=hourly,
                status_hours=flags,
                score_losses=lambda *_, values=monitored: values,
                policies=policies,
                replay_alert=replay_directional if name == "directional" else E75["alert"],
            )
            assert all(row["end_exclusive"] <= frame.index[split] for row in bank)
            if "prediction_start" in archived:
                case["prediction_start"] = frame.index[split].isoformat()
            fixed = E95["TIMING"]
            assert {k: v for k, v in case.items() if k not in fixed} == {
                k: v for k, v in archived.items() if k not in fixed
            }
            endpoints = ([], [None, None])
            if (schedule, name) == ("hourly", "directional") and days:
                endpoints = E96["path_endpoints"](monitored, split, onset, case, pd.DataFrame(days), policy=policies[0])
            output[schedule, name] = case, days, endpoints
    return output


def evaluate(site, smoke):
    folder = E96["E95_ROOT"] / "results"
    cases = json.loads((folder / f"episodes-{site}.json").read_text(encoding="utf-8"))
    archived = {x["episode"]: x for x in cases}
    profiles = {
        x["episode"]: x["scales"] for x in json.loads((folder / f"scales-{site}.json").read_text(encoding="utf-8"))
    }
    collection = {(clock, name): ([], []) for clock in CLOCKS for name in ("scaled", "directional")}
    normal, targets = [], [[], []]
    for j, args in enumerate(E95["site_inputs"](site)):
        event = args[1].event_id
        for key, (case, days, (peaks, windows)) in episode(args, archived[event], profiles.get(event), smoke).items():
            collection[key][0].append(case)
            collection[key][1].extend(days)
            normal.extend(peaks)
            for i, interval in enumerate(windows):
                if interval is not None:
                    padded = np.pad(interval, ((0, 2 - len(interval)), (0, 0)), constant_values=-np.inf)
                    targets[i].append((event, padded))
        if smoke and j == 2:
            break

    records = {}
    decisions = {}
    for schedule in CLOCKS:
        old, before = collection[schedule, "scaled"]
        new, after = collection[schedule, "directional"]
        before, after = pd.DataFrame(before), pd.DataFrame(after)
        keys = ["episode", "asset", "label", "start", "calendar_hours", "paired_hours"]
        pd.testing.assert_frame_equal(before[keys], after[keys])
        if schedule == "hourly" and not smoke:
            saved = pd.read_csv(folder / f"decisions-{site}.csv", parse_dates=["start"])
            pd.testing.assert_frame_equal(before, saved, check_dtype=False, rtol=1e-14, atol=1e-14)
            assert old == cases
        baseline, candidate = E75["summary"](old, before), E75["summary"](new, after)
        records[schedule] = {
            "baseline": baseline,
            "directional": candidate,
            "paired_false": E95["paired"](before, after),
            "paired_targets": E97["paired_targets"](old, new),
            "observed_screen": E95["screen"](baseline, candidate),
        }
        decisions[schedule] = after
    return records, decisions, E96["collect_series"](normal, targets)


def comparison(records, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), layout="constrained")
    x = np.arange(6)
    labels = [f"{site}\n{address}" for site in SITES for address in ("мощность", "масло")]
    for i, method in enumerate(("baseline", "directional")):
        groups = [records[site]["hourly"][method] for site in SITES]
        axes[0].bar(
            x + (i - 0.5) * 0.34,
            [m["false"] / g["normal_scored_days"] for g in groups for m in g["models"]],
            width=0.34,
            label=("Модуль", "Преобладающий знак")[i],
        )
        axes[1].bar(x + (i - 0.5) * 0.34, [m["hits"] / m["target"] for g in groups for m in g["models"]], width=0.34)
    for axis, level in zip(axes, (0.025, 0.6), strict=True):
        axis.axhline(level, color="0.45", linestyle="--")
        axis.set_xticks(x, labels, fontsize=9)
    axes[0].legend(fontsize=9)
    axes[0].set_ylabel("Ложные адреса за сутки")
    axes[1].set_ylabel("Доля целевых случаев в срок")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        policy = DirectionalPolicy(4, (2, 4), minimum_targets=2)
        assert list(policy.scores([1, -3, None, 4])) == [None, 1.5, None, 5 / 3]
        assert list(policy.scores([-1, 3, None, -4])) == [None, 1.5, None, 5 / 3]
    output = HERE / "results"
    if not args.smoke:
        output.mkdir(exist_ok=True)
    records, banks = {}, {}
    for site in SITES:
        records[site], decisions, banks[site] = evaluate(site, args.smoke)
        if not args.smoke:
            for schedule, rows in decisions.items():
                rows.to_csv(output / f"decisions-{site}-{schedule}.csv", index=False)
    if args.smoke:
        print("Passed sign symmetry, unchanged predictions, frozen scales, and causal prefixes.")
        return
    frontier = {
        name: {
            **{site: E96["frontier"]({site: banks[site][i]}, {}) for site in SITES},
            "common": E96["frontier"]({site: banks[site][i] for site in SITES}, {}),
        }
        for i, name in enumerate(ADDRESSES)
    }
    transfer = {site: E96["transfer"](banks, site) for site in SITES}
    result = {"sites": records, "frontier": frontier, "transfer": transfer}
    (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(
        output / "scores.npz",
        **{
            f"{site}_{name}_{key}": value
            for site, addresses in banks.items()
            for name, rows in zip(ADDRESSES, addresses, strict=True)
            for key, value in rows.items()
        },
    )
    comparison(records, output / "comparison.png")


if __name__ == "__main__":
    main()
