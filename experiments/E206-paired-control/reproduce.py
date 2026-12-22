"""Paired shadow-model experiment E206. Run from code/. Requires no external data."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import math
import platform
import sys
from pathlib import Path

import matplotlib
import numba
import numpy as np
import river
import scipy
from numba import njit
from river import drift
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from fleetcal.paired import FRACTIONS, WEIGHTS, PairedMonitor

E200 = HERE.parent / "E200-immediate-risk/reproduce.py"
spec = importlib.util.spec_from_file_location("e200_for_pair", E200)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
RESULTS = HERE / "results"
REPORT = HERE / "report"
H = 720
STEP = 24
Q = 0.0005
SEEDS = (206016, 206116)
CASES = ("near", "noisy", "dependent", "identical", "two_pct", "ten_pct", "small", "common", "off_grid", "strong")
METHODS = ("PH+0", "PH+96", "PH+192", "paired", "D-PH+192", "paired K=1", "mean D", "raw PH", "E200", "fixed", "split")
PRIMARY = ("PH+0", "PH+192", "paired")
# d is the probability that ONLY the control makes a mistake.
D_VALUES = np.array([0.01, 0.12, 0.04, 0.0, 0.01, 0.05, 0.0, 0.0, 0.01, 0.01])
G_VALUES = np.array([0.0, 0.0, 0.0, 0.1, 0.1, 0.1, 0.05, 0.0, 0.1, 0.3])


@njit
def generate(u, idx, d0, gap):
    y = np.zeros(u.shape, np.int8)
    control = np.zeros((len(u), H), np.int8)
    start = 212 if idx == 8 else 145
    for i in range(len(u)):
        for t in range(H):
            y[i, t] = u[i, t] < 0.15
        prev = 0
        for t in range(H):
            c = 0.45 if idx == 7 and t + 1 >= start else 0.15
            g = gap if t + 1 >= start else 0.0
            d = d0
            if idx == 2:
                c = 0.55 if prev else 0.12
                d = 0.15 if prev else 0.04
            x = u[i, t + H]
            # Partition probabilities: d, d+g, c-d, 1-c-d-g.
            v = 2 * d + g
            y[i, H + t] = int(d <= x < c + d + g)
            control[i, t] = int(x < d or v <= x < c + d + g)
            prev = y[i, H + t]
    return y, control


def paired_tables(q):
    """Minimum positives indexed by type of start and previous negatives."""
    tables = np.empty((2, H + 1), np.int32)
    pos = np.arange(H + 1, dtype=float)
    neg = pos[:, None]
    for j, w in enumerate((0.5 + 0.5 / (H // STEP), 0.5 / (H // STEP))):
        wealth = np.zeros((H + 1, H + 1))
        for f, weight in zip(FRACTIONS, WEIGHTS, strict=True):
            wealth += weight * np.exp(pos * np.log1p(f) + neg * np.log1p(-f))
        # In each row the wealth is strictly increasing with positive count.
        tables[j] = np.sum(wealth * w < 1 / q, axis=1)
    return tables


@njit
def crossing_times(paths, controls, rare, single):
    out = np.zeros((len(paths), 7), np.int16)
    pos = np.zeros(H + 1, np.int32)
    neg = np.zeros(H + 1, np.int32)
    for i in range(len(paths)):
        y = paths[i, H:]
        diff = y - controls[i]
        ph = old.ph_flags(y)
        dp = old.ph_flags(diff)
        last = -H
        other = -H
        r = out[i]
        for t in range(1, H + 1):
            if ph[t - 1]:
                last = t
            if dp[t - 1]:
                other = t
            pos[t] = pos[t - 1] + int(diff[t - 1] == 1)
            neg[t] = neg[t - 1] + int(diff[t - 1] == -1)
            if not r[6] and pos[t] - neg[t] >= math.sqrt(2 * t * math.log(H / Q)):
                r[6] = t
            for s in range(0, t, STEP):
                a = pos[t] - pos[s]
                b = neg[t] - neg[s]
                j = int(s > 0)
                if a >= single[j, b] and not r[5]:
                    r[5] = t
                if a < rare[j, b]:
                    continue
                if not r[3]:
                    r[3] = t
                if last == t and not r[0]:
                    r[0] = t
                if s < last:
                    if t - last <= 96 and not r[1]:
                        r[1] = t
                    if t - last <= 192 and not r[2]:
                        r[2] = t
                if s < other and t - other <= 192 and not r[4]:
                    r[4] = t
    return out


def check_generator():
    u = np.full((1, 2 * H), 0.90)
    u[0, H : H + 4] = [0.005, 0.015, 0.035, 0.25]
    u[0, H + 144 : H + 148] = [0.005, 0.099, 0.185, 0.27]
    y, c = generate(u, 4, D_VALUES[4], G_VALUES[4])
    np.testing.assert_array_equal(y[0, H : H + 4], [0, 1, 1, 0])
    np.testing.assert_array_equal(c[0, :4], [1, 0, 1, 0])
    np.testing.assert_array_equal(y[0, H + 144 : H + 148], [0, 1, 1, 0])
    np.testing.assert_array_equal(c[0, 144:148], [1, 0, 1, 0])
    u.fill(0.20)
    for idx, first in [(3, 145), (8, 212), (7, 145)]:
        y, c = generate(u, idx, D_VALUES[idx], G_VALUES[idx])
        assert not y[0, : H + first - 1].any() and y[0, H + first - 1 :].all()
        assert c[0, -1] == 1
        u[0, -1] = 0.06
        y, c = generate(u, idx, D_VALUES[idx], G_VALUES[idx])
        assert y[0, -1] and bool(c[0, -1]) == (idx == 7)
        u[0, -1] = 0.20
    u[0, H] = 0.06
    y, c = generate(u, 2, 0.04, 0.0)
    assert y[0, H] == 1 and c[0, 0] == 0 and y[0, H + 1] == 1 and c[0, 1] == 0


def check_path(path, control, rare, single, expected):
    y = path[H:]
    diff = y - control
    ph, dp = old.ph_flags(y), old.ph_flags(diff)
    for inputs, flags in ((y, ph), (diff, dp)):
        detector = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        for v, flag in zip(inputs, flags, strict=True):
            detector.update(int(v))
            if detector.drift_detected != flag:
                raise AssertionError("River PH mismatch")
    plus = np.r_[0, np.cumsum(diff == 1)]
    minus = np.r_[0, np.cumsum(diff == -1)]
    for j, (mode, delay, flags, q) in enumerate(
        (
            ("flags", 0, ph, Q),
            ("flags", 96, ph, Q),
            ("flags", 192, ph, Q),
            ("standalone", 0, ph, Q),
            ("flags", 192, dp, Q),
            ("standalone", 0, ph, 0.05),
        )
    ):
        obj = PairedMonitor(["x"], alpha=q, mode=mode, followup=delay)
        table = rare if q == Q else single
        first = 0
        for t, (a, b, flag) in enumerate(zip(y, control, flags, strict=True), 1):
            row = obj.update("x", a, b, tick=t, flag=flag)
            end = row.last_flag if mode == "flags" and row.eligible else t
            s = np.arange(0, end, STEP)
            crosses = np.any(plus[t] - plus[s] >= table[(s > 0).astype(int), minus[t] - minus[s]])
            if crosses != (row.p_value <= q):
                raise AssertionError((j, t, row))
            if row.alert:
                if first:
                    raise AssertionError("repeat")
                first = t
        if first != expected[j]:
            raise AssertionError((j, expected, first))


def measure(raw, idx):
    first = 212 if idx == 8 else 145
    rows = {}
    for j, name in enumerate(METHODS):
        t = raw[:, j]
        info = {"n": len(t), "issued": int((t != 0).sum())}
        if idx >= 3:
            info["early"] = int(((t > 0) & (t < first)).sum())
            for h in (96, 192, 576):
                deadline = min(H + 1 - first, h)
                event = (t >= first) & (t < first + deadline)
                info[f"by{h}"] = int(event.sum())
                info[f"penalty{h}"] = float(np.where(event, t - first + 1, deadline).mean())
        rows[name] = info
    return rows


def bands(k, n):
    tail = 0.05 / 18
    return (float(beta.ppf(tail, k, n - k + 1)) if k else 0.0, float(beta.isf(tail, k + 1, n - k)) if k < n else 1.0)


def digest(p):
    data = p.read_bytes()
    if p.suffix in (".py", ".md"):
        data = data.replace(b"\r\n", b"\n")
    if p == HERE / "README.md":
        data = data.split("\n## Итог ·".encode())[0].rstrip()
    return hashlib.sha256(data).hexdigest()


def save(p, data):
    if not isinstance(data, bytes):
        data = (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if p.exists():
        if p.read_bytes() != data:
            raise ValueError(f"{p.name} mismatch, preserving previous result")
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def run(smoke):
    check_generator()
    rare, single = paired_tables(Q), paired_tables(0.05)
    tables = old.tables(0.0)
    summary = {}
    files = []
    for seed in SEEDS[:1] if smoke else SEEDS:
        summary[seed] = {}
        for z in (0, 2, 3) if smoke else range(len(CASES)):
            rng = np.random.default_rng(np.random.SeedSequence([seed, z]))
            count = 6 if smoke else (40000 if z < 3 else 4000)
            blocks = []
            for start in range(0, count, 1000):
                u = rng.random((min(1000, count - start), 2 * H))
                paths, ctrl = generate(u, z, D_VALUES[z], G_VALUES[z])
                paired = crossing_times(paths, ctrl, rare, single)
                historical = old.first_release(paths, *tables, 0.0, False)
                if not start:
                    check_path(paths[0], ctrl[0], rare, single, paired[0])
                blocks.append(np.column_stack([paired, historical[:, [4, 2, 6, 7]]]))
            out = np.concatenate(blocks)
            if np.any((out[:, :3] > 0) & ((out[:, 3:4] == 0) | (out[:, :3] < out[:, 3:4]))):
                raise AssertionError("PH release before standalone")
            if z == 7 and np.any(out[:, :7]):
                raise AssertionError("common degradation must cancel")
            summary[seed][CASES[z]] = measure(out, z)
            print(seed, CASES[z], out.shape, out[:, :4].astype(bool).sum(axis=0), flush=True)
            if not smoke:
                buf = io.BytesIO()
                np.save(buf, out, allow_pickle=False)
                path = RESULTS / f"{seed}-{CASES[z]}.npy"
                save(path, buf.getvalue())
                files.append(path)
    if smoke:
        return
    files.append(RESULTS / "summary.json")
    save(files[-1], summary)
    report(summary)
    sources = [HERE / "README.md", HERE / "reproduce.py", ROOT / "fleetcal/paired.py", ROOT / "fleetcal/risk.py", E200]
    files += [REPORT / "REPORT.md", REPORT / "speed.png"]
    save(
        RESULTS / "status.json",
        {
            "state": "complete",
            "inputs": {p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
            "artifacts": {p.relative_to(HERE).as_posix(): digest(p) for p in files},
            "columns": METHODS,
            "no_release": 0,
            "seeds": SEEDS,
            "versions": {
                "python": platform.python_version(),
                **{m.__name__: m.__version__ for m in (np, numba, river, matplotlib, scipy)},
            },
        },
    )


def report(summary):
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    lines = [
        "# E206. Можно ли различить 15% и 25% за 192 часа, имея второй прогноз?",
        "",
        "[Протокол](../README.md) · [Формула и подключение](../../../docs/paired.md) · [Сводка](../results/summary.json) · [Хеши и порядок столбцов](../results/status.json)",
        "",
        "Два сида по 148 000 путей. На модель приходится q=0,0005 за 720 тактов. Для каждого правила выделен отдельный бюджет. Здесь один такт равен часу. Проверяем превышение среднего условного риска над одновременным контролем. Исходная модель может ухудшиться вместе с контрольной и остаться незамеченной. До часа 145 две версии в главных сценариях ошибаются одинаково часто. После него меняется только маргинальный риск рабочей версии.",
        "",
        "## Полные нули",
        "",
        "По 40 000 повторов в ячейке. Две односторонние границы для E[V] самостоятельного парного правила, каждое направление с поправкой 0,05/18. Верхние границы применимы и к фильтрам PH по вложению событий. Столбец PH без проверки приведён для ориентира. На зависимом нуле меняется сам условный риск обеих моделей, исторический E200 там проверяет иной нуль.",
        "",
        "| Сид | Сценарий | PH+0 | PH+96 | PH+192 | Парный | Нижняя | Верхняя | PH без проверки | E200 |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    limits = []
    for seed, rows in summary.items():
        for case in CASES[:3]:
            r = rows[case]
            x = r["paired"]
            lo, hi = bands(x["issued"], x["n"])
            limits.append((lo, hi))
            cells = " | ".join(str(r[k]["issued"]) for k in METHODS[:4])
            lines.append(
                f"| {seed} | {case} | {cells} | {100 * lo:.5f} | {100 * hi:.5f} | {r['raw PH']['issued']} | {r['E200']['issued']} |"
            )
    good = max(hi for _, hi in limits) <= Q
    failed = max(lo for lo, _ in limits) > Q
    lines += [
        "",
        "## Первичные решения",
        "",
        "Своевременной считается первая заявка в часы 145–336. Для каждого режима должно быть ≥80% в каждой серии и пройдены все нули. Хвост каждой границы 0,05/18, по направлениям отдельно. Указаны худшие по двум сидам нижняя и верхняя границы. Поздняя или преждевременная заявка не даёт попадания.",
        "",
        "| Расхождения до сдвига | Режим | 206016 из 4000 | 206116 из 4000 | Нижняя | Верхняя | Цель |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for case, label in zip(CASES[3:5], ("0%", "2%"), strict=True):
        for method in PRIMARY:
            v = [summary[seed][case][method] for seed in SEEDS]
            lo, hi = map(min, zip(*(bands(r["by192"], r["n"]) for r in v), strict=True))
            if hi < 0.8 or (failed and method == "paired"):
                verdict = "опровергнута"
            elif good and lo >= 0.8:
                verdict = "подтверждена"
            else:
                verdict = "не определена"
            lines.append(
                f"| {label} | {method} | {v[0]['by192']} | {v[1]['by192']} | {100 * lo:.2f}% | {100 * hi:.2f}% | {verdict} |"
            )
    lines += [
        "",
        "![Доля заявок к сроку и штраф за пропуски](speed.png)",
        "",
        "Положение точек на рисунке — среднее двух серий. В таблицах ниже обе серии раздельно. Меньший штраф означает меньшую задержку с учётом пропусков. Фактические уровни различаются, сравнения задержек описательные. Результат выбирает режим только для указанной модели расхождений. Дополнительный прогноз несёт информацию, которой нет в [однопоточной границе E203](../../E203-weak-limit/report/REPORT.md).",
        "",
        "## Остальные сроки и ориентиры",
        "",
        "PH использует потери рабочей версии, D-PH — разности. paired — самостоятельная проверка пар, paired K=1 меняет бюджет на q=0,05. mean D — средняя разность по префиксу, raw PH — любой первый флаг. E200, fixed и split сравнивают рабочий поток с его историей или порогом. Все методы получают одни и те же рабочие биты. Историческая опора отделена от наблюдения. При common у обеих версий риск вырастает с 15% до 45%, но разность точно нулевая. Там показаны выпуски после общего сдвига, а для парного правила это полный нуль.",
        "",
        "В каждой ячейке два значения через / в порядке 206016 и 206116. Для альтернатив знаменатель всегда 4000 на серию. Штраф — среднее число часов до решения включительно, с полным сроком за любой пропуск и преждевременный выпуск. В off_grid событие на часу 212, последний срок ограничен 509 часами. Обозначения условий приведены в порядке таблицы протокола.",
        "",
        "| i | Сценарий | Метод | Рано | К 96 | К 192 | К концу | Штраф 192 | Штраф до конца |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for i, case in enumerate(CASES[3:], 3):
        for method in METHODS:
            vals = [summary[s][case][method] for s in SEEDS]
            cells = ["/".join(str(v[k]) for v in vals) for k in ("early", "by96", "by192", "by576")]
            cells += ["/".join(f"{v[k]:.1f}" for v in vals) for k in ("penalty192", "penalty576")]
            lines.append(f"| {i} | {case} | {method} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Проверки",
        "",
        "Генератор проверяется на известных значениях, включая смену режима по прошлой ошибке. На первом пути каждого условия проверены флаги River на Y и D и все 720 пересечений контрольных таблиц по каждому из шести парных режимов через PairedMonitor. Для каждого пути проверено, что фильтры PH не выдают раньше самостоятельного парного режима. При полном совпадении после общей деградации выпуск запрещён самим нулевым разрывом. Отклонений от протокола нет.",
    ]
    save(REPORT / "REPORT.md", ("\n".join(lines) + "\n").encode())
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7), layout="constrained")
    x = np.arange(4)
    for ax, metric, title in zip(
        axes, ("by192", "penalty192"), ("Первая заявка за 192 ч, %", "Средняя задержка со штрафом, ч"), strict=True
    ):
        for j, (method, color) in enumerate(
            zip(("PH+0", "PH+192", "paired", "E200"), ("#b85a28", "#138777", "#214884", "#82808f"), strict=True)
        ):
            ys = [np.mean([summary[s][case][method][metric] for s in SEEDS]) for case in CASES[3:7]]
            ax.bar(
                x + 0.2 * (j - 1.5), np.array(ys) / (40 if metric == "by192" else 1), 0.18, label=method, color=color
            )
        if metric == "by192":
            ax.axhline(80, color="#793543", ls="--", lw=1)
        ax.set_ylim(0, 105 if metric == "by192" else 202)
        ax.set_xticks(x, ("0% · +10", "2% · +10", "10% · +10", "0% · +5"), fontsize=9)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(title, pad=10)
        ax.set_xlabel("Расхождения до сдвига · рост риска в п. п.", labelpad=9)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4, frameon=False)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    save(REPORT / "speed.png", buf.getvalue())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--smoke", action="store_true")
    run(p.parse_args().smoke)
