"""Evaluate finite-period betting under a known conditional loss tolerance."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
HORIZON = 60
DEADLINE = 20
STARTS = np.arange(1, HORIZON + 1, 10)
SEEDS = (77401, 77402)
SIZES = (2, 4)
SCHEDULES = (1, 5, HORIZON)
DELTA = 0.30


def bounds(hits, total, tail):
    lower = beta.ppf(tail, max(1, hits), total - hits + 1) if hits else 0.0
    upper = beta.ppf(1 - tail, hits + 1, max(1, total - hits)) if hits < total else 1.0
    return float(lower), float(upper)


def paths(random, total, changed, onset, stress):
    members = len(changed)
    last = np.zeros((total, members), dtype=bool)
    wealth = np.ones((len(STARTS), total, members))
    decision = np.zeros((len(SCHEDULES), total, members), dtype=np.uint8)
    cutoff = members / 0.05
    for tick in range(1, HORIZON + 1):
        bound = np.where(last, 0.18, 0.08)
        probability = bound + stress + DELTA * (onset[:, None] <= tick) * changed
        common = random.random((total, 1)) < 0.50
        sample = np.where(common, random.random((total, 1)), random.random((total, members)))
        last = sample < probability
        multiplier = 1 + DELTA / (bound * (1 - bound)) * (last - bound)
        active = np.searchsorted(STARTS, tick, side="right")
        wealth[:active] *= multiplier
        triggered = wealth.mean(axis=0) >= cutoff
        for index, step in enumerate(SCHEDULES):
            if tick % step == 0:
                alarms = decision[index]
                alarms[(alarms == 0) & triggered] = tick
    return decision


def summarize(decisions, changed, onset):
    total = len(onset)
    rows = []
    for step, alarms in zip(SCHEDULES, decisions, strict=True):
        false = [int(np.count_nonzero(alarms[:, i])) for i, value in enumerate(changed) if not value]
        upper = [bounds(n, total, 0.05 / len(changed))[1] for n in false]
        detected = []
        for model, value in enumerate(changed):
            if value:
                when = alarms[:, model]
                timely = (when >= onset) & (when < onset + DEADLINE)
                hits = int(timely.sum())
                detected.append(
                    {
                        "model": model,
                        "timely": hits,
                        "preempted": int(((when > 0) & (when < onset)).sum()),
                        "any_after": int((when >= onset).sum()),
                        "lower": bounds(hits, total, 0.05)[0],
                        "median_delay": float(np.median(when[timely] - onset[timely] + 1)) if hits else None,
                    }
                )
        rows.append(
            {
                "step": step,
                "false_counts": false,
                "ev": sum(false) / total,
                "ev_upper": sum(upper),
                "changed": detected,
            }
        )
    return rows


def replay(seed, members, smoke):
    random = np.random.default_rng(seed)
    total_null, total_alt = (60, 60) if smoke else (24_000, 6000)
    scenarios = [(np.zeros(members, dtype=bool), total_null, 0.0)]
    scenarios.extend((mask, total_alt, 0.0) for mask in np.eye(members, dtype=bool))
    scenarios.extend(
        [(np.ones(members, dtype=bool), total_alt, 0.0), (np.zeros(members, dtype=bool), total_null, 0.05)]
    )
    summary, artifact = [], {}
    for index, (changed, total, stress) in enumerate(scenarios):
        onset = random.integers(11, 22, size=total) if changed.any() else np.full(total, HORIZON + 1)
        decisions = paths(random, total, changed, onset, stress)
        if smoke:
            sparse = decisions[1] > 0
            assert np.all(decisions[0][sparse] <= decisions[1][sparse])
            assert np.all(decisions[0][sparse] > 0)
            for bound in [0.08, 0.18]:
                one = 1 + DELTA / (bound * (1 - bound)) * (1 - bound)
                zero = 1 - DELTA / (1 - bound)
                assert zero > 0 and np.isclose(bound * one + (1 - bound) * zero, 1)
        summary.append(
            {
                "changed": np.flatnonzero(changed).tolist(),
                "stress": stress,
                "trials": total,
                "schedules": summarize(decisions, changed, onset),
            }
        )
        artifact[f"clock_{seed}_{members}_{index}"] = onset
        artifact[f"decision_{seed}_{members}_{index}"] = decisions
    return {"seed": seed, "members": members, "scenarios": summary}, artifact


def plot(summary, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.5), layout="constrained")
    for record in summary:
        position = SIZES.index(record["members"])
        offset = -0.08 if record["seed"] == SEEDS[0] else 0.08
        for method, step in enumerate(SCHEDULES[:2]):
            worse = min(
                model["timely"] / scenario["trials"]
                for scenario in record["scenarios"]
                for model in scenario["schedules"][method]["changed"]
            )
            where = position + offset + (2 * method - 1) * 0.18
            label = f"Шаг {step}" if record["seed"] == SEEDS[0] and position == 0 else None
            axes[0].scatter(where, worse, color=f"C{method}", label=label)
            axes[1].scatter(where, record["scenarios"][0]["schedules"][method]["ev"], color=f"C{method}")
            axes[1].scatter(where, record["scenarios"][-1]["schedules"][method]["ev"], color=f"C{method}", marker="x")
    axes[0].axhline(0.60, color="0.4", linestyle="--")
    axes[0].set(ylabel="Минимальная доля в срок", ylim=(0, 1.05))
    axes[0].legend(loc="lower left")
    axes[1].axhline(0.05, color="0.4", linestyle="--")
    axes[1].set(ylabel="Ложные адреса за период", title="Кресты · неверный допуск")
    for axis in axes:
        axis.set_xticks([0, 1], ["Две модели", "Четыре модели"])
        axis.set_xlim(-0.4, 1.4)
        axis.grid(axis="y", alpha=0.22)
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    summary, artifact = [], {}
    for seed in SEEDS[:1] if args.smoke else SEEDS:
        for members in SIZES:
            result, replayed = replay(seed, members, args.smoke)
            summary.append(result)
            artifact.update(replayed)
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        np.savez_compressed(output / "paths.npz", **artifact)
        plot(summary, output / "comparison.png")
    print(json.dumps([{"seed": item["seed"], "members": item["members"]} for item in summary]))


if __name__ == "__main__":
    main()
