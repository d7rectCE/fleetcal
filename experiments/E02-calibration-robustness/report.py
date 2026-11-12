"""Сводка E02 по results/ (работает и на частичных результатах): report/REPORT.md."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from fleetcal.fleet import RULES

HERE = Path(__file__).resolve().parent
H = 720
SHOW = ("cusum_0.5", "ewma_0.2", "winmean_168", "cusum_0.1", "ph_run_0.1")


def load(root: Path, exp: str) -> dict:
    groups = defaultdict(list)
    for f in sorted((root / exp).glob("*.npz")):
        if f.name.endswith(".tmp.npz"):
            continue
        with np.load(f) as z:
            meta = json.loads(str(z["meta"]))
            groups[meta["id"]].append((meta, {k: z[k] for k in z.files if k != "meta"}))
    out = {}
    for cid, items in groups.items():
        merged = {"cfg": items[0][0]["cfg"]}
        for key, val in items[0][1].items():
            merged[key] = val if val.dtype.kind == "U" else np.concatenate([it[1][key] for it in items])
        out[cid] = merged
    return out


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def ratio(mask, lev):
    lo, hi = wilson(int(mask.sum()), mask.size)
    return f"{mask.mean() / lev:.2f} [{lo / lev:.2f}; {hi / lev:.2f}]"


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results"
    out_dir = HERE / ("report" if root.name == "results" else f"report_{root.name}")
    out_dir.mkdir(exist_ok=True)
    out = ["# E02: сводка результатов (автоматически)\n"]

    lv = load(root, "level")
    if lv:
        out.append("## Уровень калибровки: факт / номинал [95% интервал]\n")
        rows = []
        for v in sorted(lv.values(), key=lambda v: json.dumps(v["cfg"], sort_keys=True)):
            names = list(v["det_names"])
            for s, sc in enumerate(v["schemes"]):
                for d in SHOW:
                    pv = v["p"][:, s, names.index(d)]
                    worst = max((v["p"][:, s, j] <= 0.005).mean() for j in range(len(names))) / 0.005
                    rows.append(
                        [json.dumps(v["cfg"], ensure_ascii=False), sc, d, pv.size]
                        + [ratio(pv <= lev, lev) for lev in (0.05, 0.005, 0.0005)]
                        + [f"{worst:.2f}"]
                    )
        out.append(
            table(
                ["конфигурация", "схема", "детектор", "повторов", "0,05", "0,005", "0,0005", "худший при 0,005"], rows
            )
        )
        out.append("")

    ph = load(root, "ph")
    if ph:
        out.append("## Page-Hinkley: доля периодов с тревогой при уровне 0,0005 (K = 100)\n")
        rows = []
        for v in sorted(ph.values(), key=lambda v: json.dumps(v["cfg"], sort_keys=True)):
            names = list(v["det_names"])
            cells = []
            for d in ("cusum_0.1", "ph_run_0.1", "cusum_0.5"):
                for k in (0, 1):
                    cells.append(f"{(v['p'][:, k, names.index(d)] <= 0.0005).mean():.3f}")
            rows.append([v["cfg"]["shift"], v["cfg"]["delta"], v["p"].shape[0], *cells])
        out.append(
            table(
                [
                    "сдвиг",
                    "δ",
                    "повторов",
                    "PH фикс. (=CUSUM 0,1), допуск",
                    "без допуска",
                    "PH river, допуск",
                    "без допуска",
                    "CUSUM 0,5, допуск",
                    "без допуска",
                ],
                rows,
            )
        )
        out.append("")

    fl = load(root, "fleet")
    if fl:
        out.append("## Парк из 100 моделей с ошибкой |AR|: ложные тревоги на парк E[V], номинал 0,05\n")
        rows = []
        for v in sorted(fl.values(), key=lambda v: v["cfg"]["rho"]):
            cells = []
            for var in (0, 1):
                for d in (0, 1):
                    for rule in ("bonferroni", "bh"):
                        vs = np.array(
                            [
                                RULES[rule](v["p"][r, var, :, d].astype(float), 0.05).sum()
                                for r in range(v["p"].shape[0])
                            ]
                        )
                        cells.append(f"{vs.mean():.3f}")
            rows.append([v["cfg"]["rho"], v["p"].shape[0], *cells])
        hdr = ["ρ", "парков"] + [
            f"{var}, {d}, {r}" for var in ("исх.", "медиана") for d in ("CUSUM", "тест ср.") for r in ("Бонф.", "BH")
        ]
        out.append(table(hdr, rows))
        out.append("")

    pw = load(root, "power")
    if pw:
        out.append("## Мощность на шуме t3 (φ = 0,6), калибровка sieve_t: доля найденных / медианная задержка, ч\n")
        rows = []
        dets = ("cusum_0.25", "cusum_0.5", "slidemean_168", "winmean_168")
        for v in sorted(pw.values(), key=lambda v: v["cfg"]["delta"]):
            hits, tau = v["hits"].astype(int), v["tau"].astype(int)
            for j, d in enumerate(dets):
                cells = []
                for lv_i in range(3):
                    h = hits[:, lv_i, j]
                    det = (h >= tau) & (h < H)
                    cells.append(
                        f"{det.mean():.2f} / {np.median(h[det] - tau[det]) if det.any() else float('nan'):.0f}"
                    )
                rows.append([v["cfg"]["delta"], d, hits.shape[0], *cells])
        out.append(table(["δ", "детектор", "повторов", "K = 1", "K = 10", "K = 100"], rows))
        out.append("")

    (out_dir / "REPORT.md").write_text("\n".join(out), encoding="utf8")
    print(f"Отчёт: {out_dir / 'REPORT.md'}")


if __name__ == "__main__":
    main()
