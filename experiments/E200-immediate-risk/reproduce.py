"""One-command E200 simulation and verification. Run from code/. No historical data used."""

from __future__ import annotations

import argparse
import hashlib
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
from fleetcal.risk import RiskMonitor, _log_bound, _stakes

H = 720
STEP = 24
Q = 0.0005
SEEDS = (200016, 200116)
NAMES = ("iid", "dependent", "strong", "moderate", "pulse", "stationary")
METHODS = ("PH+0", "PH+96", "scan", "scan K=1", "PH", "mean", "fixed", "split", "white")
RESULTS = HERE / "results"
REPORT = HERE / "report"


@njit
def boundaries(ref_log, live_log, bounds, cutoff):
    """Minimum live sum at each length. Product-mixture is increasing in that sum."""
    out = np.empty((H + 1, H + 1), np.int16)
    out[:, 0] = 1
    for r in range(H + 1):
        for n in range(1, H + 1):
            # Also monotone in r. Use a short bracket for the next row.
            left = 0 if r == 0 else out[r - 1, n]
            right = n + 1
            while left < right:
                mid = (left + right) // 2
                val = 0.0
                for i in range(len(ref_log)):
                    for j in range(len(live_log)):
                        x = r * ref_log[i] + mid * live_log[j] - bounds[n - 1, i, j] - cutoff
                        if x >= 0:
                            val = 1.0
                            break
                        val += math.exp(x)
                    if val >= 1:
                        break
                if val >= 1:
                    right = mid
                else:
                    left = mid + 1
            out[r, n] = left
    return out


def tables(delta):
    a, b = _stakes(H, H)
    denom = _log_bound(H, np.arange(1, H + 1), a, b, delta)
    return tuple(
        boundaries(np.log1p(-a), np.log1p(b), denom, math.log((H // STEP) * len(a) * len(b) / q)) for q in (Q, 0.05)
    )


@njit
def generate(u, scenario):
    bits = np.empty(u.shape, np.uint8)
    for i in range(len(u)):
        for t in range(2 * H):
            prob = 0.15
            if scenario == 1:
                if t < H:
                    last = bits[i, t - t % 2 - 1] if t >= 2 else 0
                    prob = 0.10 if last == t % 2 else 0.20
                else:
                    prob = 0.08
                    for j in range(max(H, t - 8), t):
                        if bits[i, j]:
                            prob = 0.20
                            break
            if scenario in (2, 3, 4) and t >= H + 144 and (scenario != 4 or t < H + 168):
                prob = 0.25 if scenario == 3 else 0.45
            if scenario == 5 and t > 0:
                prob = 0.915 if bits[i, t - 1] else 0.015
            bits[i, t] = u[i, t] < prob
    return bits


@njit
def ph_flags(y):
    # River 0.26.1, mode up. Reset on the observation AFTER each crossing.
    out = np.zeros(len(y), np.bool_)
    mean = 0.0
    total = 0.0
    low = math.inf
    n = 0
    for j in range(len(y)):
        n += 1
        mean += (y[j] - mean) / n
        total = 0.9999 * total + (y[j] - mean) - 0.01
        low = min(low, total)
        if n >= 30 and total - low > 8:
            out[j] = True
            mean = 0.0
            total = 0.0
            n = 0
            low = math.inf
    return out


@njit
def first_release(paths, rare, single, delta, stress):
    # Zero encodes no release. Every method gets its own, separate budget.
    times = np.zeros((len(paths), 9), np.int16)
    prefix = np.zeros(H + 1, np.int32)
    for i in range(len(paths)):
        y = paths[i, H:]
        flags = ph_flags(y)
        r = int(paths[i, :H].sum())
        last = -H
        b = 0.15 + delta
        upper = r / H + math.sqrt(math.log(2 / Q) / (2 * H)) + delta
        innovation_sum = 0.0
        for t in range(1, H + 1):
            hit = y[t - 1]
            prefix[t] = prefix[t - 1] + hit
            if flags[t - 1]:
                last = t
                if not times[i, 4]:
                    times[i, 4] = t
            for s in range(0, t, STEP):
                n = t - s
                k = prefix[t] - prefix[s]
                if not times[i, 3] and k >= single[r, n]:
                    times[i, 3] = t
                if k >= rare[r, n]:
                    if not times[i, 2]:
                        times[i, 2] = t
                    if t == last and not times[i, 0]:
                        times[i, 0] = t
                    if s < last and t - last <= 96 and not times[i, 1]:
                        times[i, 1] = t
            if not times[i, 5] and prefix[t] / t - r / H - delta >= math.sqrt(0.5 * (1 / H + 1 / t) * math.log(H / Q)):
                times[i, 5] = t
            if not times[i, 6] and prefix[t] * math.log(3 - 2 * b) + (t - prefix[t]) * math.log(1 - 2 * b) >= math.log(
                1 / Q
            ):
                times[i, 6] = t
            if not times[i, 7] and prefix[t] * math.log(3) - t * math.log1p(2 * upper) >= math.log(2 / Q):
                times[i, 7] = t
            if stress:
                mu = 0.915 if paths[i, H + t - 2] else 0.015
                innovation_sum += (hit - mu) / 2
                if not times[i, 8] and innovation_sum >= math.sqrt(0.5 * t * math.log(H / Q)):
                    times[i, 8] = t
    return times


def check_path(path, delta, rare, single):
    """Verify the complete crossing set, not just one final indicator."""
    y = path[H:]
    detector = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    flags = []
    for bit in y:
        detector.update(int(bit))
        flags.append(detector.drift_detected)
    np.testing.assert_array_equal(flags, ph_flags(y))
    r = int(path[:H].sum())
    expected = first_release(path[None], rare, single, delta, False)[0, :4]
    sums = np.r_[0, np.cumsum(y, dtype=np.int32)]
    for j, (mode, delay, q, cut) in enumerate(
        (("flags", 0, Q, rare), ("flags", 96, Q, rare), ("standalone", 0, Q, rare), ("standalone", 0, 0.05, single))
    ):
        obj = RiskMonitor({"x": path[:H]}, delta=delta, mode=mode, followup=delay, alpha=q)
        when = 0
        for t, (bit, flag) in enumerate(zip(y, flags, strict=True), 1):
            row = obj.update("x", bit, flag=flag, tick=t)
            stop = row.last_flag if mode == "flags" and row.eligible else t
            s = np.arange(0, stop, STEP)
            crosses = bool(np.any(sums[t] - sums[s] >= cut[r, t - s]))
            if crosses != (row.p_value <= q):
                raise AssertionError((j, r, t, row))
            if row.alert:
                if when:
                    raise AssertionError("duplicate")
                when = t
        if when != expected[j]:
            raise AssertionError((j, when, expected[j]))


def draw(seed, scenario, count):
    rng = np.random.default_rng(np.random.SeedSequence([seed, scenario]))
    for start in range(0, count, 1000):
        yield generate(rng.random((min(1000, count - start), 2 * H)), scenario)


def summarize(times, scenario):
    rows = {}
    for j, name in enumerate(METHODS):
        if j == 8 and scenario != 5:
            continue
        t = times[:, j]
        timely = (145 <= t) & (t <= 336)
        row = {"n": len(t), "issued": int((t > 0).sum())}
        if scenario in (2, 3, 4):
            row.update(
                early=int(((t > 0) & (t < 145)).sum()),
                by24=int(((t >= 145) & (t <= 168)).sum()),
                by192=int(timely.sum()),
                by576=int((t >= 145).sum()),
                penalized=float(np.where(timely, t - 144, 192).mean()),
            )
        rows[name] = row
    return rows


def interval(k, n):
    tail = 0.05 / 10
    return (
        0.0 if not k else float(beta.ppf(tail, k, n - k + 1)),
        1.0 if k == n else float(beta.isf(tail, k + 1, n - k)),
    )


def digest(p):
    data = p.read_bytes()
    if p.suffix in (".md", ".py"):
        data = data.replace(b"\r\n", b"\n")
    if p.name == "README.md":
        data = data.split("\n## Итог ·".encode())[0].rstrip()
    return hashlib.sha256(data).hexdigest()


def save_json(path, content):
    data = (json.dumps(content, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"{path.name} differs from stored result")
    if not path.exists():
        path.write_bytes(data)


def save_array(path, data):
    if path.exists():
        np.testing.assert_array_equal(np.load(path, allow_pickle=False), data)
    else:
        np.save(path, data, allow_pickle=False)


def check_generator():
    # Boundary positions, pair ordering, and the eight-step memory of the null.
    u = np.full((1, 2 * H), 0.3)
    for z, stop in [(2, H), (4, 168)]:
        expected = np.zeros(2 * H, np.uint8)
        expected[H + 144 : H + stop] = 1
        np.testing.assert_array_equal(generate(u, z)[0], expected)
    assert not generate(u, 3).any() and not generate(u, 0).any()
    u[:] = 0.15
    u[0, H] = 0
    u[0, H + 1 : H + 8] = 0.3
    bits = generate(u, 1)[0]
    np.testing.assert_array_equal(bits[:4], [0, 1, 1, 0])
    assert bits[H + 8] == 1
    u[0, H + 8] = 0.3
    assert generate(u, 1)[0, H + 9] == 0
    u[:] = 0.5
    u[0, 0] = 0.1
    assert generate(u, 5).all()


def run(smoke):
    check_generator()
    computed = {}
    summary = {}
    files = []
    if not smoke:
        RESULTS.mkdir(exist_ok=True)
    for seed in SEEDS[:1] if smoke else SEEDS:
        summary[seed] = {}
        for z, case in enumerate(NAMES[:3] if smoke else NAMES):
            delta = 0.05 if z == 1 else 0.0
            if delta not in computed:
                computed[delta] = tables(delta)
            rare, single = computed[delta]
            blocks = []
            for paths in draw(seed, z, 6 if smoke else (40000 if z < 2 else 4000)):
                if not blocks:
                    check_path(paths[0], delta, rare, single)
                blocks.append(first_release(paths, rare, single, delta, z == 5))
            times = np.concatenate(blocks)
            if np.any((times[:, 0] > 0) & (times[:, 1] == 0)) or np.any((times[:, 1] > 0) & (times[:, 2] == 0)):
                raise AssertionError("gating must be a subset")
            summary[seed][case] = summarize(times, z)
            print(seed, case, len(times), summary[seed][case]["scan"], flush=True)
            if not smoke:
                item = RESULTS / f"{seed}-{case}.npy"
                save_array(item, times)
                files.append(item)
    if smoke:
        return
    files.append(RESULTS / "summary.json")
    save_json(files[-1], summary)
    report(summary)
    sources = [HERE / "README.md", HERE / "reproduce.py", ROOT / "fleetcal/risk.py"]
    manifest = {
        "state": "complete",
        "columns": METHODS,
        "no_release": 0,
        "seeds": SEEDS,
        "inputs": {p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
        "artifacts": {p.name: digest(p) for p in files},
        "versions": {
            "python": platform.python_version(),
            **{m.__name__: m.__version__ for m in (np, numba, river, scipy, matplotlib)},
        },
    }
    status = RESULTS / "status.json"
    # The reviewed report changed a counterfactual decision branch only.
    # Preserve the old manifest and require bit-identical data on a full replay.
    if status.exists() and digest(status) == "33d3fd692782b4d5d2d9b1bcfa84daa8f76db3d3ae871591f9e396cf4fef6c2b":
        initial = json.loads(status.read_text(encoding="utf-8"))
        save_json(RESULTS / "initial-status.json", initial)
        key = "experiments/E200-immediate-risk/reproduce.py"
        initial["inputs"][key] = manifest["inputs"][key]
        if initial != json.loads(json.dumps(manifest)):
            raise ValueError("the reviewed release changed data or the protocol")
        temp = RESULTS / "verified.tmp"
        save_json(temp, manifest)
        temp.replace(status)
    else:
        save_json(status, manifest)


def report(summary):
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    REPORT.mkdir(exist_ok=True)
    lines = [
        "# E200. Проверка роста среднего условного риска в момент флага",
        "",
        "[Протокол и команда](../README.md) · [Числа](../results/summary.json) · [Манифест](../results/status.json) · [Обоснование](../../../docs/risk.md)",
        "",
        "## Приёмка",
        "",
        "Один и тот же бюджет 0,05 на 100 моделей за 720 ч. Для нулей приведена верхняя односторонняя граница вероятности пересечения на одном адресе и её произведение на 100. Это перенос по сумме для одинаковых маргинальных законов, без моделирования 100 независимых рядов. Проверка на всех тактах покрывает оба подмножества тактов по флагу. Для каждой стороны применена поправка на десять проверок.",
        "",
        "| Сид | Нуль | Число / пути | Верхняя p ложной заявки | Верхняя E[V] |",
        "|---|---|---:|---:|---:|",
    ]
    upper = []
    lower = []
    for seed, values in summary.items():
        for case in NAMES[:2]:
            r = values[case]["scan"]
            k, n = r["issued"], r["n"]
            lo, hi = interval(k, n)
            upper.append(hi)
            lower.append(lo)
            lines.append(f"| {seed} | {case} | {k}/{n} | {hi:.7f} | {100 * hi:.5f} |")
    lines += ["", "| Режим | Сид | К 192 при 0,45 | Нижняя | Верхняя |", "|---|---|---:|---:|---:|"]
    verdicts = []
    for method in METHODS[:3]:
        cis = []
        for seed, values in summary.items():
            r = values["strong"][method]
            k, n = r["by192"], r["n"]
            lo, hi = interval(k, n)
            cis.append((lo, hi))
            lines.append(f"| {method} | {seed} | {k}/{n} | {lo:.2%} | {hi:.2%} |")
        passed = max(upper) <= Q and min(x[0] for x in cis) >= 0.8
        # A lower bound for all looks does not extend to a subset of looks.
        rejected = (method == "scan" and max(lower) > Q) or min(x[1] for x in cis) < 0.8
        verdicts.append(
            f"{method} — " + ("подтверждена" if passed else "опровергнута" if rejected else "не определена")
        )
    lines += [
        "",
        "**Гипотеза по режимам.** " + ". ".join(verdicts) + ".",
        "",
        "PH+0 даёт решение строго на флаге. PH+96 сохраняет право проверить следующие 96 наблюдений. В scan разрешён каждый такт. Положительный итог относится к сильному устойчивому ухудшению с известным началом только у генератора. Один пропущенный сдвиг не превращается в успех при наличии множества сырых флагов.",
        "",
        "![Доля первых решений к 192-му наблюдению](power.png)",
        "",
        "## Пары уровня и обнаружения",
        "",
        "В первых двух столбцах нулей и в стрессе указано число первых заявок. По альтернативам приведены попадания за 192 такта из всех путей. Для марковского стресса стационарность не исключает роста среднего условного риска на отдельном отрезке. Считать все заявки столбца ошибочными нельзя.",
        "",
        "| Сид | Метод | iid /40000 | Зависимый /40000 | Сильный /4000 | Умеренный /4000 | Импульс /4000 | Стресс /4000 |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for seed, values in summary.items():
        for method in METHODS:
            nums = [
                str(values[case][method]["by192" if j in (2, 3, 4) else "issued"]) if method in values[case] else "—"
                for j, case in enumerate(NAMES)
            ]
            lines.append(f"| {seed} | {method} | " + " | ".join(nums) + " |")
    lines += [
        "",
        "PH — сырой индикатор, mean — средняя разность по префиксу, fixed — известная точечная граница, split — разделение бюджета опоры и проверки, white — известные инновации в стрессе. Подробные определения в протоколе. Различаются фактические уровни, требования к данным и нули. Таблица не устанавливает превосходства.",
        "",
        "## Начало и задержка",
        "",
        "Все знаменатели равны 4000. Ранняя заявка блокирует выдачу. В задержке все промахи к 192 получают 192. Для импульса попадание во время ухудшения показывает только столбец 24. Более поздние столбцы для него отражают календарное совпадение, не обязательно верное указание интервала.",
        "",
        "| Сид | Сценарий | Метод | Раньше | 24 | 192 | 576 | Средняя со штрафом |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for seed, values in summary.items():
        for case in NAMES[2:5]:
            for method in METHODS[:3]:
                r = values[case][method]
                lines.append(
                    f"| {seed} | {case} | {method} | {r['early']} | {r['by24']} | {r['by192']} | {r['by576']} | {r['penalized']:.1f} |"
                )
    lines += [
        "",
        "## Область вывода",
        "",
        "Эта симуляция проверяет реализацию на двух законах нуля и отдельно показывает, как меняется смысл цели при серийных ошибках. Сигнал относится к сравнению ограниченных потерь, не устанавливает физическую причину, величину неограниченного MAE или полезность переобучения. Для фиксированного однажды отобранного банка и условно на факте флага вывод не заявлен.",
        "",
        "Отклонений от протокола нет. Сырые массивы содержат первые времена заявок по каждому пути и методу. В манифесте указан порядок столбцов, ноль означает отсутствие решения.",
    ]
    (REPORT / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    y = np.arange(3)
    for j, (method, color) in enumerate(zip(METHODS[:3], ("#726896", "#1f647e", "#008573"), strict=True)):
        power = (
            np.array([[v[c][method]["by192"] / v[c][method]["n"] for c in NAMES[2:5]] for v in summary.values()]) * 100
        )
        positions = y + (j - 1) * 0.23
        ax.barh(positions, power.mean(axis=0), height=0.20, color=color, label=method)
        for series in power:
            ax.scatter(series, positions, color="#212529", s=13, zorder=3)
    ax.axvline(80, ls="--", color="#a94422", lw=1)
    ax.set_yticks(y, ["С 15% до 45%", "С 15% до 25%", "45% на 24 ч"])
    ax.invert_yaxis()
    ax.set_xlim(-1, 103)
    ax.set_xlabel("Первая заявка за 192 часа, % всех путей")
    ax.set_title("Два сида показаны точками, столбцы дают среднее", loc="left", fontsize=11)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    fig.savefig(REPORT / "power.png", dpi=165)
    plt.close(fig)
    print(verdicts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    run(parser.parse_args().smoke)
