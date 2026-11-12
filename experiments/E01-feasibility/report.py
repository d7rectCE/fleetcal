"""Сводный отчёт по результатам очереди. Работает и на частично посчитанных результатах.

    python -X utf8 report.py [папка результатов]
Пишет report/REPORT.md и рисунки в report/.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
LEVELS = (0.05, 0.01, 0.005, 0.0005)
K_LEVELS = (0.05, 0.005, 0.0005)
H = 720
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]


def load(root: Path, exp: str) -> dict:
    """{config_id: {'cfg': ..., array_name: concatenated array}}."""
    groups = defaultdict(list)
    for f in sorted((root / exp).glob("*.npz")):
        if f.name.endswith(".tmp.npz"):
            continue
        with np.load(f, allow_pickle=False) as z:
            meta = json.loads(str(z["meta"]))
            groups[meta["id"]].append((meta, {k: z[k] for k in z.files if k != "meta"}))
    out = {}
    for cid, items in groups.items():
        merged = {"cfg": items[0][0]["cfg"]}
        for key, val in items[0][1].items():
            merged[key] = (
                val
                if val.dtype.kind == "U"
                else np.concatenate([it[1][key] for it in items])
            )
        out[cid] = merged
    return out


def wilson(k: float, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def rate(mask: np.ndarray) -> str:
    n = mask.size
    k = int(mask.sum())
    lo, hi = wilson(k, n)
    return f"{k / n:.4f} [{lo:.4f}; {hi:.4f}]" if n else "–"


def fleet_rate(mask: np.ndarray, k_models: int = 100) -> str:
    """Ожидаемое число ложных тревог на парк из k_models независимых моделей за период."""
    n = mask.size
    lo, hi = wilson(int(mask.sum()), n)
    return (
        f"{k_models * mask.mean():.3f} [{k_models * lo:.3f}; {k_models * hi:.3f}]"
        if n
        else "–"
    )


def table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def by_cfg(data: dict, **want) -> list:
    return sorted(
        [
            v
            for v in data.values()
            if all(v["cfg"].get(k) == x for k, x in want.items())
        ],
        key=lambda v: json.dumps(v["cfg"], sort_keys=True),
    )


def section_e1(root, out, figs, summary):
    data = load(root, "e1")
    if not data:
        return
    names = list(next(iter(data.values()))["det_names"])
    out.append("## Гипотеза 1. Штатные пороги на автокоррелированной ошибке\n")
    out.append(
        "Пороги наших детекторов рассчитаны штатно, в предположении независимых гауссовских ошибок с известными "
        "средним и дисперсией, на уровень 0,0005 за период (это уровень на модель при парке из 100 моделей и 0,05 "
        "на парк). Детекторы river работают с настройками по умолчанию на стандартизованной ошибке; DDM – на "
        "бинаризованной ошибке (выше 90-го процентиля опоры). Число ложных тревог на парк – это 100 × частота "
        "на модель (модели независимы). Номинал на парк: 0,05 за период.\n"
    )
    rows = []
    for v in by_cfg(data):
        cfg = v["cfg"]
        a = v["alarms"]
        cnt = v["river_counts"].astype(float)
        river = []
        for j in range(cnt.shape[1]):
            c = cnt[:, j]
            c = c[c >= 0]
            river.append(f"{100 * c.mean():.1f}" if c.size else "–")
        rows.append(
            [cfg["phi"], cfg["noise"], a.shape[0]]
            + [
                fleet_rate(a[:, 2, names.index(d)])
                for d in ("cusum_0.5", "ewma_0.2", "winmean_168")
            ]
            + river
        )
    out.append(
        table(
            [
                "φ",
                "шум",
                "потоков",
                "CUSUM k=0,5: тревог на парк",
                "EWMA λ=0,2: на парк",
                "тест средней 168 ч: на парк",
                "ADWIN: на парк",
                "Page-Hinkley: на парк",
                "DDM (бинар.): на парк",
                "KSWIN: на парк",
            ],
            rows,
        )
    )
    out.append("")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for idx, d in enumerate(
        (
            "cusum_0.25",
            "cusum_0.5",
            "ewma_0.2",
            "winmean_24",
            "winmean_168",
            "slidemean_168",
        )
    ):
        xs, ys = [], []
        for v in by_cfg(data, noise="gauss"):
            xs.append(v["cfg"]["phi"])
            ys.append(100 * v["alarms"][:, 2, names.index(d)].mean())
        ax.plot(xs, ys, "o-", color=COLORS[idx % 6], label=d)
    ax.axhline(0.05, ls="--", color="gray", label="номинал 0,05")
    ax.set_yscale("symlog", linthresh=0.05)
    ax.set_xlabel("автокорреляция ошибки φ")
    ax.set_ylabel("ложных тревог на парк из 100 моделей за период")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(figs / "e1_standard_thresholds.png", dpi=150)
    plt.close(fig)
    out.append("![Штатные пороги](e1_standard_thresholds.png)\n")
    g = {v["cfg"]["phi"]: v for v in by_cfg(data, noise="gauss")}
    if 0.6 in g and 0.0 in g:
        i = names.index("cusum_0.5")
        summary.append(
            f"- Гипотеза 1: при φ = 0,6 штатный порог CUSUM даёт {100 * g[0.6]['alarms'][:, 2, i].mean():.2f} ложных "
            f"тревог на парк из 100 моделей за месяц против {100 * g[0.0]['alarms'][:, 2, i].mean():.2f} при φ = 0 "
            f"(номинал 0,05); ADWIN по умолчанию – {100 * g[0.6]['river_counts'][:, 0].mean():.1f} на парк."
        )


def section_e2(root, out, figs, summary):
    data = load(root, "e2")
    if not data:
        return
    names = list(next(iter(data.values()))["det_names"])
    show = ("cusum_0.5", "ewma_0.2", "winmean_168")
    out.append("## Гипотеза 2. Удерживает ли бутстреп опоры заданный уровень\n")
    out.append(
        "Нулевые данные (изменений нет). Для каждой модели p-значение = доля бутстреп-путей, максимум скора "
        "которых не ниже наблюдаемого; B = 4000. Таблица: фактическая частота p ≤ уровня с 95% интервалом Уилсона. "
        "Уровень 0,05 соответствует одной модели, 0,0005 – модели в парке из 100 при 0,05 на парк. Последний "
        "столбец: ожидаемое число ложных тревог на парк из 100 независимых моделей при поправке Бонферрони "
        "(номинал 0,05).\n"
    )
    rows = []
    for v in by_cfg(data):
        cfg = v["cfg"]
        p = v["p"]
        for s, scheme in enumerate(v["schemes"]):
            for d in show:
                pv = p[:, s, names.index(d)]
                rows.append(
                    [
                        cfg["phi"],
                        cfg.get("noise"),
                        cfg.get("n"),
                        cfg.get("ell_mult", 1.0),
                        cfg.get("seed_tag", ""),
                        scheme,
                        d,
                        p.shape[0],
                        rate(pv <= 0.05),
                        rate(pv <= 0.005),
                        rate(pv <= 0.0005),
                        fleet_rate(pv <= 0.0005),
                    ]
                )
    out.append(
        table(
            [
                "φ",
                "шум",
                "n опоры",
                "множ. блока",
                "сид",
                "схема",
                "детектор",
                "повторов",
                "при 0,05",
                "при 0,005",
                "при 0,0005",
                "на парк 100",
            ],
            rows,
        )
    )
    out.append("")
    core = [
        v
        for v in by_cfg(data, noise="gauss", n=2000)
        if not {"ell_mult", "seed_tag", "tag"} & set(v["cfg"])
    ]
    if core:
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=False)
        for ax, lev in zip(axes, (0.05, 0.0005), strict=True):
            for s, scheme in enumerate(core[0]["schemes"]):
                xs = [v["cfg"]["phi"] for v in core]
                ys = [
                    (v["p"][:, s, names.index("cusum_0.5")] <= lev).mean() / lev
                    for v in core
                ]
                ax.plot(xs, ys, "o-", color=COLORS[s], label=scheme)
            ax.axhline(1.0, ls="--", color="gray")
            ax.set_yscale("log")
            ax.set_title(f"уровень {lev}")
            ax.set_xlabel("φ")
            ax.set_ylabel("факт / номинал, CUSUM k=0,5")
            ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(figs / "e2_level.png", dpi=150)
        plt.close(fig)
        out.append("![Уровень калибровки](e2_level.png)\n")
        for v in core:
            ratios = []
            for s, scheme in enumerate(v["schemes"]):
                worst = (
                    max((v["p"][:, s, d] <= 0.0005).mean() for d in range(len(names)))
                    / 0.0005
                )
                ratios.append(f"{scheme} {worst:.2f}")
            summary.append(
                f"- Гипотеза 2, φ = {v['cfg']['phi']}: худшее по детекторам отношение факт/номинал на уровне 0,0005 "
                f"({v['p'].shape[0]} повторов): " + ", ".join(ratios)
            )


def section_e3(root, out, figs, summary):
    data = load(root, "e3")
    if not data:
        return
    names = list(next(iter(data.values()))["det_names"])
    out.append("## Гипотеза 3. Задержка обнаружения при одинаковом уровне\n")
    out.append(
        "Сдвиг среднего ошибки на δ (в sd) начинается в случайный момент τ между 3-ми и 15-ми сутками периода. "
        "Пороги откалиброваны бутстрепом (B = 10000) на уровни 0,05, 0,005, 0,0005 – парк из 1, 10, 100 моделей. "
        "Методы: raw_mbb – детектор на исходной ошибке с блочным бутстрепом; white_iid – обеление AR-моделью и "
        "независимый бутстреп остатков; white_theory – обеление и штатный порог из теории для независимых данных. "
        "В ячейке: доля обнаруженных до конца периода / медианная задержка в часах / доля тревог раньше τ.\n"
    )
    show = (
        "cusum_0.25",
        "cusum_0.5",
        "cusum_1.0",
        "ewma_0.05",
        "winmean_24",
        "winmean_168",
        "slidemean_168",
    )
    rows = []
    for v in by_cfg(data):
        cfg = v["cfg"]
        hits, tau = v["hits"].astype(int), v["tau"].astype(int)
        for m, method in enumerate(v["methods"]):
            for d in show:
                cells = []
                for lv in range(len(K_LEVELS)):
                    h = hits[:, m, lv, names.index(d)]
                    early = h < tau
                    det = (h >= tau) & (h < H)
                    delay = np.median(h[det] - tau[det]) if det.any() else float("nan")
                    cells.append(f"{det.mean():.2f} / {delay:.0f} / {early.mean():.3f}")
                rows.append(
                    [
                        cfg["phi"],
                        cfg["delta"],
                        cfg.get("scheme", "mbb"),
                        method,
                        d,
                        hits.shape[0],
                        *cells,
                    ]
                )
    out.append(
        table(
            [
                "φ",
                "δ",
                "калибровка",
                "метод",
                "детектор",
                "повторов",
                "K = 1",
                "K = 10",
                "K = 100",
            ],
            rows,
        )
    )
    out.append("")
    sel = by_cfg(data, phi=0.6)
    if sel:
        fig, axes = plt.subplots(
            1, len(sel), figsize=(4 * len(sel), 3.8), squeeze=False
        )
        for ax, v in zip(axes[0], sel, strict=True):
            hits, tau = v["hits"].astype(int), v["tau"].astype(int)
            for idx, d in enumerate(
                ("cusum_0.25", "cusum_0.5", "ewma_0.05", "winmean_24", "winmean_168")
            ):
                ys = []
                for lv in range(len(K_LEVELS)):
                    h = hits[:, 0, lv, names.index(d)]
                    det = (h >= tau) & (h < H)
                    ys.append(
                        np.median(h[det] - tau[det]) if det.mean() > 0.5 else np.nan
                    )
                ax.plot([1, 10, 100], ys, "o-", color=COLORS[idx], label=d)
            ax.set_xscale("log")
            ax.set_xlabel("моделей в парке K")
            ax.set_ylabel("медианная задержка, ч")
            ax.set_title(f"φ = 0,6, δ = {v['cfg']['delta']}")
            ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(figs / "e3_delay.png", dpi=150)
        plt.close(fig)
        out.append("![Задержка](e3_delay.png)\n")
        for v in sel:
            hits, tau = v["hits"].astype(int), v["tau"].astype(int)
            parts = []
            for d in ("cusum_0.5", "winmean_168"):
                h = hits[:, 0, 2, names.index(d)]
                det = (h >= tau) & (h < H)
                parts.append(
                    f"{d}: найдено {det.mean():.2f}, медиана {np.median(h[det] - tau[det]):.0f} ч"
                    if det.any()
                    else d
                )
            summary.append(
                f"- Гипотеза 3, φ = 0,6, δ = {v['cfg']['delta']}, K = 100: "
                + "; ".join(parts)
            )


def section_e4(root, out, figs, summary):
    data = load(root, "e4")
    if not data:
        return
    names = list(next(iter(data.values()))["det_names"])
    out.append("## Гипотеза 4. Допуск и безвредные изменения\n")
    out.append(
        "Постоянный сдвиг среднего ошибки на δ с начала периода, допуск 0,25 sd: сдвиги не больше 0,25 считаются "
        "безвредными, тревога на них – лишнее переобучение. Доля периодов с тревогой при уровне на модель 0,0005 "
        "(парк из 100) для калибровки с допуском и без него, простого правила «скользящее среднее отклонение выше "
        "допуска» и детекторов river по умолчанию (они видят скачок между опорой и периодом).\n"
    )
    rows = []
    for v in by_cfg(data):
        cfg = v["cfg"]
        p = v["p"]
        nr = min(p.shape[0], 500)
        row = [
            cfg["phi"],
            cfg["delta"],
            cfg.get("scheme", "mbb"),
            "да" if cfg["delta"] <= cfg["tol"] else "нет",
            p.shape[0],
        ]
        for d in ("cusum_0.5", "winmean_168"):
            row += [
                rate(p[:, 0, names.index(d)] <= 0.0005),
                rate(p[:, 1, names.index(d)] <= 0.0005),
            ]
        row += [
            rate(v["simple"][:, 1]),
            rate(v["simple"][:, 0]),
            rate(v["river"][:nr, 0]),
            rate(v["river"][:nr, 1]),
        ]
        rows.append(row)
    out.append(
        table(
            [
                "φ",
                "δ",
                "калибровка",
                "безвредный",
                "повторов",
                "CUSUM с допуском",
                "CUSUM без допуска",
                "тест средней с допуском",
                "тест средней без допуска",
                "правило 168 ч",
                "правило 24 ч",
                "ADWIN",
                "Page-Hinkley",
            ],
            rows,
        )
    )
    out.append("")
    combos = sorted(
        {(v["cfg"]["phi"], v["cfg"].get("scheme")) for v in data.values()}, key=str
    )
    for phi, scheme in combos:
        sel = by_cfg(data, phi=phi, scheme=scheme)
        fig, ax = plt.subplots(figsize=(7, 4))
        xs = [v["cfg"]["delta"] for v in sel]
        i = names.index("cusum_0.5")
        series = {
            "CUSUM с допуском": [(v["p"][:, 0, i] <= 0.0005).mean() for v in sel],
            "CUSUM без допуска": [(v["p"][:, 1, i] <= 0.0005).mean() for v in sel],
            "правило 168 ч": [v["simple"][:, 1].mean() for v in sel],
            "ADWIN": [v["river"][: min(500, len(v["river"])), 0].mean() for v in sel],
        }
        for idx, (lab, ys) in enumerate(series.items()):
            ax.plot(xs, ys, "o-", color=COLORS[idx], label=lab)
        ax.axvline(0.25, ls="--", color="gray")
        ax.text(0.26, 0.5, "допуск", color="gray")
        ax.set_xlabel("сдвиг среднего ошибки δ, sd")
        ax.set_ylabel("доля периодов с тревогой")
        ax.set_title(f"φ = {phi}, калибровка {scheme or 'mbb'}")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(figs / f"e4_tolerance_phi{phi}_{scheme or 'mbb'}.png", dpi=150)
        plt.close(fig)
        out.append(f"![Допуск φ={phi}](e4_tolerance_phi{phi}_{scheme or 'mbb'}.png)\n")
        harmless = [v for v in sel if 0 < v["cfg"]["delta"] <= v["cfg"]["tol"]]
        if harmless:
            v = harmless[-1]
            summary.append(
                f"- Гипотеза 4, φ = {phi}, {scheme or 'mbb'}, безвредный сдвиг δ = {v['cfg']['delta']}: тревог с допуском "
                f"{(v['p'][:, 0, i] <= 0.0005).mean():.3f}, без допуска {(v['p'][:, 1, i] <= 0.0005).mean():.3f}, "
                f"простое правило 168 ч {v['simple'][:, 1].mean():.3f}"
            )


def section_e5(root, out, figs, summary):
    from fleetcal.fleet import RULES

    data = load(root, "e5")
    if not data:
        return
    out.append(
        "## Парк из 100 моделей: общий фактор, общее событие, вычитание медианы по парку\n"
    )
    out.append(
        "Ошибки моделей связаны общим фактором с долей дисперсии ρ. Сценарии: изменений нет; у 10% моделей сдвиг "
        "0,5 sd; общее событие – все модели на 48 часов сдвинуты на 1 sd (безвредно для решения о переобучении). "
        "Вариант «медиана» вычитает из ошибки каждой модели медиану по парку в тот же час. Уровень на парк 0,05. "
        "V – ложные тревоги на парк за период; мощность – доля найденных изменившихся моделей; FDR – средняя доля "
        "ложных среди тревог.\n"
    )
    rows = []
    for v in by_cfg(data):
        cfg = v["cfg"]
        p, changed = v["p"], v["changed"]
        scen = (
            "общее событие"
            if cfg["shock"]
            else ("10% изменились" if cfg["pi"] else "нет изменений")
        )
        for var, vname in enumerate(("исходная", "медиана")):
            for d, dname in enumerate(("cusum_0.25", "winmean_168")):
                for rule in ("bonferroni", "bh", "by"):
                    vs, tp, fdp = [], [], []
                    for r in range(p.shape[0]):
                        rej = RULES[rule](p[r, var, :, d].astype(float), 0.05)
                        fv = int((rej & ~changed[r]).sum())
                        vs.append(fv)
                        if changed[r].any():
                            tp.append((rej & changed[r]).sum() / changed[r].sum())
                        fdp.append(fv / max(1, rej.sum()))
                    vs = np.array(vs)
                    rows.append(
                        [
                            cfg["rho"],
                            scen,
                            cfg.get("scheme", "mbb"),
                            vname,
                            dname,
                            rule,
                            p.shape[0],
                            f"{vs.mean():.3f}",
                            f"{(vs >= 1).mean():.3f}",
                            f"{(vs >= 3).mean():.3f}",
                            f"{np.mean(tp):.2f}" if tp else "–",
                            f"{np.mean(fdp):.3f}",
                        ]
                    )
    out.append(
        table(
            [
                "ρ",
                "сценарий",
                "калибровка",
                "ошибка",
                "детектор",
                "правило",
                "повторов",
                "E[V]",
                "P(V≥1)",
                "P(V≥3)",
                "мощность",
                "FDR",
            ],
            rows,
        )
    )
    out.append("")
    for row in rows:
        if (
            row[1] == "общее событие"
            and row[3] == "cusum_0.25"
            and row[4] == "bonferroni"
        ):
            summary.append(
                f"- Общее событие, ρ = {row[0]}, {row[2]}, ошибка {row[3]}: ложных тревог на парк E[V] = {row[7]}, P(V≥3) = {row[9]}"
            )


def section_e6(root, out, figs, summary):
    data = load(root, "e6")
    if not data:
        return
    names = list(next(iter(data.values()))["det_names"])
    out.append("## Сезонность и разложение ряда\n")
    out.append(
        "Ошибка = суточная сезонность амплитуды A (в sd шума) + AR(1) с φ = 0,6. Методы: raw_mbb – блочный бутстреп "
        "исходного ряда; raw_smbb – сезонный блочный бутстреп (блоки кратны суткам и начинаются в той же фазе); "
        "phase_mbb – вычитание среднего профиля по часу суток, оценённого на опоре; stl_mbb – вычитание сезонной "
        "составляющей STL, оценённой на опоре. При δ = 0 это уровень, при δ = 0,5 – мощность.\n"
    )
    rows = []
    for v in by_cfg(data):
        cfg = v["cfg"]
        for m, method in enumerate(v["methods"]):
            for d in ("cusum_0.5", "winmean_168"):
                pv = v["p"][:, m, names.index(d)]
                rows.append(
                    [
                        cfg["A"],
                        cfg["delta"],
                        method,
                        d,
                        pv.size,
                        rate(pv <= 0.05),
                        rate(pv <= 0.0005),
                    ]
                )
    out.append(
        table(
            ["A", "δ", "метод", "детектор", "повторов", "при 0,05", "при 0,0005"], rows
        )
    )
    out.append("")


def section_e8(root, out, figs, summary):
    data = load(root, "e8")
    if not data:
        return
    names = list(next(iter(data.values()))["det_names"])
    out.append("## Изменения без роста среднего\n")
    out.append(
        "Гипотеза касается только среднего уровня ошибки. Здесь в периоде растёт автокорреляция (0,6 → 0,85) или "
        "дисперсия (×1,5) без роста среднего; показано, как часто метод всё равно поднимает тревогу.\n"
    )
    rows = []
    for v in by_cfg(data):
        for d in ("cusum_0.5", "ewma_0.2", "winmean_168"):
            pv = v["p"][:, names.index(d)]
            rows.append(
                [
                    v["cfg"]["case"],
                    v["cfg"].get("scheme", "mbb"),
                    d,
                    pv.size,
                    rate(pv <= 0.05),
                    rate(pv <= 0.0005),
                ]
            )
    out.append(
        table(
            ["случай", "калибровка", "детектор", "повторов", "при 0,05", "при 0,0005"],
            rows,
        )
    )
    out.append("")


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results"
    figs = HERE / ("report" if root.name == "results" else f"report_{root.name}")
    figs.mkdir(exist_ok=True)
    out, summary = [], []
    n_files = sum(1 for _ in root.rglob("*.npz"))
    for fn in (
        section_e1,
        section_e2,
        section_e3,
        section_e4,
        section_e5,
        section_e6,
        section_e8,
    ):
        try:
            fn(root, out, figs, summary)
        except Exception as e:  # noqa: BLE001 - отчёт по остальным разделам должен собраться
            out.append(f"\n> Раздел {fn.__name__} не собран: {e!r}\n")
    head = [
        "# Проверка осуществимости методики: синтетические эксперименты\n",
        (
            f"Файлов результатов: {n_files}. Отчёт собран автоматически скриптом report.py; числа взяты из "
            "results/, интервалы – 95% Уилсона. Протокол и сетка – protocol.md.\n"
        ),
        "## Ключевые числа (автоматическая сводка, проверить по таблицам)\n",
        *summary,
        "",
    ]
    (figs / "REPORT.md").write_text("\n".join(head + out), encoding="utf8")
    print(f"Отчёт: {figs / 'REPORT.md'}, файлов {n_files}")


if __name__ == "__main__":
    main()
