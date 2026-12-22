"""Secondary analysis of saved logs. See ranking-plan.md."""

import hashlib
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
REPORT = HERE / "report"
REPORT.mkdir(exist_ok=True)


def auc(pos, neg):
    scores = [int(a > b) * 2 + int(a == b) for a in pos for b in neg]
    return {
        "pairs": len(scores),
        "wins": scores.count(2),
        "ties": scores.count(1),
        "auc": sum(scores) / (2 * len(scores)) if scores else None,
    }


def daily(site, seed, phase):
    groups = defaultdict(list)
    for line in (RES / f"{site}-{seed}-{phase}-flags.jsonl").read_text().splitlines():
        r = json.loads(line)
        groups[r["date"]].append(r)
    return {
        "ph": [max(v["score"] for v in g) for g in groups.values()],
        "flag": [-min(Fraction(v["flag_fraction"]) for v in g) for g in groups.values()],
        "period": [-min(Fraction(v["flag_period_fraction"]) for v in g) for g in groups.values()],
    }


def main():
    d = json.loads((RES / "summary.json").read_bytes())
    for name, h in d["outputs"].items():
        if hashlib.sha256((RES / name).read_bytes()).hexdigest() != h:
            raise ValueError(name)
    table = []
    for site, v in d["sites"].items():
        for seed, s in v["series"].items():
            n = daily(site, seed, "normal")
            f = daily(site, seed, "fault")
            for phase, r in [("normal", n), ("fault", f)]:
                if len(r["ph"]) != s[phase]["days"]["native"]:
                    raise ValueError("day count mismatch")
            limit = -min(f["period"]) if f["period"] else None
            row = {
                "site": site,
                "seed": seed,
                "verdict": s["verdict"],
                "rank": {key: auc(f[key], n[key]) for key in f},
                "minimum_cutoff": str(limit),
                "normal_days_deferred_at_cutoff": sum(-a > limit for a in n["period"]) if limit is not None else None,
            }
            for phase in ("normal", "fault"):
                t = s[phase]
                row[phase] = {
                    "complete": t["complete"],
                    "calendar": t["calendar"],
                    "alerts": t["flags"]["native"],
                    "days": t["days"]["native"],
                    "priority": t["days"]["priority"],
                    "manual_or_priority": t["days"]["manual_or_priority"],
                    "routine_only": t["days"]["native"] - t["days"]["manual_or_priority"],
                }
            table.append(row)
            print(
                site,
                seed,
                [round(a["auc"], 4) for a in row["rank"].values()],
                limit,
                row["normal_days_deferred_at_cutoff"],
            )
    (REPORT / "overview.json").write_text(json.dumps(table, indent=2) + "\n", encoding="utf8")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained", sharey=True)
    for a, i, title in zip(axes, (0, 2), ("Colchester", "Milford"), strict=True):
        row = table[i]
        assert row["site"] == title
        for j, (key, label, color) in enumerate(
            [
                ("days", "Флаг PH", "#176f83"),
                ("manual_or_priority", "Ручной или срочный", "#c96c29"),
                ("priority", "Срочный", "#454963"),
            ]
        ):
            vals = [row[ph][key] for ph in ("normal", "fault")]
            total = [row[ph]["complete"] for ph in ("normal", "fault")]
            bars = a.bar(
                [0 + 0.24 * (j - 1), 1 + 0.24 * (j - 1)],
                [v / t * 100 for v, t in zip(vals, total, strict=True)],
                width=0.22,
                label=label,
                color=color,
            )
            a.bar_label(bars, labels=[f"{v}/{t}" for v, t in zip(vals, total, strict=True)], padding=3, fontsize=9)
        a.set_title(title, loc="left")
        a.set_xticks([0, 1], ["Исправная работа", "Неисправность"])
        a.set_ylim(0, 111)
        a.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Доля полных дней, %")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncols=3, frameon=False)
    fig.savefig(REPORT / "comparison.png", dpi=140, bbox_inches="tight")


if __name__ == "__main__":
    main()
