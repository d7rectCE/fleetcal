"""Plot the primary E125 decision from its saved evaluation."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    experiment = HERE.parent
    result = json.loads((experiment / "results/summary.json").read_text(encoding="utf8"))
    baseline_file = experiment.parent / "E124-address-budget/results/summary.json"
    prior = json.loads(baseline_file.read_text(encoding="utf8"))
    new = result["Penmanshiel"]["schedules"]["three_hours"]["equal_ranks"]
    old = prior["Penmanshiel"]["three_hours"]["policies"]
    fig, (targets, risk) = plt.subplots(1, 2, figsize=(9.5, 3.8), layout="constrained")
    x = np.arange(2)
    for row, color, offset, label in (
        (old["equal"], "#697787", -0.23, "Равные"),
        (old["allocated"], "#925138", 0, "Выбор E124"),
        (new, "#006484", 0.23, "Защита ранга"),
    ):
        main_targets = row["targets"]["forced"]["summary"]["policies"]["check"]["primary"]
        hits = [main_targets[deadline]["hits"] for deadline in ("12", "24")]
        targets.bar(x + offset, hits, color=color, width=0.21, label=label)
    targets.set(xticks=x, xticklabels=("К 12 ч", "К 24 ч"), ylim=(0, 12), ylabel="Из 12 аварийных целей")
    targets.legend(loc="upper left", fontsize=8)
    targets.set_title("Аварийные находки", loc="left")
    local = new["years"]["2024"]
    observed = np.asarray(local["local_false"]) / local["healthy_days"]
    quotas = np.asarray(new["quota"]) / 1200
    labels = [f"WT{k}" for k in result["Penmanshiel"]["members"]]
    positions = np.arange(len(labels))
    risk.barh(positions, observed, height=0.58, color="#006484", label="Ложные за сутки")
    risk.scatter(quotas, positions, color="#925138", marker="|", s=190, label="Квота")
    risk.set(yticks=positions, yticklabels=labels, xlim=(0, 0.025))
    risk.invert_yaxis()
    risk.legend(loc="upper right", fontsize=8)
    risk.set_title("Локальные квоты · 2024", loc="left")
    for axis in (targets, risk):
        axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()
