"""Render the figure and the cost table from the saved E276 measurements."""

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
res = HERE / "results"
report = HERE / "report"
report.mkdir(exist_ok=True)
blob = (res / "summary.json").read_bytes()
d = json.loads(blob)
t = json.loads((res / "timing.json").read_bytes())
if t["summary"] != hashlib.sha256(blob).hexdigest():
    raise ValueError("timing for a different run")
fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
for j, label in enumerate(["φ = −0,5", "φ = 0", "φ = 0,7", "φ = 0,95"]):
    for i, seed in enumerate((27601, 27602)):
        cell = ("ar_neg", "iid", "ar", "strong")[j]
        val = d["cells"][f"{seed}-{cell}"]["fixed"]["rates"][-1]
        y = 100 * val["rate"]
        ax.errorbar(
            j + 0.13 * (2 * i - 1),
            y,
            yerr=[[y - 100 * val["low"]], [100 * val["high"] - y]],
            fmt="o",
            capsize=4,
            color=("#12638a", "#ba521a")[i],
            label=str(seed) if j == 0 else None,
        )
    ax.text(j, -0.008, label, ha="center", va="top")
ax.axhline(0.05, linestyle="--", color="#50575e", label="номинал 0,05%")
ax.set_xticks([])
ax.set_xlim(-0.5, 3.5)
ax.set_ylim(0, 0.14)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylabel("Доля пересечений, %")
ax.set_title("Page–Hinkley на 30-м наблюдении  ·  40 000 путей на точку", loc="left", pad=16)
ax.legend(ncols=3, loc="upper left", frameon=False)
fig.savefig(report / "comparison.png", dpi=155, bbox_inches="tight")
lines = [
    "# Стоимость обновления E276",
    "",
    "Время в мс по 720 обновлениям каждого потока после пилота, включая прогрев и позиции без оценки. JSON и чтение архива исключены.",
    "",
    "|Зона|Детектор|Медиана|95%|99%|Максимум|",
    "|---|---|---:|---:|---:|---:|",
]
for a in t["timings"]:
    row = "|".join(f"{n:.4f}" for n in a["ms_p50_p95_p99_max"])
    lines.append(f"|{a['zone']}|{a['detector']}|{row}|")
lines.extend(
    [
        "",
        f"Пик выделений tracemalloc в отдельном повторе PH CAPITL составил {t['traced_CAPITL_PH_bytes']} байт. Весь RSS процесса и память компилятора не измерялись.",
    ]
)
(report / "timing.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
