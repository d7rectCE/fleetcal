"""Рисунки и таблицы отчёта из results/. Все числа берутся из файлов результатов.

    python -X utf8 paper/make_figures.py
Пишет paper/fig/*.png (300 dpi) и paper/tables.json.
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from matplotlib.ticker import FixedFormatter, FuncFormatter

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP))
from fleetcal.calib import calibrate, thresholds
from fleetcal.detectors import DETECTORS, path_max
from fleetcal.fleet import RULES
from fleetcal.sim import ar1

from report import load, wilson

R = EXP / "results"
FIG = HERE / "fig"
FIG.mkdir(exist_ok=True)
H, N = 720, 2000
NAMES = [d.name for d in DETECTORS]

C = {
    "blue": "#2a78d6",
    "navy": "#1c4f8f",
    "orange": "#eb6834",
    "aqua": "#1baf7a",
    "yellow": "#eda100",
    "magenta": "#e87ba4",
    "green": "#008300",
    "gray": "#6b6b6b",
    "light": "#d9d9d9",
}
plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Times New Roman"],
        "mathtext.fontset": "stix",
        "font.size": 9,
        "axes.labelsize": 9,
        "axes.titlesize": 9,
        "legend.fontsize": 7.5,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "lines.linewidth": 1.2,
        "lines.markersize": 4,
        "legend.frameon": False,
        "axes.grid": True,
        "grid.linewidth": 0.3,
        "grid.linestyle": ":",
        "grid.color": "#9a9a9a",
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)
W = 6.5  # ширина текста, дюймы
TABLES: dict = {}


def ru(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def panel(ax, letter: str):
    ax.text(
        -0.13,
        1.03,
        letter,
        transform=ax.transAxes,
        fontsize=10,
        fontweight="bold",
        va="bottom",
    )


def nominal(ax, y, text, x=0.02):
    ax.axhline(y, color="black", lw=0.8, ls="--", zorder=1)
    ax.text(
        x, y * 1.15, text, transform=ax.get_yaxis_transform(), fontsize=7, color="black"
    )


def _comma(v, _pos=None):
    return "0" if v == 0 else f"{v:.6g}".replace(".", ",").replace("-", "\u2212")


def save(fig, name):
    """Десятичная запятая на всех числовых осях (ГОСТ), затем сохранение."""
    for ax in fig.axes:
        keep = getattr(ax, "keep_ticks", ())
        for which, axis in (("x", ax.xaxis), ("y", ax.yaxis)):
            if which not in keep and not isinstance(
                axis.get_major_formatter(), FixedFormatter
            ):
                axis.set_major_formatter(FuncFormatter(_comma))
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def by(data, **want):
    return sorted(
        [
            v
            for v in data.values()
            if all(v["cfg"].get(k) == x for k, x in want.items())
        ],
        key=lambda v: json.dumps(v["cfg"], sort_keys=True),
    )


def ratio_ci(mask: np.ndarray, level: float):
    k, n = int(mask.sum()), mask.size
    lo, hi = wilson(k, n)
    return k / n / level, lo / level, hi / level


def arrow(ax, a, b):
    ax.add_patch(
        FancyArrowPatch(
            a, b, arrowstyle="-|>", mutation_scale=8, lw=0.7, color="#404040"
        )
    )


# ---------------------------------------------------------------- рисунок 1: схема метода
def fig_pipeline():
    fig, ax = plt.subplots(figsize=(W, 2.05))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 36)
    steps = [
        ("Ошибки\nмоделей парка\n$e_{k,t}$", "#f2f2f2"),
        ("Вычитание\nмедианы\nпо парку", "#dbe8f8"),
        ("Вычитание\nсуточного\nпрофиля", "#dbe8f8"),
        ("Скор CUSUM\nпо отклонению\nот референсной выборки", "#fde3d6"),
        ("$p$-значение\nмаксимума\nскора", "#fde3d6"),
        ("Бонферрони:\nтревога, если\n$p_k \\leq \\alpha/K$", "#d7f0e6"),
    ]
    w, h, y0, gap = 14.4, 15, 19.5, 2.6
    xs = []
    for i, (text, col) in enumerate(steps):
        x = 0.6 + i * (w + gap)
        xs.append(x)
        ax.add_patch(
            FancyBboxPatch(
                (x, y0),
                w,
                h,
                boxstyle="round,pad=0.25,rounding_size=1.2",
                fc=col,
                ec="#404040",
                lw=0.6,
            )
        )
        ax.text(
            x + w / 2,
            y0 + h / 2 - 0.8,
            text,
            ha="center",
            va="center",
            fontsize=7.2,
            linespacing=1.2,
        )
        ax.text(
            x + 0.7,
            y0 + h - 0.5,
            str(i + 1),
            ha="left",
            va="top",
            fontsize=7,
            fontweight="bold",
            color="#404040",
        )
        if i:
            arrow(ax, (x - gap + 0.2, y0 + h / 2), (x - 0.2, y0 + h / 2))
    bx, by_, bw, bh = xs[2] - 5, 1.0, xs[4] + w - xs[2] + 10, 11
    ax.add_patch(
        FancyBboxPatch(
            (bx, by_),
            bw,
            bh,
            boxstyle="round,pad=0.25,rounding_size=1.2",
            fc="#fff6dc",
            ec="#404040",
            lw=0.6,
            ls="--",
        )
    )
    ax.text(
        bx + bw / 2,
        by_ + bh / 2,
        "Калибровка по референсной выборке: модель AR($p$) с $t$-инновациями,\n"
        "$B$ искусственных периодов без изменений, сдвиг на допуск $\\delta$",
        ha="center",
        va="center",
        fontsize=7.2,
    )
    arrow(ax, (xs[2] + w / 2, y0 - 0.3), (xs[2] + w / 2, by_ + bh + 0.3))
    arrow(ax, (xs[4] + w / 2, by_ + bh + 0.3), (xs[4] + w / 2, y0 - 0.3))
    save(fig, "fig01_pipeline")


# ---------------------------------------------------------------- рисунок 2: работа метода на одном ряде
def fig_example():
    specs = (DETECTORS[1],)
    thr_iid = thresholds(
        path_max(np.random.default_rng(1).standard_normal((20000, H)), specs), [0.0005]
    )[0, 0]
    tau = 380
    for seed in range(200):
        x = ar1(np.random.default_rng(1000 + seed), 1, N + H, 0.6)[0]
        x[N + tau :] += 1.0
        ref, mon = x[:N], x[N:]
        z = (mon - ref.mean()) / ref.std()
        s = np.zeros(H)
        for t in range(H):
            s[t] = max(0.0, (s[t - 1] if t else 0.0) + z[t] - 0.5)
        if (s[:tau] > thr_iid).any():
            early = int(np.argmax(s[:tau] > thr_iid))
            break
    boot = calibrate(ref, "sieve_t", H, 20000, seed=7, specs=specs)
    thr = thresholds(boot, [0.05, 0.005, 0.0005])[:, 0]
    t_ref, t_mon = np.arange(-300, 0), np.arange(H)
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(W, 3.8),
        sharex=True,
        gridspec_kw={"height_ratios": [1, 1.3], "hspace": 0.12},
    )
    ax = axes[0]
    ax.plot(t_ref, x[N - 300 : N], color=C["gray"], lw=0.5)
    ax.plot(t_mon, x[N:], color="black", lw=0.5)
    ax.axvspan(-300, 0, color=C["light"], alpha=0.45, lw=0)
    ax.axvline(tau, color=C["orange"], lw=0.9)
    ax.text(
        tau + 6,
        5.6,
        "начало ухудшения (сдвиг 1 sd)",
        color=C["orange"],
        fontsize=7,
        va="top",
    )
    ax.text(-292, 5.6, "референсная выборка", fontsize=7, va="top", color=C["gray"])
    ax.text(8, 5.6, "период мониторинга (30 сут)", fontsize=7, va="top")
    ax.set_ylabel("ошибка, sd")
    ax.set_ylim(-3.6, 6.0)
    panel(ax, "а")
    ax = axes[1]
    ax.plot(t_mon, s, color="black", lw=0.9, label="CUSUM, $k=0{,}5$")
    ax.axhline(
        thr_iid,
        color=C["magenta"],
        lw=1.0,
        ls="--",
        label="штатный порог (незав. данные), $K=100$",
    )
    for c, lab, col in zip(
        thr,
        ("$K=1$", "$K=10$", "$K=100$"),
        (C["aqua"], C["blue"], C["navy"]),
        strict=True,
    ):
        ax.axhline(c, color=col, lw=1.0, label=f"калибровка AR-sieve, {lab}")
    ax.plot(early, s[early], marker="v", color=C["magenta"], ms=6, zorder=5)
    ax.annotate(
        "ложная тревога штатного порога",
        (early, s[early]),
        (early + 30, thr[2] + 18),
        fontsize=7,
        arrowprops={"arrowstyle": "-", "lw": 0.5},
    )
    hit = int(np.argmax(s > thr[2]))
    ax.plot(hit, s[hit], marker="o", color=C["navy"], ms=5, zorder=5)
    ax.annotate(
        f"тревога через {hit - tau} ч после начала",
        (hit, s[hit]),
        (hit - 250, s[hit] + 45),
        fontsize=7,
        arrowprops={"arrowstyle": "-", "lw": 0.5},
    )
    ax.axvline(tau, color=C["orange"], lw=0.9)
    ax.axvspan(-300, 0, color=C["light"], alpha=0.45, lw=0)
    ax.set_ylabel("скор CUSUM")
    ax.set_xlabel("время от начала периода, ч")
    ax.set_xlim(-300, H)
    ax.set_ylim(0, max(s.max(), thr[2]) * 1.12)
    ax.legend(loc="upper left", fontsize=7)
    panel(ax, "б")
    save(fig, "fig02_example")
    TABLES["example"] = {
        "thr_iid": thr_iid,
        "thr": list(thr),
        "tau": tau,
        "hit": hit,
        "early": early,
    }


# ---------------------------------------------------------------- рисунок 3: штатные пороги
def fig_h1():
    d = load(R, "e1")
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True)
    series = [
        (
            "CUSUM, $k=0{,}5$",
            lambda v: 100 * v["alarms"][:, 2, NAMES.index("cusum_0.5")].mean(),
            C["blue"],
            "o",
            "-",
        ),
        (
            "EWMA, $\\lambda=0{,}2$",
            lambda v: 100 * v["alarms"][:, 2, NAMES.index("ewma_0.2")].mean(),
            C["aqua"],
            "s",
            "-",
        ),
        (
            "тест средней, 168 ч",
            lambda v: 100 * v["alarms"][:, 2, NAMES.index("winmean_168")].mean(),
            C["green"],
            "^",
            "-",
        ),
        (
            "ADWIN (river)",
            lambda v: 100 * v["river_counts"][:, 0].mean(),
            C["orange"],
            "D",
            "--",
        ),
        (
            "Page–Hinkley (river)",
            lambda v: 100 * v["river_counts"][:, 1].mean(),
            C["magenta"],
            "v",
            "--",
        ),
        (
            "DDM на бинарной ошибке (river)",
            lambda v: 100 * v["river_counts"][:, 2].mean(),
            C["yellow"],
            "P",
            "--",
        ),
    ]
    rows = []
    for ax, noise, letter in zip(axes, ("gauss", "t3"), ("а", "б"), strict=True):
        sel = by(d, noise=noise)
        phis = [v["cfg"]["phi"] for v in sel]
        for lab, fn, col, mk, ls in series:
            ys = np.array([fn(v) for v in sel])
            ys = np.where(ys > 0, ys, np.nan)
            ax.plot(
                phis,
                ys,
                ls,
                color=col,
                marker=mk,
                label=lab,
                mfc="white" if ls == "--" else col,
                mew=0.8,
            )
        nominal(ax, 0.05, "номинал 0,05", x=0.62)
        ax.set_yscale("log")
        ax.set_ylim(0.01, 2000)
        ax.set_xlabel("автокорреляция ошибки $\\varphi$")
        ax.set_title(
            "гауссов шум" if noise == "gauss" else "шум $t_3$ (тяжёлые хвосты)"
        )
        panel(ax, letter)
        for v in sel:
            a = v["alarms"]
            cells = []
            for dn in ("cusum_0.5", "ewma_0.2", "winmean_168"):
                m = a[:, 2, NAMES.index(dn)]
                lo, hi = wilson(int(m.sum()), m.size)
                cells.append(f"{ru(100 * m.mean())} [{ru(100 * lo)}; {ru(100 * hi)}]")
            cnt = v["river_counts"].astype(float)
            riv = [ru(100 * cnt[cnt[:, j] >= 0, j].mean(), 1) for j in range(4)]
            rows.append(
                [
                    ru(v["cfg"]["phi"], 2),
                    "гаусс" if noise == "gauss" else "t3",
                    *cells,
                    *riv,
                ]
            )
    axes[0].set_ylabel("ложных тревог на парк из 100\nмоделей за период (30 сут)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.22))
    save(fig, "fig03_h1")
    TABLES["h1"] = rows


# ---------------------------------------------------------------- рисунок 4: почему блочный бутстреп занижает хвост
def fig_tail():
    rng = np.random.default_rng(42)
    specs = (DETECTORS[1],)
    true = []
    for _ in range(10):
        x = ar1(rng, 5000, N + H, 0.6)
        z = (x[:, N:] - x[:, :N].mean(1, keepdims=True)) / x[:, :N].std(
            1, keepdims=True
        )
        true.append(path_max(z, specs)[:, 0])
    true = np.sort(np.concatenate(true))
    ref = ar1(np.random.default_rng(7), 1, N, 0.6)[0]
    curves = {
        "блочный (MBB)": calibrate(ref, "mbb", H, 50000, 1, specs=specs)[:, 0],
        "AR-sieve": calibrate(ref, "sieve", H, 50000, 2, specs=specs)[:, 0],
    }
    fig, ax = plt.subplots(figsize=(W * 0.62, 2.8))

    def surv(a):
        a = np.sort(a)
        return a, 1.0 - np.arange(len(a)) / len(a)

    xs, ys = surv(true)
    ax.plot(xs, ys, color="black", lw=1.6, label="истинное распределение")
    for (lab, a), col, ls in zip(
        curves.items(), (C["orange"], C["blue"]), ("--", "-"), strict=True
    ):
        xs, ys = surv(a)
        ax.plot(xs, ys, color=col, lw=1.1, ls=ls, label=f"бутстреп: {lab}")
    for lev, txt, xt in (
        (0.05, "уровень 0,05 ($K=1$)", 40),
        (0.0005, "уровень 0,0005 ($K=100$)", 53),
    ):
        ax.axhline(lev, color=C["gray"], lw=0.6, ls=":")
        ax.text(xt, lev * 1.3, txt, fontsize=7, color=C["gray"])
    ax.set_yscale("log")
    ax.set_ylim(2e-5, 1.2)
    ax.set_xlim(0, 75)
    ax.set_xlabel("максимум скора CUSUM за период, $m$")
    ax.set_ylabel("$P(M \\geq m)$")
    ax.legend(loc="upper right")
    save(fig, "fig04_tail")
    q = {lab: float(np.quantile(a, 1 - 0.0005)) for lab, a in curves.items()}
    q["истина"] = float(np.quantile(true, 1 - 0.0005))
    q95 = {lab: float(np.quantile(a, 0.95)) for lab, a in curves.items()}
    q95["истина"] = float(np.quantile(true, 0.95))
    TABLES["tail"] = {"q9995": q, "q95": q95}


# ---------------------------------------------------------------- рисунок 5: уровень калибровки
def fig_h2():
    d = load(R, "e2")
    core = [
        v
        for v in by(d, noise="gauss", n=2000)
        if not {"ell_mult", "seed_tag", "tag"} & set(v["cfg"])
    ]
    schemes = list(core[0]["schemes"])
    lab = {
        "iid": "независимый",
        "mbb": "блочный (MBB)",
        "sb": "стационарный (SB)",
        "sieve": "AR-sieve",
    }
    col = {
        "iid": C["magenta"],
        "mbb": C["orange"],
        "sb": C["yellow"],
        "sieve": C["blue"],
    }
    mk = {"iid": "v", "mbb": "s", "sb": "D", "sieve": "o"}
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True)
    i = NAMES.index("cusum_0.5")
    for ax, lev, letter, ttl in zip(
        axes,
        (0.05, 0.0005),
        ("а", "б"),
        ("уровень 0,05 на модель ($K=1$)", "уровень 0,0005 на модель ($K=100$)"),
        strict=True,
    ):
        for s, sc in enumerate(schemes):
            phis, r, lo, hi = [], [], [], []
            for v in core:
                a, b, c = ratio_ci(v["p"][:, s, i] <= lev, lev)
                phis.append(v["cfg"]["phi"])
                r.append(max(a, 1e-2))
                lo.append(max(b, 1e-2))
                hi.append(c)
            off = (s - 1.5) * 0.008
            ax.errorbar(
                np.array(phis) + off,
                r,
                yerr=[np.array(r) - lo, np.array(hi) - r],
                color=col[sc],
                marker=mk[sc],
                capsize=1.5,
                elinewidth=0.6,
                label=lab[sc],
                mfc="white" if sc != "sieve" else col[sc],
                mew=0.8,
            )
        ax.axhspan(0.5, 2.0, color=C["light"], alpha=0.5, lw=0, zorder=0)
        ax.axhline(1.0, color="black", lw=0.8, ls="--")
        ax.set_yscale("log")
        ax.set_ylim(0.1, 4000)
        ax.set_xlabel("автокорреляция ошибки $\\varphi$")
        ax.set_title(ttl)
        panel(ax, letter)
    axes[0].set_ylabel("фактический уровень / номинал")
    axes[0].legend(loc="upper left", fontsize=7)
    save(fig, "fig05_h2")
    rows = []
    for v in core:
        cells = []
        for s, _ in enumerate(schemes):
            a = (v["p"][:, s, i] <= 0.05).mean() / 0.05
            b = (v["p"][:, s, i] <= 0.0005).mean() / 0.0005
            cells.append(f"{ru(a)} / {ru(b, 1)}")
        rows.append(
            [ru(v["cfg"]["phi"], 2), f"{v['p'].shape[0]:,}".replace(",", " "), *cells]
        )
    TABLES["h2"] = rows
    sens = []
    for v in by(d, phi=0.6):
        cfg = v["cfg"]
        if cfg.get("tag"):
            continue
        cond = []
        if cfg.get("noise") == "t3":
            cond.append("шум t3")
        if cfg.get("n", 2000) != 2000:
            cond.append(f"референсная выборка {cfg['n']}")
        if "ell_mult" in cfg:
            cond.append(f"длина блока ×{ru(cfg['ell_mult'], 1)}")
        if "seed_tag" in cfg:
            cond.append("другой сид")
        cells = {
            sc: ru((v["p"][:, s, i] <= 0.0005).mean() / 0.0005, 1)
            for s, sc in enumerate(v["schemes"])
        }
        sens.append(
            [
                ", ".join(cond) or "базовые условия",
                f"{v['p'].shape[0]:,}".replace(",", " "),
            ]
            + [cells.get(sc, "–") for sc in schemes]
        )
    TABLES["h2_sens"] = sens


# ---------------------------------------------------------------- рисунок 6: тяжёлые хвосты
def fig_tails():
    d = load(R, "e2")
    tails = by(d, tag="tails")
    order = [
        ("gauss", 2000, 0.6),
        ("t3", 2000, 0.6),
        ("t3", 2000, 0.9),
        ("t3", 8000, 0.6),
    ]
    dets = [
        ("cusum_0.5", "CUSUM"),
        ("ewma_0.2", "EWMA"),
        ("winmean_168", "тест средней"),
    ]

    def get(noise, n, phi):
        return next(
            v
            for v in tails
            if v["cfg"]["noise"] == noise
            and v["cfg"]["n"] == n
            and v["cfg"]["phi"] == phi
        )

    fig, axes = plt.subplots(1, 2, figsize=(W, 2.9), sharey=True)
    for ax, lev, letter in zip(axes, (0.05, 0.0005), ("а", "б"), strict=True):
        yt, yl, y = [], [], 0
        for noise, n, phi in order:
            v = get(noise, n, phi)
            for dn, dl in dets:
                for s, sc in enumerate(v["schemes"]):
                    a, lo, hi = ratio_ci(v["p"][:, s, NAMES.index(dn)] <= lev, lev)
                    a, lo = max(a, 0.05), max(lo, 0.05)
                    col = C["blue"] if sc == "sieve" else C["orange"]
                    ax.errorbar(
                        a,
                        y + (0.18 if s else -0.18),
                        xerr=[[a - lo], [hi - a]],
                        fmt="o" if sc == "sieve" else "s",
                        color=col,
                        ms=3.5,
                        capsize=1.5,
                        elinewidth=0.6,
                    )
                yt.append(y)
                yl.append(
                    f"{'гаусс' if noise == 'gauss' else '$t_3$'}, $\\varphi$={ru(phi, 1)}, n={n}: {dl}"
                )
                y += 1
            y += 0.6
        ax.axvspan(0.5, 2.0, color=C["light"], alpha=0.5, lw=0, zorder=0)
        ax.axvline(1, color="black", ls="--", lw=0.8)
        ax.set_xscale("log")
        ax.set_xlim(0.1, 300)
        ax.set_yticks(yt)
        ax.set_yticklabels(yl, fontsize=7)
        ax.keep_ticks = ("y",)
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("фактический уровень / номинал")
        ax.set_title(f"уровень {ru(lev, 4).rstrip('0')} на модель")
        panel(ax, letter)
    handles = [
        plt.Line2D(
            [],
            [],
            marker="o",
            ls="",
            color=C["blue"],
            label="AR-sieve, остатки референсной выборки",
        ),
        plt.Line2D(
            [],
            [],
            marker="s",
            ls="",
            color=C["orange"],
            label="AR-sieve, $t$-инновации",
        ),
    ]
    fig.legend(
        handles=handles, loc="lower center", ncol=2, bbox_to_anchor=(0.62, -0.08)
    )
    save(fig, "fig06_tails")
    rows = []
    for noise, n, phi in order:
        v = get(noise, n, phi)
        for dn, dl in dets:
            cells = []
            for s, _ in enumerate(v["schemes"]):
                pv = v["p"][:, s, NAMES.index(dn)]
                cells.append(
                    f"{ru((pv <= 0.05).mean() / 0.05)} / {ru((pv <= 0.0005).mean() / 0.0005, 1)}"
                )
            rows.append(
                [
                    "гаусс" if noise == "gauss" else "t3",
                    ru(phi, 1),
                    str(n),
                    dl,
                    f"{v['p'].shape[0]:,}".replace(",", " "),
                    *cells,
                ]
            )
    TABLES["tails"] = rows


# ---------------------------------------------------------------- рисунок 7: задержка при равном уровне
E3_DETS = [
    ("cusum_0.25", "CUSUM, $k=0{,}25$", C["blue"], "o", "-"),
    ("cusum_0.5", "CUSUM, $k=0{,}5$", C["navy"], "s", "-"),
    ("ewma_0.05", "EWMA, $\\lambda=0{,}05$", C["aqua"], "D", "-"),
    ("slidemean_168", "скользящее среднее, 168 ч", C["green"], "^", "-"),
    ("winmean_168", "тест средней, окна 168 ч", C["orange"], "v", "--"),
]


def det_stats(v, m, lv, dn):
    h, tau = v["hits"].astype(int)[:, m, lv, NAMES.index(dn)], v["tau"].astype(int)
    det = (h >= tau) & (h < H)
    return (
        det.mean(),
        (np.median(h[det] - tau[det]) if det.any() else np.nan),
        (h < tau).mean(),
    )


def plain(label: str) -> str:
    return label.replace("$", "").replace("{,}", ",").replace("\\lambda", "λ")


def fig_h3():
    d = load(R, "e3")
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.5))
    for ax, phi, letter in zip(axes[:2], (0.3, 0.6), ("а", "б"), strict=True):
        sel = by(d, phi=phi, scheme="sieve")
        deltas = [v["cfg"]["delta"] for v in sel]
        for dn, lab, col, mk, ls in E3_DETS:
            ax.plot(
                deltas,
                [det_stats(v, 0, 2, dn)[0] for v in sel],
                ls,
                color=col,
                marker=mk,
                label=lab,
                mfc="white" if ls == "--" else col,
                mew=0.8,
            )
        ax.plot(
            deltas,
            [det_stats(v, 2, 2, "cusum_0.5")[0] for v in sel],
            ":",
            color=C["magenta"],
            marker="x",
            label="whitening + штатный порог",
        )
        ax.set_xlabel("сдвиг среднего ошибки $\\delta$, sd")
        ax.set_ylim(-0.03, 1.03)
        ax.set_xticks([0.25, 0.5, 1.0])
        ax.set_title(f"$\\varphi$ = {ru(phi, 1)}, $K=100$")
        panel(ax, letter)
    axes[0].set_ylabel("доля найденных до конца периода")
    ax = axes[2]
    v = by(d, phi=0.6, delta=1.0, scheme="sieve")[0]
    for dn, lab, col, mk, ls in E3_DETS:
        ys = [det_stats(v, 0, lv, dn)[1] for lv in range(3)]
        ax.plot(
            [1, 10, 100],
            ys,
            ls,
            color=col,
            marker=mk,
            label=lab,
            mfc="white" if ls == "--" else col,
            mew=0.8,
        )
    ax.set_xscale("log")
    ax.set_xticks([1, 10, 100])
    ax.set_xlim(0.7, 140)
    ax.set_xlabel("моделей в парке $K$")
    ax.set_ylabel("медианная задержка, ч")
    ax.set_title("$\\varphi$ = 0,6, $\\delta$ = 1 sd")
    panel(ax, "в")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=3,
        bbox_to_anchor=(0.5, -0.2),
        fontsize=7,
    )
    fig.subplots_adjust(wspace=0.38)
    save(fig, "fig07_h3")
    rows = []
    for phi in (0.3, 0.6, 0.9):
        for dn, lab, *_ in E3_DETS:
            cells = []
            for v in by(d, phi=phi, scheme="sieve"):
                p, dl, _ = det_stats(v, 0, 2, dn)
                cells.append(f"{ru(p)} / {'–' if np.isnan(dl) else int(dl)}")
            rows.append([ru(phi, 1), plain(lab), *cells])
        cells = []
        for v in by(d, phi=phi, scheme="sieve"):
            p, dl, _ = det_stats(v, 2, 2, "cusum_0.5")
            cells.append(f"{ru(p)} / {'–' if np.isnan(dl) else int(dl)}")
        rows.append([ru(phi, 1), "whitening + штатный порог (CUSUM)", *cells])
    TABLES["h3"] = rows
    TABLES["h3_early"] = max(
        det_stats(v, 0, 2, dn)[2] for v in by(d, scheme="sieve") for dn, *_ in E3_DETS
    )


# ---------------------------------------------------------------- рисунок 8: допуск
def fig_h4():
    d = load(R, "e4")
    i, w = NAMES.index("cusum_0.5"), NAMES.index("winmean_168")
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True)
    rows = []
    for ax, phi, letter in zip(axes, (0.3, 0.6), ("а", "б"), strict=True):
        sel = by(d, phi=phi, scheme="sieve")
        xs = [v["cfg"]["delta"] for v in sel]
        series = [
            (
                "CUSUM с допуском",
                [(v["p"][:, 0, i] <= 5e-4).mean() for v in sel],
                C["blue"],
                "o",
                "-",
            ),
            (
                "CUSUM без допуска",
                [(v["p"][:, 1, i] <= 5e-4).mean() for v in sel],
                C["blue"],
                "o",
                "--",
            ),
            (
                "тест средней с допуском",
                [(v["p"][:, 0, w] <= 5e-4).mean() for v in sel],
                C["green"],
                "^",
                "-",
            ),
            (
                "тест средней без допуска",
                [(v["p"][:, 1, w] <= 5e-4).mean() for v in sel],
                C["green"],
                "^",
                "--",
            ),
            (
                "правило «скольз. среднее 168 ч > допуска»",
                [v["simple"][:, 1].mean() for v in sel],
                C["orange"],
                "s",
                ":",
            ),
            (
                "ADWIN (river)",
                [v["river"][:500, 0].mean() for v in sel],
                C["magenta"],
                "D",
                ":",
            ),
        ]
        ax.axvspan(-0.05, 0.25, color=C["light"], alpha=0.5, lw=0, zorder=0)
        for lab, ys, col, mk, ls in series:
            ax.plot(
                xs,
                ys,
                ls,
                color=col,
                marker=mk,
                label=lab,
                mfc="white" if ls != "-" else col,
                mew=0.8,
            )
        ax.axvline(0.25, color="black", lw=0.6)
        ax.set_xlim(-0.03, 1.03)
        ax.set_xlabel("постоянный сдвиг среднего ошибки $\\delta$, sd")
        ax.set_title(f"$\\varphi$ = {ru(phi, 1)}, допуск 0,25 sd, $K=100$")
        panel(ax, letter)
        for v in sel:
            rows.append(
                [
                    ru(phi, 1),
                    ru(v["cfg"]["delta"], 2),
                    *(
                        ru((v["p"][:, k, j] <= 5e-4).mean(), 3)
                        for j in (i, w)
                        for k in (0, 1)
                    ),
                    ru(v["simple"][:, 1].mean(), 3),
                    ru(v["river"][:500, 0].mean(), 3),
                    ru(v["river"][:500, 1].mean(), 3),
                ]
            )
    axes[0].set_ylabel("доля периодов с тревогой")
    handles, _ = axes[0].get_legend_handles_labels()
    handles.append(
        Patch(color=C["light"], label="безвредные изменения ($\\delta \\leq$ допуска)")
    )
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=3,
        bbox_to_anchor=(0.5, -0.25),
        fontsize=7,
    )
    save(fig, "fig08_h4")
    TABLES["h4"] = rows


# ---------------------------------------------------------------- рисунок 9: парк
def fleet_stats(v, var, det, rule):
    p, ch = v["p"], v["changed"]
    vs, tp = [], []
    for r in range(p.shape[0]):
        rej = RULES[rule](p[r, var, :, det].astype(float), 0.05)
        vs.append(int((rej & ~ch[r]).sum()))
        if ch[r].any():
            tp.append((rej & ch[r]).sum() / ch[r].sum())
    vs = np.array(vs)
    return vs.mean(), (vs >= 3).mean(), (np.mean(tp) if tp else np.nan), p.shape[0]


def fig_fleet():
    d = load(R, "e5")
    sel = by(d, scheme="sieve")
    fig, axes = plt.subplots(
        1, 2, figsize=(W, 2.8), gridspec_kw={"width_ratios": [1.55, 1]}
    )
    ax = axes[0]
    scen = [(s, rho) for s in (False, True) for rho in (0.0, 0.3, 0.6)]
    bars = [
        (0, "bonferroni", "исходная ошибка, Бонферрони", C["orange"], None),
        (1, "bonferroni", "минус медиана, Бонферрони", C["blue"], None),
        (0, "bh", "исходная ошибка, BH", C["orange"], "////"),
        (1, "bh", "минус медиана, BH", C["blue"], "////"),
    ]
    width = 0.2
    for j, (shock, rho) in enumerate(scen):
        v = next(
            v
            for v in sel
            if v["cfg"]["shock"] == shock
            and v["cfg"]["rho"] == rho
            and v["cfg"]["pi"] == 0.0
        )
        for b, (var, rule, lab, col, hatch) in enumerate(bars):
            ev = fleet_stats(v, var, 0, rule)[0]
            ax.bar(
                j + (b - 1.5) * width,
                max(ev, 1e-3),
                width,
                color=col if hatch is None else "white",
                edgecolor=col,
                hatch=hatch,
                lw=0.7,
                label=lab if j == 0 else None,
            )
    ax.axhline(0.05, color="black", lw=0.8, ls="--")
    ax.text(
        1.01, 0.05, "0,05", transform=ax.get_yaxis_transform(), fontsize=7, va="center"
    )
    ax.axvline(2.5, color=C["gray"], lw=0.5)
    ax.set_yscale("log")
    ax.set_ylim(5e-3, 3000)
    ax.set_xticks(range(len(scen)))
    ax.set_xticklabels([f"$\\rho$ = {ru(r, 1)}" for _, r in scen], fontsize=7.5)
    ax.keep_ticks = ("x",)
    for xc, txt in ((1, "нет изменений"), (4, "общее событие (48 ч)")):
        ax.text(
            xc,
            -0.2,
            txt,
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="top",
            fontsize=8,
        )
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("ложных тревог на парк за период, E[V]")
    ax.legend(loc="upper left", fontsize=6.8, ncol=2)
    panel(ax, "а")
    ax = axes[1]
    rhos = (0.0, 0.3, 0.6)
    for var, rule, lab, col, ls in (
        (0, "bonferroni", "исходная, Бонферрони", C["orange"], "-"),
        (1, "bonferroni", "медиана, Бонферрони", C["blue"], "-"),
        (0, "bh", "исходная, BH", C["orange"], "--"),
        (1, "bh", "медиана, BH", C["blue"], "--"),
    ):
        ys = [
            fleet_stats(
                next(v for v in sel if v["cfg"]["pi"] == 0.1 and v["cfg"]["rho"] == r),
                var,
                0,
                rule,
            )[2]
            for r in rhos
        ]
        ax.plot(
            rhos,
            ys,
            ls,
            color=col,
            marker="o",
            mfc="white" if ls == "--" else col,
            mew=0.8,
            label=lab,
        )
    ax.set_ylim(0, 1.05)
    ax.set_xticks(rhos)
    ax.set_xlabel("доля общего фактора в дисперсии $\\rho$")
    ax.set_ylabel("доля найденных ухудшившихся моделей")
    ax.set_title("10 % моделей ухудшились на 0,5 sd", fontsize=8, loc="right")
    ax.legend(loc="lower left", fontsize=6.8)
    panel(ax, "б")
    fig.subplots_adjust(wspace=0.34)
    save(fig, "fig09_fleet")
    rows = []
    for v in sorted(
        sel, key=lambda v: (v["cfg"]["pi"], v["cfg"]["shock"], v["cfg"]["rho"])
    ):
        scn = (
            "общее событие"
            if v["cfg"]["shock"]
            else ("10 % ухудшились" if v["cfg"]["pi"] else "нет изменений")
        )
        for var, vn in ((0, "исходная"), (1, "минус медиана")):
            cells = []
            for rule in ("bonferroni", "bh"):
                ev, p3, pw, n = fleet_stats(v, var, 0, rule)
                cells += [ru(ev), ru(p3), "–" if np.isnan(pw) else ru(pw)]
            rows.append([scn, ru(v["cfg"]["rho"], 1), vn, str(n), *cells])
    TABLES["fleet"] = rows


# ---------------------------------------------------------------- рисунок 10: сезонность
def fig_season():
    d = load(R, "e6")
    i = NAMES.index("cusum_0.5")
    lab = {
        "raw": "без обработки",
        "phase": "минус профиль по часу суток",
        "stl": "минус сезонность STL",
    }
    col = {"raw": C["orange"], "phase": C["blue"], "stl": C["aqua"]}
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.45))
    for ax, delta, lev, letter, ttl in (
        (axes[0], 0.0, 0.05, "а", "уровень, $K=1$ (номинал 0,05)"),
        (axes[1], 0.5, 0.0005, "б", "мощность, сдвиг 0,5 sd, $K=100$"),
    ):
        for a_i, amp in enumerate((0.5, 1.0)):
            v = by(d, A=amp, delta=delta, scheme="sieve")[0]
            for m, meth in enumerate(v["methods"]):
                key = str(meth).split("_")[0]
                ax.bar(
                    a_i + (m - 1) * 0.26,
                    (v["p"][:, m, i] <= lev).mean(),
                    0.26,
                    color=col[key],
                    label=lab[key] if a_i == 0 else None,
                    lw=0,
                )
        if delta == 0.0:
            ax.axhline(0.05, color="black", ls="--", lw=0.8)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["амплитуда 0,5 sd", "амплитуда 1 sd"])
        ax.keep_ticks = ("x",)
        ax.grid(axis="x", visible=False)
        ax.set_title(ttl)
        panel(ax, letter)
    axes[0].set_ylabel("доля периодов с тревогой")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.1))
    save(fig, "fig10_season")
    rows = []
    for amp in (0.5, 1.0):
        v0 = by(d, A=amp, delta=0.0, scheme="sieve")[0]
        v1 = by(d, A=amp, delta=0.5, scheme="sieve")[0]
        for m, meth in enumerate(v0["methods"]):
            key = str(meth).split("_")[0]
            rows.append(
                [
                    ru(amp, 1),
                    lab[key],
                    ru((v0["p"][:, m, i] <= 0.05).mean(), 3),
                    ru((v0["p"][:, m, i] <= 5e-4).mean(), 4),
                    ru((v1["p"][:, m, i] <= 5e-4).mean(), 2),
                ]
            )
    TABLES["season"] = rows


def tab_nuisance():
    d = load(R, "e8")
    rows = []
    case_ru = {
        "none": "без изменений",
        "phi_up": "автокорреляция 0,6 → 0,85",
        "var_up": "дисперсия × 1,5",
    }
    for case in ("none", "phi_up", "var_up"):
        v = by(d, case=case, scheme="sieve")[0]
        cells = []
        for dn in ("cusum_0.5", "ewma_0.2", "winmean_168"):
            pv = v["p"][:, NAMES.index(dn)]
            cells.append(f"{ru((pv <= 0.05).mean(), 3)} / {ru((pv <= 5e-4).mean(), 4)}")
        rows.append([case_ru[case], *cells])
    TABLES["nuisance"] = rows


def counts():
    reps = {}
    for exp in ("e1", "e2", "e3", "e4", "e5", "e6", "e8"):
        tot = 0
        for f in (R / exp).glob("*.npz"):
            with np.load(f) as z:
                tot += json.loads(str(z["meta"]))["reps"]
        reps[exp] = tot
    TABLES["counts"] = {"files": sum(1 for _ in R.rglob("*.npz")), "reps": reps}


if __name__ == "__main__":
    for fn in (
        fig_pipeline,
        fig_example,
        fig_h1,
        fig_tail,
        fig_h2,
        fig_tails,
        fig_h3,
        fig_h4,
        fig_fleet,
        fig_season,
        tab_nuisance,
        counts,
    ):
        fn()
        print("готово:", fn.__name__, flush=True)
    (HERE / "tables.json").write_text(
        json.dumps(TABLES, ensure_ascii=False, indent=1, default=float), encoding="utf8"
    )
