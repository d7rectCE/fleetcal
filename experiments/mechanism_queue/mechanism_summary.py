"""Complete-only numerical summaries, with explicit Monte Carlo limits."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism_engine as engine


def wilson(count, n):
    z = 1.959963984540054
    rate = count / n
    center = (rate + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, center - half), min(1.0, center + half)


def main():
    from run_queue import manifest, result_path, valid_result

    pinned = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest() == pinned, "Current sources differ from pinned manifest"
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    for group, folder in engine.FOLDERS.items():
        selected = [t for t in pinned["tasks"] if t["group"] == group]
        rows, paired, diagnostics = [], [], []
        for cid in dict.fromkeys(t["cid"] for t in selected):
            subset = [t for t in selected if t["cid"] == cid]
            parts, estimates, ties = [], [], []
            cfg = subset[0]["cfg"]
            for task in subset:
                path = result_path(task)
                if not path.exists():
                    raise ValueError(f"Incomplete experiment: {path}")
                valid_result(path, task, digest)
                with np.load(path, allow_pickle=False) as data:
                    parts.append(data["p"])
                    variants = data["variants"].tolist()
                    names = data["det_names"].tolist()
                    if "estimates" in data:
                        estimates.append(data["estimates"])
                    if "ties" in data:
                        ties.append(data["ties"])
            p = np.concatenate(parts)
            r = len(p)
            levels = (0.05, 0.005) if group == "G" else engine.LEVELS
            for v, variant in enumerate(variants):
                for d, detector in enumerate(names):
                    for q in levels:
                        count = int((p[:, v, d] <= q).sum())
                        lo, hi = wilson(count, r)
                        rows.append(
                            {
                                "config": cid,
                                "configuration": engine.canonical(cfg),
                                "variant": variant,
                                "detector": detector,
                                "n": r,
                                "q": q,
                                "count": count,
                                "rate": count / r,
                                "ci_low": lo,
                                "ci_high": hi,
                                "ratio": count / r / q,
                                "tail_exploratory": int(q == 0.0005),
                                "kind": cfg["kind"],
                            }
                        )
            # Paired alarm differences: mean +/- normal SE. Not an equivalence test.
            comparisons = [(j, 0) for j in range(1, len(variants))] if group != "H" else [(1, 0), (3, 2)]
            for a, b in comparisons:
                for d, detector in enumerate(names):
                    for q in levels:
                        diff = (p[:, a, d] <= q).astype(float) - (p[:, b, d] <= q)
                        half = 1.959963984540054 * diff.std(ddof=1) / np.sqrt(r)
                        row = {
                            "config": cid,
                            "variant_a": variants[a],
                            "variant_b": variants[b],
                            "detector": detector,
                            "q": q,
                            "difference": diff.mean(),
                            "ci_low": diff.mean() - half,
                            "ci_high": diff.mean() + half,
                            "added": int((diff > 0).sum()),
                            "removed": int((diff < 0).sum()),
                        }
                        if group == "H":
                            assert np.all(diff <= 0), "Tolerance must not add alarms for these monotone scores"
                            lo, hi = wilson(int((diff < 0).sum()), r)
                            row.update(loss=-diff.mean(), loss_ci_low=lo, loss_ci_high=hi)
                        paired.append(row)
            if estimates:
                e = np.concatenate(estimates)
                info = {
                    "config": cid,
                    "mean": e.mean(axis=0).tolist(),
                    "min": e.min(axis=0).tolist(),
                    "max": e.max(axis=0).tolist(),
                }
                if group in ("E", "F"):
                    info["stability_repairs"] = int(e[:, 3].sum())
                    info["df_at_2_1"] = int((e[:, 4] == 2.1).sum())
                    info["df_at_200"] = int((e[:, 4] == 200).sum())
                if group == "E":
                    info["ar1_clips"] = int(e[:, 5].sum())
                    info["fields"] = ["phi_raw", "order", "raw_radius", "repair", "df_used", "phi_clipped"]
                elif group == "F":
                    info["fields"] = ["signed_mean", "order", "raw_radius", "repair", "df_used", "innovation_scale"]
                else:
                    info["fields"] = ["phi_raw", "total_phi_clips_including_outer"]
                diagnostics.append(info)
            if ties:
                t = np.concatenate(ties)
                diagnostics.append(
                    {
                        "config": cid,
                        "outer": cfg["outer"],
                        "ties_mean": t.mean(axis=0).tolist(),
                        "ties_max": t.max(axis=0).tolist(),
                        "fraction_of_outer_ties": (t.mean(axis=0) / cfg["outer"]).tolist(),
                    }
                )
        report = HERE.parent / folder / "report"
        report.mkdir(exist_ok=True)
        for name, records in (("summary.csv", rows), ("paired.csv", paired)):
            with (report / name).open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in records for k in row)))
                writer.writeheader()
                writer.writerows(records)
        (report / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2), encoding="utf-8")
        lines = [
            f"# {folder}: числовая сводка",
            "",
            "Все части манифеста проверены. Научный вердикт требует ревью.",
            "",
            "Доли: отдельные 95% Wilson CI, не одновременные интервалы всей сетки. На q=0,0005",
            "эти объёмы дают лишь предварительную оценку. Для E01G q=0,0005 вообще не оценивается.",
            "Сравнения мощности допустимы только с учётом фактического уровня; уменьшение тревог",
            "может означать консервативность. Парные разности имеют приближённый normal CI;",
            "нулевой SE при отсутствии расхождений не доказывает эквивалентность. Для H отдельно",
            "дан Wilson CI вероятности потерять тревогу. Все числа доступны в summary.csv/paired.csv.",
            "",
            "| config | variant | detector | q | rate | 95% CI |",
            "|---|---|---|---:|---:|---|",
        ]
        for row in rows:
            lines.append(
                f"| {row['config']} | {row['variant']} | {row['detector']} | {row['q']} | {row['rate']:.6g} | [{row['ci_low']:.6g}; {row['ci_high']:.6g}] |"
            )
        lines += ["", "![Частоты при q=0,005](rates.png)"]
        (report / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plotted = [v for v in rows if v["q"] == 0.005]
        fig, ax = plt.subplots(figsize=(11, max(4, len(plotted) * 0.25)))
        ax.errorbar(
            [v["rate"] for v in plotted],
            np.arange(len(plotted)),
            xerr=np.array([[v["rate"] - v["ci_low"] for v in plotted], [v["ci_high"] - v["rate"] for v in plotted]]),
            fmt="o",
            markersize=3,
        )
        ax.axvline(0.005, color="red", linestyle="--", label="q=0.005 (null only)")
        ax.set_yticks(
            np.arange(len(plotted)),
            [f"{v['config'][:6]} {v['kind']} {v['variant']} {v['detector']}" for v in plotted],
            fontsize=7,
        )
        ax.set_xlabel("Alarm frequency per period, individual 95% Wilson CI")
        ax.legend()
        fig.tight_layout()
        fig.savefig(report / "rates.png", dpi=140)
        plt.close(fig)


if __name__ == "__main__":
    main()
