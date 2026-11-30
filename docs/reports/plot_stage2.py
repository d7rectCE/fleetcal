"""Plot the completed Stage 2 runtime and external-baseline measurements."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPORT = Path(__file__).resolve().parent
EXPERIMENTS = REPORT.parents[1] / "experiments"
FLEET = EXPERIMENTS / "E05-fleet-policies" / "results"


def main():
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), layout="constrained")

    timing = pd.read_csv(EXPERIMENTS / "E04A-fixed-budget-runtime" / "results" / "timing.csv")
    comparison = timing.groupby("scenario")[["full_seconds", "curtailed_seconds"]].sum()
    gains = comparison["full_seconds"] / comparison["curtailed_seconds"]
    slots = gains.reindex(["gaussian_null", "t3_null", "t3_scale"])
    bars = axes[0].bar(["Гаусс, нуль", "t₃, нуль", "t₃, рост\nмасштаба"], slots.to_numpy(), color="#2357a5")
    axes[0].bar_label(bars, labels=[f"{value:.1f}×" for value in slots], padding=3)
    axes[0].set(title="Ранняя остановка E04A", ylabel="Ускорение по настенному времени", ylim=(0, 37))

    replay = pd.read_csv(FLEET / "external-replay.csv")
    for (site, method), group in replay.groupby(["farm", "method"]):
        proxy = group.loc[group["mode"].eq("proxy")]
        change = group.loc[group["mode"].eq("scale")]
        alerts = proxy["alarm"].lt(720).groupby(proxy["period"]).sum().mean()
        detected = change["alarm"].between(72, 719).mean()
        color = "#a14835" if method == "Evidently" else "#126d59"
        marker = "o" if site == "Kelmarsh" else "^"
        axes[1].scatter(alerts, detected, s=64, marker=marker, color=color, label=f"{method} · {site}")
    axes[1].set(title="Штатные базовые линии E05A", xlabel="Флагов на парк в прокси-нуле", ylabel="Доля обнаружений")
    axes[1].set_xlim(-0.4, 7)
    axes[1].set_ylim(0, 1)
    axes[1].legend(fontsize=7, loc="lower right", frameon=False)

    workload = pd.read_json(FLEET / "runtime-times.json")
    labels = {"standard": "Фиксированные пороги", "cached": "Сохранённая калибровка", "rank_each_hour": "p каждый час"}
    for method, group in workload.groupby("method", sort=False):
        value = [np.median(item) for item in group["wall_ms"]]
        axes[2].plot(group["size"], value, marker="o", label=labels[method])
    axes[2].set(
        title="Почасовое обновление E05B",
        xlabel="Моделей в сервисном тесте",
        ylabel="Миллисекунд на час парка",
        xscale="log",
        yscale="log",
        xticks=[1, 10, 100],
        xticklabels=["1", "10", "100"],
    )
    axes[2].legend(fontsize=8, frameon=False)
    for ax in axes:
        ax.yaxis.grid(True, color="#eeeeee", zorder=0)
        ax.set_axisbelow(True)
    fig.savefig(REPORT / "stage-2-pilots.png", dpi=170)


if __name__ == "__main__":
    main()
