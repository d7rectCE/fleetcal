"""One source of chart data for the E274 technical and stage reports."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = json.loads((root / "results/summary.json").read_text("utf8"))["model"]
rows = ["native", "E148", "flag_0", "early_0", "close_0"]
names = ["NannyML", "Ранг флага E148", "MAE на флаге", "MAE при накоплении", "MAE на закрытии"]
fig, axes = plt.subplots(1, 2, figsize=(10.7, 3.55))
colors = ["#66839a", "#66839a", "#087c76", "#245485", "#245485"]
for ax, key, title, limit in zip(
    axes, ["hits", "median_hours"], ["Найдено из 1000", "Медиана задержки, ч"], [1080, 430], strict=True
):
    vals = [data[r][key] for r in rows]
    ax.barh(range(5), vals, height=0.57, color=colors)
    ax.set_yticks(range(5), names if key == "hits" else [""] * 5, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, limit)
    ax.set_title(title, loc="left", pad=12, color="#12354e", weight="bold")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7)
    ax.set_xticks([])
    for y, v in enumerate(vals):
        ax.text(v + limit * 0.022, y, str(int(v)), va="center", fontsize=11, color="#102e45")
fig.subplots_adjust(left=0.245, right=0.99, top=0.83, bottom=0.07, wspace=0.10)
(root / "report").mkdir(exist_ok=True)
fig.savefig(root / "report/mae.png", dpi=165)
