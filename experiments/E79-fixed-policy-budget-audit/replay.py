"""Compare observed and simultaneous false-address budget qualification."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import betainccinv

from fleetcal import AlertCohort, audit_alert_budget
from fleetcal.budget_audit import _address_upper

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
BUDGETS = (0.025, 0.025)
CONDITIONS = {
    "reserve": (0.008, 0.010, 0.008, 0.010),
    "near": (0.019, 0.021, 0.019, 0.021),
    "mixed_violation": (0.008, 0.010, 0.008, 0.035),
}
SIZES = (63, 174, 600, 1200, 2400)
SEEDS = (77901, 77902)


def family(counts, n):
    return {
        "global": AlertCohort(n, (counts[0], counts[1])),
        "first_healthy": AlertCohort(n, (counts[2], None)),
        "second_healthy": AlertCohort(n, (None, counts[3])),
    }


def intervals(count, size, error=0.05):
    if count == size:
        return 1.0
    return float(betainccinv(count + 1, size - count, error))


def random_counts(random, n, repeats, probabilities):
    a, b, c, d = probabilities
    together = 0.6 * min(a, b) + 0.4 * a * b
    outcomes = random.multinomial(n, (1 - a - b + together, a - together, b - together, together), size=repeats)
    return np.column_stack(
        (
            outcomes[:, 1] + outcomes[:, 3],
            outcomes[:, 2] + outcomes[:, 3],
            random.binomial(n, c, size=repeats),
            random.binomial(n, d, size=repeats),
        )
    )


def controlled(smoke):
    summary, arrays = [], {}
    repeats = 150 if smoke else 20_000
    zero = audit_alert_budget(family((0, 0, 0, 0), 63), BUDGETS, basis="iid_fixed_policy")
    assert zero.status == "insufficient_periods"
    error = zero.cell_error
    min_periods = zero.cohorts[0].minimum_periods_with_no_alerts
    sizes = (63, min_periods, 2400) if smoke else SIZES
    table = {n: np.array([_address_upper(count, n, error) for count in range(n + 1)]) for n in sizes}
    for seed in SEEDS[:1] if smoke else SEEDS:
        random = np.random.default_rng(seed)
        for case, probabilities in CONDITIONS.items():
            for n in sizes:
                counts = random_counts(random, n, repeats, probabilities)
                upper = table[n][counts]
                nominal = np.all(counts / n <= 0.025, axis=1)
                approved = np.all(upper <= 0.025, axis=1)
                covered = np.all(upper >= np.asarray(probabilities), axis=1)
                for index in (0, 1, -1):
                    result = audit_alert_budget(family(counts[index], n), BUDGETS, basis="iid_fixed_policy")
                    assert (result.status == "confirmed") == approved[index]
                    assert np.array_equal(
                        [bound for item in result.cohorts for bound in item.address_upper if bound is not None],
                        upper[index],
                    )
                summaries = {
                    "seed": seed,
                    "case": case,
                    "periods": n,
                    "repeats": repeats,
                    "observed_rule_confirmed": int(nominal.sum()),
                    "interval_rule_confirmed": int(approved.sum()),
                    "joint_coverage": int(covered.sum()),
                    "confirmation_upper_95": intervals(int(approved.sum()), repeats),
                }
                summary.append(summaries)
                arrays[f"counts_{seed}_{case}_{n}"] = counts
    return min_periods, summary, arrays


def read(folder):
    return json.loads((EXPERIMENTS / folder / "results" / "summary.json").read_text(encoding="utf-8"))


def archival():
    metropt = read("E71-metropt-stale-forecast")["chronological"]
    care = read("E75-care-measured-forecast-loss")
    bike = read("E78-bike-sharing-chronological")["quarters"]
    unique = {
        "E71 MetroPT": AlertCohort(metropt["paths"], tuple(row["false"] for row in metropt["models"])),
        "E75 CARE": AlertCohort(care["normal_scored_days"], tuple(row["false"] for row in care["models"])),
        **{
            f"E78 Q{quarter}": AlertCohort(row["normal"], tuple(model["false"] for model in row["live"]["models"]))
            for quarter, row in bike.items()
        },
    }
    return {name: asdict(audit_alert_budget({name: cohort}, BUDGETS)) for name, cohort in unique.items()}


def plot(records, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.1, 3.35), layout="constrained")
    for seed in SEEDS:
        shade = 1 if seed == SEEDS[0] else 0.5
        for case, pair in zip(CONDITIONS, ("Запас", "Возле бюджета", "Нарушение в смешанном"), strict=True):
            matching = [row for row in records if row["seed"] == seed and row["case"] == case]
            n = [row["periods"] for row in matching]
            color = f"C{tuple(CONDITIONS).index(case)}"
            for axis, key in zip(axes, ("interval_rule_confirmed", "observed_rule_confirmed"), strict=True):
                axis.plot(
                    n,
                    [row[key] / row["repeats"] for row in matching],
                    ".-",
                    color=color,
                    alpha=shade,
                    label=pair if seed == SEEDS[0] else None,
                )
    for axis, title in zip(axes, ("Совместная верхняя граница", "По наблюдаемой частоте"), strict=True):
        axis.set_xscale("log")
        axis.set_xticks(SIZES, [str(n) for n in SIZES])
        axis.set(title=title, xlabel="Периодов на сценарий", ylim=(-0.03, 1.04))
        axis.grid(alpha=0.2)
    axes[0].set_ylabel("Доля подтверждений")
    axes[1].legend(loc="center right")
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    optimum, simulations, arrays = controlled(args.smoke)
    result = {"best_case_periods": optimum, "simulations": simulations, "archival": archival()}
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(output / "counts.npz", **arrays)
        plot(simulations, output / "comparison.png")
    print(json.dumps({"minimum": optimum, "rows": len(simulations)}, allow_nan=False))


if __name__ == "__main__":
    main()
