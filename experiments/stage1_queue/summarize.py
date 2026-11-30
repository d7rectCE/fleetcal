"""Numerical summaries only. Scientific conclusions require subsequent review."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine


def wilson(hits, n):
    z = norm.ppf(0.975)
    p = hits / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, center - half), min(1, center + half)


def main():
    import hashlib

    from run_queue import manifest, result_path, valid_result

    current = manifest()
    pinned = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    if current != pinned:
        raise ValueError("Pinned manifest differs from current sources")
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    for group, folder in engine.FOLDERS.items():
        all_tasks = [t for t in pinned["tasks"] if t["group"] == group]
        rows = []
        for cid in dict.fromkeys(t["cid"] for t in all_tasks):
            selected = [t for t in all_tasks if t["cid"] == cid]
            arrays = {}
            for task in selected:
                path = result_path(task)
                if not path.exists():
                    raise ValueError(f"Incomplete experiment: {path}")
                valid_result(path, task, digest)
                with np.load(path) as data:
                    names = data["det_names"].tolist()
                    for key in ("p", "p_tolerance", "hits", "tau"):
                        if key in data:
                            arrays.setdefault(key, []).append(data[key])
            arrays = {k: np.concatenate(v) for k, v in arrays.items()}
            cfg = selected[0]["cfg"]
            p = arrays["p"]
            r = len(p)
            base = {"config": cid, "kind": cfg["kind"], "configuration": engine.canonical(cfg), "n": r}
            if group == "B":
                for key in ("p", "p_tolerance"):
                    if key not in arrays:
                        continue
                    for q in engine.LEVELS:
                        for d, name in enumerate(names):
                            a = arrays[key][:, d] <= q
                            lo, hi = wilson(int(a.sum()), r)
                            row = dict(
                                base,
                                variant=key,
                                detector=name,
                                q=q,
                                rate=a.mean(),
                                count=int(a.sum()),
                                ci_low=lo,
                                ci_high=hi,
                                ratio=a.mean() / q,
                            )
                            if cfg["kind"] == "power":
                                hit = arrays["hits"][:, engine.LEVELS.index(q), d]
                                tau = arrays["tau"]
                                found = (hit >= tau) & (hit < engine.H)
                                early = hit < tau
                                lo_d, hi_d = wilson(int(found.sum()), r)
                                row.update(
                                    early=int(early.sum()),
                                    detected=int(found.sum()),
                                    detection_rate=found.mean(),
                                    detection_ci_low=lo_d,
                                    detection_ci_high=hi_d,
                                    missed=int((hit == engine.H).sum()),
                                    median_delay=float(np.median(hit[found] - tau[found])) if found.any() else None,
                                )
                            rows.append(row)
            elif group == "D":
                for a, scheme in enumerate(("sieve_t", "oracle")):
                    for q in (0.05, 0.005):
                        for d, name in enumerate(names):
                            count = int((p[:, a, d] <= q).sum())
                            lo, hi = wilson(count, r)
                            rows.append(
                                dict(
                                    base,
                                    variant=scheme,
                                    detector=name,
                                    q=q,
                                    count=count,
                                    rate=count / r,
                                    ci_low=lo,
                                    ci_high=hi,
                                    ratio=count / r / q,
                                )
                            )
            else:
                variants = ("population", "sample_full") if cfg["kind"] == "paired" else ("population",)
                q = 0.05 / cfg["k"]
                counts = (p <= q).sum(axis=3)
                rng = np.random.default_rng(2026111302)
                indices = rng.integers(r, size=(10000, r))
                for a, variant in enumerate(variants):
                    for v, preprocessing in enumerate(("raw", "median")):
                        for d, name in enumerate(names):
                            values = counts[:, a, v, d]
                            lo, hi = np.quantile(values[indices].mean(axis=1), (0.025, 0.975))
                            rows.append(
                                dict(
                                    base,
                                    variant=variant,
                                    preprocessing=preprocessing,
                                    detector=name,
                                    q=q,
                                    mean_V=values.mean(),
                                    bootstrap_low=lo,
                                    bootstrap_high=hi,
                                    nonzero_parks=int((values > 0).sum()),
                                    max_V=int(values.max()),
                                    p_V_ge_3=float((values >= 3).mean()),
                                    hoeffding_upper=min(
                                        cfg["k"], values.mean() + cfg["k"] * np.sqrt(np.log(20) / (2 * r))
                                    ),
                                )
                            )
                if len(variants) == 2:
                    for v, preprocessing in enumerate(("raw", "median")):
                        for d, name in enumerate(names):
                            diff = counts[:, 1, v, d] - counts[:, 0, v, d]
                            lo, hi = np.quantile(diff[indices].mean(axis=1), (0.025, 0.975))
                            rows.append(
                                dict(
                                    base,
                                    variant="sample_full_minus_population",
                                    preprocessing=preprocessing,
                                    detector=name,
                                    q=q,
                                    mean_V=diff.mean(),
                                    bootstrap_low=lo,
                                    bootstrap_high=hi,
                                )
                            )
        report = HERE.parent / folder / "report"
        report.mkdir(exist_ok=True)
        fields = list(dict.fromkeys(k for row in rows for k in row))
        with (report / "summary.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        lines = [
            f"# {folder}: автоматическая числовая сводка",
            "",
            "Все предусмотренные части проверены по манифесту. Научный вердикт ещё не вынесен.",
            "",
            "Полная таблица: [summary.csv](summary.csv). Единица повторения — независимый период/парк.",
            "Для долей: 95% Wilson. Для E[V]: процентильный бутстреп 10 000 независимых парков;",
            "при редких пачках такой интервал ненадёжен, особенно если нет событий. Дополнительно указан",
            "консервативный односторонний 95% Hoeffding upper (0 ≤ V ≤ K). Нулевой эмпирический",
            "интервал не доказывает нулевой риск. Для парного эффекта ресэмплируются пары парков.",
            "",
            "Задержка условна на обнаружении после изменения; ранние тревоги и пропуски отдельны.",
            "Одинаковый номинал не означает одинаковый фактический уровень. Превосходство не установлено.",
            "",
            "| config | вариант | детектор | q | оценка | 95% интервал |",
            "|---|---|---|---:|---:|---|",
        ]
        for row in rows:
            val = row.get("rate", row.get("mean_V"))
            lo = row.get("ci_low", row.get("bootstrap_low"))
            hi = row.get("ci_high", row.get("bootstrap_high"))
            label = row["variant"] + "/" + row.get("preprocessing", "")
            lines.append(
                f"| {row['config']} | {label} | {row['detector']} | {row['q']} | {val:.6g} | [{lo:.6g}, {hi:.6g}] |"
            )
        (report / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
