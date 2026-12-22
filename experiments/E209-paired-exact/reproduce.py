"""Exact integer checks for the binary special cases of PairedMonitor, E209."""

from __future__ import annotations

import argparse
import hashlib
import io
import itertools
import json
import math
import platform
import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from fleetcal.paired import FRACTIONS, WEIGHTS, PairedMonitor

H = 720
S = 30
FLEETS = (1, 5, 10, 100)
GAPS = (2, 5, 10, 30)
MAX = 576
assert FRACTIONS == (0.25, 0.50, 0.75, 0.99)
assert WEIGHTS == (0.1, 0.2, 0.3, 0.4)
# Exact rational stakes. For k positives out of n each term has denominator 100**n.
UP = [tuple(pow(100 + x, n) for n in range(H + 1)) for x in (25, 50, 75, 99)]
DOWN = [tuple(pow(100 - x, n) for n in range(H + 1)) for x in (25, 50, 75, 99)]


def crosses(n, k, price):
    numerator = sum((j + 1) * UP[j][k] * DOWN[j][n - k] for j in range(4))
    return numerator * price.denominator >= price.numerator * 10 * 100**n


def counts(h, price):
    """Count complete sign strings that have crossed by each n, padding after the first crossing."""
    survivors = [1]
    ever = [0]
    a = 1
    for n in range(1, h + 1):
        # The smallest crossing count cannot fall if the added sign is a minus.
        while a <= n and not crosses(n, a, price):
            a += 1
        assert not crosses(n, a - 1, price)
        pop = [x + y for x, y in zip([0] + survivors, survivors + [0], strict=True)]
        ever.append(2 * ever[-1] + sum(pop[a:]))
        survivors = pop[:a] + [0] * max(0, n + 1 - a)
        assert sum(survivors) + ever[-1] == 1 << n
    return ever


def plus_needed(k):
    return next(i for i in range(1, H + 1) if crosses(i, i, F(20 * k * 2 * S, S + 1)))


def power_series(r, g):
    # All strings have probability mass numerator over 100**n.
    # States for count 0 through r-1, remaining mass has already crossed.
    live = [1] + [0] * (r - 1)
    out = [F(0)]
    for n in range(1, MAX + 1):
        live = [x * (100 - g) + y * g for x, y in zip(live, [0] + live[:-1], strict=True)]
        out.append(1 - F(sum(live), 100**n))
        assert out[-1] >= out[-2]
    return out


def mixture(n, ever, d):
    # d/100 probability of each nonzero sign, 1-2d/100 for zero.
    return F(sum(math.comb(n, r) * d**r * (100 - 2 * d) ** (n - r) * ever[r] for r in range(n + 1)), 100**n)


def smoke():
    for h, price in ((6, F(2)), (10, F(7, 2)), (12, F(5))):
        count = counts(h, price)
        hits = 0
        for seq in itertools.product((-1, 1), repeat=h):
            account = [F(1)] * 4
            for sign in seq:
                for j, stake in enumerate((F(1, 4), F(1, 2), F(3, 4), F(99, 100))):
                    account[j] *= 1 + sign * stake
                if sum((j + 1) * a for j, a in enumerate(account)) >= 10 * price:
                    hits += 1
                    break
        assert hits == count[-1] > 0
        w = 0
        for seq in itertools.product((-1, 0, 1), repeat=6):
            pos = neg = 0
            for z in seq:
                pos += int(z == 1)
                neg += int(z == -1)
                if crosses(pos + neg, pos, price):
                    w += math.prod(12 if z else 76 for z in seq)
                    break
        assert F(w, 100**6) == mixture(6, count, 12)
        print(h, str(price), hits, flush=True)
    for k in FLEETS:
        obj = PairedMonitor([str(i) for i in range(k)], mode="standalone")
        r = plus_needed(k)
        for t in range(1, 145 + r):
            row = obj.update("0", int(t >= 145), 0, tick=t)
            assert row.alert == (t == 144 + r)
        for g in GAPS:
            values = power_series(r, g)
            n = 192
            assert values[n] == 1 - F(sum(math.comb(n, j) * g**j * (100 - g) ** (n - j) for j in range(r)), 100**n)
    print("PairedMonitor and binomial sums OK")


def compute():
    level = {}
    power = {}
    weights = []
    for k in FLEETS:
        first = counts(H, F(20 * k * 2 * S, S + 1))
        other = counts(H - 24, F(20 * k * 2 * S))
        weighted = [(H, first)] + [(h, other) for h in range(H - 24, 0, -24)]
        ev = k * sum(F(v[h], 1 << h) for h, v in weighted)
        iid = [k * sum(mixture(h, v, d) for h, v in weighted) for d in (1, 12)]
        assert iid[0] <= iid[1] <= ev
        level[k] = [str(x) for x in (*iid, ev)]
        for h, v in weighted:
            weights.append({"K": k, "start": H - h + 1, "signs": h, "crossed_strings": v[h]})
        r = plus_needed(k)
        power[k] = {}
        for g in GAPS:
            ys = power_series(r, g)
            need = next((n for n, p in enumerate(ys) if 5 * p >= 4), None)
            power[k][g] = {"plus": r, "minimum": need, "probability": {n: str(ys[n]) for n in (96, 192, 576)}}
    return level, power, weights


def report(level, power):
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    lines = [
        "# E209. Точный расчёт по числу расхождений",
        "",
        "[Протокол](../README.md) · [Формула монитора](../../../docs/paired.md) · [Дроби и достижимые сроки](../results/exact.json) · [Манифест](../results/status.json)",
        "",
        "## Граница на число ложных заявок",
        "",
        "При нулевом допуске для данного начала знаки +1 и −1 умножают каждое слагаемое на 1+λ и 1−λ. Нули можно удалить. На каждом такте условная вероятность плюса при расхождении не превосходит 1/2, если условная вероятность дополнительного промаха рабочей версии не превосходит вероятности обратного исхода. Это более узкий класс, чем нуль в виде ограничения средней разности за отрезок.",
        "",
        "Для формального сравнения в каждый момент сначала разыграем факт расхождения с условной вероятностью из данной истории. При расхождении возьмём очередное независимое равномерное число из отдельной последовательности для знаков и присвоим плюс по условной вероятности плюса среди расхождений. Остальные данные разыгрываются условно по результату. С теми же числами строим честные знаки по порогу 1/2. До любого момента каждый полученный знак не больше соответствующего честного. Рост любого знака увеличивает все произведения. Поэтому при пересечении на случайном числе расхождений честная последовательность пересекла порог хотя бы раз к концу доступного срока, даже если само появление расхождений зависит от прошлого. Для каждого начала достаточно отдельного такого сравнения.",
        "",
        "Среди строк из n знаков храним число ещё не пересекавших строк с j плюсами. Каждый шаг прибавляет состояния j и j−1 предыдущей строки. Убираем состояния, где смесь достигла 1/(q·вес начала). Число достигших к моменту n восстанавливаем из остатка среди 2ⁿ строк. Для постоянных iid вероятностей двух знаков d усредняем дробь по числу ненулевых знаков Bin(n,2d). Для зависимого случая используем все n знаков. Складываем по началам и адресам. Сумма завышает риск при перекрытии событий. Независимость адресов не требуется. Границы применимы и к выпуску по флагам.",
        "",
        "| K | Верхняя E[V] при 2% различий iid | При 24% iid | Поточечный нуль, любое число различий |",
        "|---:|---:|---:|---:|",
    ]
    for k, vals in level.items():
        # Report conservative upper bounds at seven decimal places.
        upper = [math.ceil(F(x) * 10**7) / 10**7 for x in vals]
        lines.append(f"| {k} | " + " | ".join(f"{x:.7f}" for x in upper) + " |")
    lines += [
        "",
        "## Точный срок при односторонних ошибках",
        "",
        "Только для самостоятельного режима. Если все разности нулевые до сдвига, а затем независимы со значениями 0 или +1, первый старт доминирует над каждым более поздним. Пусть r — первое число плюсов, при котором смесь из четырёх произведений с весом первого начала достигает 1/q. Вероятность обнаружения за n часов в точности равна P{Bin(n,g) ≥ r}. Сроком считается число часов после начала, включая первый изменённый час. До конца периода доступно 576 часов. Прочерк означает, что срок не достигнут. Одна ошибка контроля при правильном прогнозе рабочей версии уже выводит наблюдённую траекторию за рамки этой модели.",
        "",
        "![Мощность по срокам для K=100](deadline.png)",
        "",
        "| K | Добавка g | Нужно плюсов | К 96 ч | К 192 ч | К 576 ч | Минимум часов до 80% |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k, rows in power.items():
        for g, r in rows.items():
            cells = " | ".join(f"{100 * float(F(x)):.2f}%" for x in r["probability"].values())
            lines.append(f"| {k} | {g} п.п. | {r['plus']} | {cells} | {r['minimum'] or '—'} |")
    lines += ["", "## Решение", ""]
    for g in (10, 5):
        row = power[100][g]
        if 5 * F(row["probability"][192]) < 4:
            verdict = "опровергнута"
        elif F(level[100][-1]) <= F(1, 20):
            verdict = "подтверждена"
        else:
            verdict = "не определена"
        lines.append(f"При K=100 и росте на {g} п.п. цель 80% за 192 ч {verdict} для указанной модели пар.")
        lines.append("")
    lines.append(
        "Расчёт использует точные рациональные ставки и сравнения. Полный перебор коротких рядов проверяет динамическую рекурсию, порог для одних плюсов проверен публичным API. Округление binary64 во всех возможных последовательностях не моделируется. Отклонений от протокола нет. Результат ограничивает область применения, оставляет в силе выводы E206 по его собственному критерию и не задаёт срока при двусторонних расхождениях."
    )
    fig, ax = plt.subplots(figsize=(8.4, 4.4), layout="constrained")
    r = plus_needed(100)
    for g, c in zip(GAPS, ("#854566", "#c07324", "#197e77", "#264382"), strict=True):
        vals = power_series(r, g)
        ax.plot(range(MAX + 1), [100 * float(v) for v in vals], label=f"+{g} п. п.", lw=2.2, color=c)
        need = power[100][g]["minimum"]
        if need:
            ax.scatter([need], [100 * float(vals[need])], color=c, zorder=3)
            ax.annotate(f"{need} ч", (need, 80), xytext=(7, -15), textcoords="offset points", color=c)
    ax.axhline(80, ls="--", color="#666", lw=0.9)
    ax.set_xticks(range(0, MAX + 1, 96))
    ax.set(
        xlim=(0, MAX),
        ylim=(0, 102),
        xlabel="Часы после изменения",
        ylabel="Вероятность первой заявки, %",
        title="100 моделей · только дополнительные ошибки рабочей версии",
    )
    ax.grid(alpha=0.22)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="center right", framealpha=0.95)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return ("\n".join(lines) + "\n").encode(), buf.getvalue()


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run():
    level, power, weights = compute()
    results = {"upper_EV_iid02_iid24_any": level, "power_by_K_and_extra_pct": power, "first_passage": weights}
    md, png = report(level, power)
    files = {"results/exact.json": encode(results), "report/REPORT.md": md, "report/deadline.png": png}
    manifest = {
        "state": "complete",
        "python": platform.python_version(),
        "matplotlib": matplotlib.__version__,
        "artifacts": {k: sha(x) for k, x in files.items()},
        "inputs": {
            p.relative_to(ROOT).as_posix(): sha(p.read_bytes())
            for p in (Path(__file__).resolve(), ROOT / "fleetcal/paired.py")
        },
        "protocol_sha256": sha((HERE / "README.md").read_bytes().split("\n## Итог ·".encode())[0].rstrip()),
    }
    files["results/status.json"] = encode(manifest)
    for k, x in files.items():
        p = HERE / k
        if p.exists():
            if p.read_bytes() != x:
                raise ValueError(f"{k} differs, previous result preserved")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(x)
        print(k, sha(x))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if not args.smoke:
        run()
