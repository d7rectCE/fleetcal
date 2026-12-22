"""One JSON summary for engineers and a static figure from audited records."""

import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
REPORT = HERE / "report"
REPORT.mkdir(exist_ok=True)
data = json.loads((RES / "summary.json").read_bytes())
for name, h in data["outputs"].items():
    if hashlib.sha256((RES / name).read_bytes()).hexdigest() != h:
        raise ValueError(name)
flags = [json.loads(line) for line in (RES / "flags.jsonl").read_text().splitlines()]
summary = {"conditional_checks": {}, "sources": {}}
for seed in (27601, 27602):
    summary["conditional_checks"][str(seed + 200)] = data["synthetic"][f"{seed}-scale20"]
for site in ("NYISO", "Kelmarsh", "Penmanshiel"):
    block = {z: v for z, v in data["field"].items() if (z.split("_")[0] if "_" in z else "NYISO") == site}
    arr = np.array([v["null"]["reject"] for v in block.values()])
    row = {
        "series": len(block),
        "hours": sum(v["n"] for v in block.values()),
        "ar1_rejected": int(arr[:, :3].any(axis=1).sum()),
        "binary_rejected": int(arr[:, 3:].any(axis=1).sum()),
        "reject_by_check": arr.sum(axis=0).tolist(),
        "streams": [],
    }
    for typ in ("PageHinkley", "DDM", "ADWIN"):
        for seed in (28001, 28002):
            f = [r for r in flags if r["zone"] in block and r["detector"] == typ and r["seed"] == seed]

            def count(key, limit, rows):
                return sum(Fraction(r[key]) <= limit for r in rows)

            r = {"detector": typ, "seed": seed, "flags": len(f), "status": dict(Counter(a["flag_status"] for a in f))}
            for prefix, key in (("old", "period_fraction"), ("new", "flag_period_fraction")):
                r[prefix + "_less_one"] = sum(a[key] != "1" for a in f)
                r[prefix + "_05"] = count(key, Fraction(1, 20), f)
                r[prefix + "_quota"] = count(key, Fraction(1, 2000), f)
            if f:
                r["minimum"] = min(a["p_flag_period"] for a in f)
            row["streams"].append(r)
    summary["sources"][site] = row
(REPORT / "overview.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained", width_ratios=[1.15, 1])
colors = ["#14758a", "#c9572a"]
for j, stats in enumerate(summary["conditional_checks"].values()):
    for i, rate in enumerate(stats["stats"]["rates"]):
        y = rate["count"] / rate["n"] / rate["q"]
        lo, hi = np.array(rate["ci"]) / rate["q"]
        ax.errorbar(
            i + 0.10 * (2 * j - 1),
            y,
            yerr=[[y - lo], [hi - y]],
            fmt="o",
            capsize=3,
            color=colors[j],
            label=str(27801 + j) if not i else None,
        )
ax.axhline(1, color="#586572", ls="--")
ax.set_xticks(range(6), ["10", "5", "1", "0,5", "0,1", "0,05"])
ax.set_xlabel("Номинал, %")
ax.set_ylabel("Частота / номинал")
ax.legend(loc="upper left", frameon=False)
ax.set_title("PH  ·  40 000 флагов в каждой серии", loc="left", fontsize=11)
sub = summary["sources"]["NYISO"]["streams"][:2]
v = [sub[0]["old_less_one"], sub[0]["new_less_one"], sub[1]["new_less_one"]]
bars = bx.bar(["E276", "E277\n28001", "E277\n28002"], v, color=["#718291", *colors], width=0.6)
bx.bar_label(bars, labels=[f"{n} / 72" for n in v], padding=4)
bx.set_ylim(0, max(v) + 2)
bx.set_title("NYISO  ·  флаги PH с поправленным p < 1", loc="left", fontsize=11)
for a in (ax, bx):
    a.spines[["right", "top"]].set_visible(False)
fig.savefig(REPORT / "comparison.png", dpi=145, bbox_inches="tight")
