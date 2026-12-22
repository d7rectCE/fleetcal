"""Rebuild all descriptive estimates from immutable blocks. No new simulation."""

import csv
import hashlib
import json
import math
from itertools import product

import numpy as np
from paths import HERE, LABELS
from policy import METRICS, MODES, policies, schedule
from run import lock
from scipy.stats import beta

R = HERE / "results" / "api"
O = HERE / "report"
N = 40000
RAD = math.sqrt(math.log(8 / 0.05) / (2 * N))


def cp(h, n):
    h = int(h)
    return (
        0.0 if h == 0 else float(beta.ppf(0.025, h, n - h + 1)),
        1.0 if h == n else float(beta.ppf(0.975, h + 1, n - h)),
    )


def eb(x, span):
    t = math.log(80.0)
    a = x.mean()
    w = math.sqrt(2 * x.var(ddof=1) * t / len(x)) + 7 * span * t / (3 * (len(x) - 1))
    return max(0.0, a - w), min(span, a + w)


def dump(name, rows):
    with (O / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def details():
    audit = []
    refits = []
    for c in range(2):
        for role in range(3):
            fits = np.load(R / f"f-{c}-{role}.npy", mmap_mode="r")
            assert fits.shape == (500000, 2, 2)
            for task in range(2):
                for theta in (0, 1):
                    refits.append(
                        {
                            "seed": c,
                            "law": role,
                            "task": task,
                            "theta": theta,
                            "mistakes": int((fits[:, task, theta] != theta).sum()),
                            "n": len(fits),
                        }
                    )
        for reg in (0, 2, 3, 4):
            tb = np.load(R / f"t-{c}-{reg}.npy", mmap_mode="r")
            with np.load(R / f"audit-{c}-{reg}.npz") as f:
                mass, count = f["mass"], f["counts"]
            for j, name in enumerate(LABELS):
                tail = tb[:, :, j, :].copy()
                a, width = tail[:, 0, 0], tail[:, 0, 1]
                changed = tail[:, 1, :]
                if reg == 0:
                    assert np.all((width > 0) | (a == 1))
                if reg != 0:
                    assert not width.any()
                n = len(a)
                for pos, k in enumerate([10, 100]):
                    q = 0.05 / k
                    levels, _cap = schedule(k)
                    slopes = levels[:, 0]
                    if reg == 0:
                        probability = np.clip((q - a) / np.where(width > 0, width, 1.0), 0.0, 1.0).mean()
                        assert abs(probability - min(q, mass[j])) < 1.0e-12
                        lo = hi = probability
                        no_hit = np.minimum(slopes, mass[j])
                        hits = None
                    else:
                        hits = int((a <= q).sum())
                        assert hits == count[pos, j]
                        probability = hits / n
                        lo, hi = cp(hits, n)
                        no_hit = np.searchsorted(np.sort(a), slopes, side="right") / n
                    # Exact probability of at least one false decision on the full null
                    # up to the first alert all statuses are correct and no fit was requested.
                    any_error = 1 - float(np.prod(1 - no_hit))
                    beyond = float((changed.sum(1) == 0).mean())
                    audit.append(
                        {
                            "seed": c,
                            "mode": MODES[reg],
                            "K": k,
                            "rule": name,
                            "mass": mass[j],
                            "q": q,
                            "hits": hits,
                            "n": n,
                            "prob_q": probability,
                            "lo": lo,
                            "hi": hi,
                            "upper_conditional_EVt": k * probability,
                            "upper_direct_EVt": k * hi,
                            "first_risk": any_error,
                            "p_zero_changed": beyond,
                        }
                    )
    dump("audit", audit)
    dump("fit", refits)
    return audit


def aggregate():
    audit = details()
    rows = []
    pairs = []
    months = []
    for c, k, shock, mode in product(range(2), (10, 100), range(2), range(8)):
        methods = policies(mode)
        mats = []
        m = np.zeros((len(methods), 24), np.int64)
        for b in range(80):
            with np.load(R / f"p-{c}-{k}-{shock}-{mode}-{b:03d}.npz") as f:
                mats.append(f["vals"])
                m += f["monthly"]
        vals = np.concatenate(mats)
        assert vals.shape == (N, len(methods), len(METRICS))
        assert np.isfinite(vals).all()
        assert np.allclose(m.sum(1), vals[:, :, 3].sum(0) * 24)
        assert np.allclose(
            vals[:, :, 9], 5 * vals[:, :, 3] * 24 / k + vals[:, :, 15] + 720 * vals[:, :, 13] + 30 * vals[:, :, 10]
        )
        assert (vals[:, :, 2] >= vals[:, :, 1]).all()
        assert (vals[:, :, 6] >= vals[:, :, 5]).all()
        assert np.allclose(vals[:, :, 8], vals[:, :, 7] + (1 - vals[:, :, 6]) * 540 * shock)
        if mode in (3, 6):
            assert not vals[:, :, 10].any()
        if mode == 7:
            assert np.all(vals[:, :, 10] == 8)
        for h, j in enumerate(methods):
            key = {"seed": c, "K": k, "shock": shock, "mode": MODES[mode], "rule": LABELS[j]}
            x = vals[:, h]
            stats = dict(zip(METRICS, x.mean(0), strict=True))
            stats["wait_cond"] = stats["wait"] / stats["found"] if stats["found"] else None
            stats["peak_v"] = m[h].max() / N
            for el in ("sup", "fdr", "v", "timely", "found", "restricted", "cost"):
                bound = {"v": k, "restricted": 540, "cost": 2280}.get(el, 1)
                stats[el + "_lo"], stats[el + "_hi"] = eb(x[:, METRICS.index(el)], bound)
            stats["any_lo"], stats["any_hi"] = cp(x[:, 0].sum(), N)
            checks = mode == 0 and k == 100 and j in [0, 1] and shock == 1
            stats["primary_lo"] = max(stats["timely"] - RAD, 0) if checks else None
            stats["primary_hi"] = min(stats["timely"] + RAD, 1) if checks else None
            stats["exact_first"] = None
            if mode <= 4 and not shock:
                source = 0 if mode == 1 else mode
                aa = next(
                    d
                    for d in audit
                    if d["seed"] == c and d["K"] == k and d["mode"] == MODES[source] and d["rule"] == LABELS[j]
                )
                pr = aa["first_risk"] if mode != 1 else 1 - (1 - min(0.05 / (24 * k), aa["mass"])) ** (24 * k)
                stats["exact_first"] = pr
                assert abs(stats["any"] - pr) < 6 * math.sqrt(pr * (1 - pr) / N) + 6 / N
            rows.append({**key, **stats})
            months.append({**key, **{f"V{i + 1}": int(v) for i, v in enumerate(m[h])}})
            if mode <= 4 and shock and j not in (4, 8):
                idx = methods.index(4 if j < 7 else 8)
                for col in ("timely", "found", "restricted", "v", "sup", "cost", "loss"):
                    delta = x[:, METRICS.index(col)] - vals[:, idx, METRICS.index(col)]
                    pairs.append(
                        {
                            **key,
                            "reference": LABELS[methods[idx]],
                            "metric": col,
                            "difference": delta.mean(),
                            "se": delta.std(ddof=1) / math.sqrt(N),
                        }
                    )
    dump("panels", rows)
    dump("monthly", months)
    dump("paired", pairs)
    return rows, audit


def report(rows, audit):
    def get(c, k, shock, mode, j):
        return next(v for v in rows if (v["seed"], v["K"], v["shock"], v["mode"], v["rule"]) == (c, k, shock, mode, j))

    lines = [
        "# От флага к действию за 24 периода",
        "",
        "Две независимые когорты по 40 000 историй на условие. Все результаты по историям условны на перечисленных распределениях. Формулы, цены и сроки заданы до прогона в [протоколе](../README.md).",
        "",
        "## Первичная проверка",
        "",
        "|Правило|Когорта|Исходный флаг на A|В срок|Нижняя граница|Верхняя граница|",
        "|---|---:|---:|---:|---:|---:|",
    ]
    outcomes = []
    for rule in ("ADWIN", "PH"):
        accepts = []
        excludes = []
        for c in range(2):
            a = next(
                x for x in audit if x["rule"] == rule and x["mode"] == "exact" and x["K"] == 100 and x["seed"] == c
            )
            x = get(c, 100, 1, "exact", rule)
            accepts.append(x["primary_lo"] >= 0.8 and a["mass"] >= 0.0005)
            excludes.append(x["primary_hi"] < 0.8 or a["mass"] < 0.0005)
            lines.append(
                f"|{rule}|{c + 1}|{a['mass']:.6f}|{x['timely']:.6f}|{x['primary_lo']:.6f}|{x['primary_hi']:.6f}|"
            )
        outcomes.append(1 if all(accepts) else (-1 if any(excludes) else 0))
    verdict = {-1: "опровергнута", 0: "не определена", 1: "подтверждена"}[max(outcomes)]
    lines += [
        "",
        f"Гипотеза {verdict}. Одновременный радиус Хёффдинга {RAD:.6f}. Компонента риска опирается на точный закон A. Уровень до потолка q при совпадениях получается равномерным дроблением интервала массы. В отсутствие флага заявки нет. Исследуется конкретный выбор статистики и порогов River.",
        "",
        "![Доля своевременных решений](timely.svg)",
        "",
        "## Полный цикл",
        "",
        "Ранжирование по известному конечному закону, кроме явно отмеченных режимов. Доли в единицах, задержки в днях, стоимость на адрес. V — среднее за 24 периода. В столбце «Хотя бы одна» нет внешнего сдвига, остальные столбцы относятся к скачку. У календаря нет сигнального обнаружения. Исправление по календарю учитывается через стоимость и длительность ошибки.",
        "",
    ]
    for k, c in product([10, 100], [0, 1]):
        lines += [
            f"### K={k}, когорта {c + 1}",
            "",
            "|Правило|Хотя бы одна|V|FDR|SupFDR|В срок|К концу|Среди найденных|С пропусками|Цена|",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for mode in ("exact", "none", "calendar"):
            for j in policies(MODES.index(mode)):
                name = LABELS[j]
                u = get(c, k, 0, mode, name)
                v = get(c, k, 1, mode, name)
                lab = (mode + " " + name) if mode != "exact" else name
                w = "—" if v["wait_cond"] is None else f"{v['wait_cond']:.2f}"
                lines.append(
                    f"|{lab}|{u['any']:.5f}|{v['v']:.5f}|{v['fdr']:.5f}|{v['sup']:.5f}|{v['timely']:.5f}|{v['found']:.5f}|{w}|{v['restricted']:.2f}|{v['cost']:.2f}|"
                )
        lines += [""]
    lines += [
        "## Изменение условий",
        "",
        "Срез для ста моделей. Приведены вероятность хотя бы одной ошибки за план при отсутствии внешнего сдвига и доля обнаружений на первом закрытии при скачке. В каждой ячейке сначала риск, затем доля обнаружений. При разных рисках сопоставление описательное.",
        "",
        "|Баллы|Когорта|Равные доли на A|Новый архив B|199 периодов|Изменение нормы|Прямой флаг|",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for j, c in product(range(9), [0, 1]):
        lab = LABELS[j]
        vals = []
        for mode in ("flat", "hold", "short", "stress", "raw"):
            if j in policies(MODES.index(mode)):
                vals.append(f"{get(c, 100, 0, mode, lab)['any']:.5f} / {get(c, 100, 1, mode, lab)['timely']:.5f}")
            else:
                vals.append("—")
        lines.append(f"|{lab}|{c + 1}|" + "|".join(vals) + "|")
    lines += [
        "",
        "## Область вывода",
        "",
        "У условно правильного параметра новая инновация не зависит от истории. На известном законе вероятность p≤x равна min(x, масса флагов) для x<1. Для остальных баллов масса равна единице. Условия двух бюджетов выполняются. В смеси пороги зависят от предыдущих решений. Контролируемым сравнением при одинаковом пороге служат равные доли на A. События сдвига стоят первыми в очереди. Ждать другой мощности при другой позиции допустимо.",
        "",
        "ADWIN и DDM упорядочены по часу первого флага. PH использует внутренний балл только в моменты флага. Непрерывная информация для ADWIN и DDM не предполагалась. Нулевое значение p за пределами всех атомов A для изменённого пути допустимо только в точном эталоне. Оно невозможно для исправного пути положительной массы. Объём опоры синтетический.",
        "",
        "Правильность параметра проверяется заново перед каждой заявкой. Даже без внешних изменений ложное вмешательство может испортить модель. До первой заявки эта оговорка не меняет риск. Своевременной считается первая заявка после сдвига при правильной модели перед ним, в том числе после прежней ложной заявки без повреждения модели. Задержка среди найденных — отношение сумм. Пропуски получают 540 дней в ограниченном среднем. Срок и чувствительность относятся к обнаружению, отдельно хранится реальная длительность неверной модели.",
        "",
        "[Сводка и интервалы](panels.csv) · [Прямой аудит](audit.csv) · [Ложные по месяцам](monthly.csv) · [Парные разности](paired.csv) · [Ошибки переоценки](fit.csv). В CSV seed 0 и 1 соответствуют когортам 1 и 2. Месячные счётчики делятся на 40 000. Флаги без коррекции, бездействие и календарь не имеют заявленной гарантии. Номера режимов и показатели описаны в [справке](../README.md).",
    ]
    with (O / "signed.csv").open(encoding="utf-8-sig") as src:
        signed = list(csv.DictReader(src))
    with (O / "warm.csv").open(encoding="utf-8-sig") as src:
        warm = list(csv.DictReader(src))
    assert len(signed) == 40 and len(warm) == 8
    lines += [
        "",
        "## Дополнительные контрольные расчёты",
        "",
        "После первичной проверки добавлен модуль среднего знакового остатка. Сравнение описательное. На ста адресах этот простой балл оказался достаточен для заданного постоянного смещения. Данных о преимуществе нескольких масштабов над этим ориентиром нет. Общая стоимость определяется в условных единицах. Перенос означает применение ранга из A на независимом B.",
        "",
        "|Когорта|Закон|В срок, %|SupFDR|Среднее V|Ожидание с пропусками, сут.|Цена|",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in signed:
        if row["K"] == "100" and row["shock"] == "1":
            lines.append(
                f"|{int(row['seed']) + 1}|{row['mode']}|{float(row['timely']) * 100:.4f}|{float(row['sup']):.6f}|{float(row['v']):.6f}|{float(row['restricted']):.3f}|{float(row['cost']):.3f}|"
            )
    lines += [
        "",
        "DDM проверен с заменой начального префикса при неизменных данных. В обоих наборах первый префикс даёт более ранний флаг на каждом инвертированном пути, чем на любом штатном пути того же конечного закона. При втором префиксе уже на первом часу среди штатных путей часто встречается флаг. Нельзя обобщать разницу на случайный префикс.",
        "",
        "|Пути|Префикс|Штатных с флагом из 500 000|Первый возможный час по выборке|Число совпадений в этот час|",
        "|---|---|---:|---:|---:|",
    ]
    for row in warm:
        if row["flip"] == "0":
            lines.append(
                f"|{int(row['path_cohort']) + 1}|{int(row['prefix']) + 1}|{row['flags']}|{row['first_hour']}|{row['earliest_count']}|"
            )
    lines += [
        "",
        "[Среднее знаковых остатков](signed.csv) · [DDM при замене префикса](warm.csv)",
        "",
        "Сопоставление на обычном ранге по B и при смене фона требует фактических уровней из audit.csv. На A использована точная вероятность при случайном дроблении связок. Сравнение сильной альтернативы с точным конечным законом допускает выход за всю его опору. Доли таких путей записаны в p_zero_changed. Перенос на B проверяет одновременно и смену опоры, и переход к консервативному рангу.",
    ]
    (O / "REPORT.md").write_text("\n".join(lines) + "\n", "utf8")
    print("Primary hypothesis:", verdict)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="730" height="416" viewBox="0 0 730 416"><rect width="100%" height="100%" fill="white"/><g font-family="Arial" fill="#222" font-size="14">',
        '<text x="12" y="24" font-weight="bold">Первая заявка за 30 суток после сдвига, % · 100 моделей</text>',
    ]
    for i in [0, 20, 40, 60, 80, 100]:
        x = 106 + 4.4 * i
        svg.append(f'<path d="M{x} 55v322" stroke="#ddd"/><text x="{x}" y="48" text-anchor="middle">{i}</text>')
    svg.append('<text x="579" y="48">Серии 1 и 2</text>')
    for i, lab in enumerate(LABELS):
        y = 75 + i * 34 + (14 if i >= 7 else 0)
        vals = [100 * get(c, 100, 1, "exact", lab)["timely"] for c in range(2)]
        svg.append(
            f'<text x="12" y="{y + 5}">{lab}</text><text x="575" y="{y + 5}">{vals[0]:.2f} / {vals[1]:.2f}</text>'
        )
        for c, val in enumerate(vals):
            color = ("#175573", "#899da7")[c]
            svg.append(f'<rect x="106" y="{y - 10 + c * 11}" width="{val * 4.4}" height="9" fill="{color}"/>')
    svg.append(
        '<path d="M10 296H708" stroke="#aaa"/><text x="12" y="403">Ниже черты — классификация. Порядок серий сверху вниз. Известный закон.</text></g></svg>'
    )
    (O / "timely.svg").write_text("\n".join(svg), "utf8")


if __name__ == "__main__":
    O.mkdir(exist_ok=True)
    assert lock() == json.loads((R / "inputs.json").read_text())
    assert json.loads((R / "status.json").read_text())["state"] == "complete"
    paths = sorted(R.glob("*.npz"))
    assert len(paths) == 1200 + 5120 + 8 + 2
    checksum = "".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n" for p in paths)
    manifest = O / "api-blocks.sha256"
    if manifest.exists():
        assert manifest.read_text() == checksum
    else:
        manifest.write_text(checksum, "utf8")
    extra = sorted((R / "controls").glob("*.npz"))
    assert len(extra) == 440
    chk = "".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n" for p in extra)
    control = O / "controls.sha256"
    if control.exists():
        assert control.read_text() == chk
    else:
        control.write_text(chk, "utf8")
    rows, audit = aggregate()
    report(rows, audit)
    print("Verified", len(paths), "archives", len(rows), "series", len(audit), "audit rows")
