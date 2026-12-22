"""Replay E170 with local E03 and E78 inputs. Run from code with the project venv."""

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import river
from river import drift
from scada_inputs import load_scada

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E78 = HERE.parent / "E78-bike-sharing-chronological"
sys.path.insert(0, str(ROOT))
from fleetcal.confirmation import FleetConfirmation

RESULTS, REPORT = HERE / "results", HERE / "report"
SITES = ("Kelmarsh", "Penmanshiel", "Bike")
MODES = ("stepup", "renewal", "spending")
DETECTORS = ("PH", "ADWIN", "DDM")
HISTORY, RANK, BLOCK, START, WIDTH = 256, 231, 1536, 512, 640
DEADLINES = (192, 576)
LEDGER = [
    ("time", "i4"),
    ("address", "i4"),
    ("flag_time", "i4"),
    ("j", "i4"),
    ("epoch", "i4"),
    ("flag_p", "f8"),
    ("p", "f8"),
    ("score", "f8"),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_bike():
    sys.path.insert(0, str(E78))
    import replay as bike

    clock, calendar, target, weather = bike.load()  # includes the UCI ZIP checksum
    work = calendar.workingday.eq(1).to_numpy()
    predictions, train = bike.forecast(clock, target, weather, work)
    if not train.any() or not np.all((clock.year[train] == 2011) & work[train]):
        raise ValueError("Unexpected bike training set")
    test = np.flatnonzero(clock.year == 2012)
    # Perturb the facts and weather from a test day onwards. The forecast for
    # that entire day, including the last hour, must already have been fixed.
    for day in (test[0], test[len(test) // 2], test[-1]):
        # Preserve strides so array reductions use the same summation order.
        y, w = target.copy(order="K"), weather.copy(order="K")
        y[day:] += 1
        w[day:] += 1
        check, _ = bike.forecast(clock, y, w, work)
        np.testing.assert_array_equal(predictions[: day + 1], check[: day + 1])
    grid = (clock[test].to_numpy(dtype="datetime64[h]")[:, None] + np.arange(24)).ravel()
    if len(grid) != 366 * 24 or np.any(np.diff(grid) != np.timedelta64(1, "h")):
        raise ValueError("Unexpected bike time grid")
    deviations = np.abs(predictions[test] - target[test]).reshape(-1, 2)
    idx = np.flatnonzero(np.isfinite(deviations).all(axis=1))
    gaps = np.diff(idx) - 1
    meta = {
        "site": "Bike",
        "files": {bike.FILE.name: {"sha256": bike.SHA}},
        "train_year": 2011,
        "train_days": int(train.sum()),
        "calendar_hours": len(grid),
        "common_hours": len(idx),
        "excluded_hours": len(grid) - len(idx),
        "gap_count": int(np.count_nonzero(gaps)),
        "max_gap_missing_hours": int(gaps.max(initial=0)),
        "internal_missing_hours": int(gaps.sum()),
        "leading_missing_hours": int(idx[0]),
        "trailing_missing_hours": int(len(grid) - 1 - idx[-1]),
    }
    return grid[idx].astype("datetime64[s]"), deviations[idx], list(bike.NAMES), meta


def streams(x):
    windows = np.lib.stride_tricks.sliding_window_view(x[:-1], HISTORY, axis=0)
    radius = np.empty_like(x[HISTORY:])
    for start in range(0, len(windows), 2048):
        part = slice(start, start + 2048)
        radius[part] = np.partition(windows[part], RANK - 1, axis=-1)[..., RANK - 1]
    original = (x[HISTORY:] > radius).astype(np.uint8)
    narrow = (x[HISTORY:] > 0.5 * radius).astype(np.uint8)
    n = len(original)
    active = np.zeros(n, dtype=bool)
    active[: n // BLOCK * BLOCK].reshape(-1, BLOCK)[:, START : START + WIDTH] = True
    variants = {"A": original}
    for case, k in (("B", 1), ("C", x.shape[1])):
        altered = original.copy()
        altered[active, :k] = narrow[active, :k]
        variants[case] = altered
    return variants


def prepare(site):
    times, x, names, meta = load_bike() if site == "Bike" else load_scada(site)
    if np.any(np.diff(times) <= np.timedelta64(0, "s")) or not np.isfinite(x).all():
        raise ValueError("Unordered times or unavailable forecasts")
    n = len(x) - HISTORY
    if n < BLOCK or x.shape != (len(times), len(names)) or len(times) != meta["common_hours"]:
        raise ValueError("Bad panel geometry")
    meta.update(names=names, observations=n, blocks=n // BLOCK, remainder=n % BLOCK)
    return times[HISTORY:], streams(x), meta


def flags(bits, detector):
    factory = {
        "PH": lambda: drift.PageHinkley(mode="up", threshold=8, delta=0.01),
        "ADWIN": drift.ADWIN,
        "DDM": drift.binary.DDM,
    }[detector]
    out = np.zeros_like(bits)
    for i, series in enumerate(bits.T):
        monitor = factory()
        for t, bit in enumerate(series):
            monitor.update(int(bit))
            out[t, i] = monitor.drift_detected
    return out


def replay(bits):
    """Keep raw indicators and one complete confirmation ledger per detector and rule."""
    data = {"bits": bits}
    mean = np.zeros_like(bits)
    mean[63:] = np.lib.stride_tricks.sliding_window_view(bits, 64, axis=0).sum(axis=-1) >= 20
    data["mean"] = mean
    values = bits.tolist()
    for detector in DETECTORS:
        native = flags(bits, detector)
        data[detector] = native
        proposals = native.tolist()
        for mode in MODES:
            monitor = FleetConfirmation(bits.shape[1], mode=mode, alpha=0.05, alternatives=(0.25,))
            accepted = []
            for loss, proposal in zip(values, proposals, strict=True):
                batch = monitor.update(loss, proposal)
                for r in batch.rows:
                    if r.alert:
                        accepted.append(
                            (r.time, r.address, r.flag_time, r.flag_number, r.epoch, r.flag_p, r.p, r.score)
                        )
            if monitor.time != len(bits) or monitor.cumulative_alerts != len(accepted):
                raise AssertionError("Lost a tick or a decision")
            data[f"{detector}_{mode}"] = np.asarray(accepted, dtype=LEDGER)
    return data


def indicators(data):
    """A positive cell holds the 1-based time of the raw candidate for this decision."""
    n, k = data["bits"].shape
    tick = np.arange(1, n + 1)[:, None]
    yield "mean", data["mean"] * tick
    for detector in DETECTORS:
        native = data[detector]
        yield detector, native * tick
        for mode in MODES:
            name = f"{detector}_{mode}"
            out = np.zeros((n, k), dtype=int)
            last, epochs = np.zeros(k, dtype=int), np.ones(k, dtype=int)
            for t, i, s, j, v, fp, p, score in data[name]:
                if not (last[i] < s < t <= n and native[s - 1, i] and v == epochs[i]):
                    raise AssertionError("Noncausal flag or epoch reset")
                if j != native[last[i] : s, i].sum():
                    raise AssertionError("Wrong number of flags in epoch")
                # Direct interval product for the winning flag, independently of the online accumulator.
                hit = int(data["bits"][s:t, i].sum())
                evidence = math.exp(
                    hit * math.log(0.25 / 0.15) + (t - s - hit) * math.log(0.75 / 0.85) - 0.30 * 0.10 / (0.15 * 0.85)
                )
                expected = evidence / (j * (j + 1))
                np.testing.assert_allclose([fp, p, score], [1 / evidence, 1 / expected, expected], rtol=1e-10)
                out[t - 1, i] = s
                last[i], epochs[i] = t, v + 1
            yield name, out


def smoke():
    # Radius ties, exact intervention boundaries and an incomplete final block.
    x = np.ones((HISTORY + 2 * BLOCK + 1200, 2))
    cases = streams(x)
    expected = np.r_[513:1153, 2049:2689]
    np.testing.assert_array_equal(np.flatnonzero(cases["B"][:, 0]) + 1, expected)
    assert not cases["A"].any() and not cases["B"][:, 1].any()
    np.testing.assert_array_equal(cases["C"][:, 1], cases["B"][:, 0])
    ramp = np.vstack((np.arange(HISTORY)[:, None].repeat(2, axis=1), [230, 231]))
    np.testing.assert_array_equal(streams(ramp)["A"], [[0, 1]])
    for count in (0, 1, 2):
        bits = np.zeros((600, 2), dtype=np.uint8)
        bits[100:250, :count] = 1
        bits[400:550, :count] = 1
        decisions = dict(indicators(replay(bits)))
        for name, result in decisions.items():
            assert not result[:, count:].any(), name
        if count:
            assert (decisions["PH_stepup"][:, :count] > 0).sum(axis=0).min() >= 2
    print("Three paths, rank, chronology and intervention boundaries OK", flush=True)


def measure(times, matrix, start, address):
    seq = matrix[start : start + WIDTH, address]
    hits = np.flatnonzero(seq)
    first = int(hits[0]) + 1 if len(hits) else 0
    # Matrix entries are one-based flag times. The intervention starts at start+1.
    fresh = np.flatnonzero(seq > start)
    calendar = int((times[start + first - 1] - times[start]) / np.timedelta64(1, "h")) + 1 if first else 0
    return first, int(fresh[0]) + 1 if len(fresh) else 0, len(hits), calendar


def counts(rows, deadline, key):
    now = np.array([0 < r[key] <= deadline for r in rows])
    baseline = np.array([0 < r[f"base_{key}"] <= deadline for r in rows])
    return {
        f"{key}_{deadline}": int(now.sum()),
        f"base_{key}_{deadline}": int(baseline.sum()),
        f"added_{key}_{deadline}": int((now & ~baseline).sum()),
        f"lost_{key}_{deadline}": int((baseline & ~now).sum()),
    }


def summarize(site, times, names, cases):
    panels = {key: dict(indicators(data)) for key, data in cases.items()}
    starts = np.arange(len(times) // BLOCK) * BLOCK + START
    active = np.zeros(len(times), dtype=bool)
    for start in starts:
        active[start : start + WIDTH] = True
    summary, episodes, workload = [], [], []
    for case, panel in panels.items():
        k = {"A": 0, "B": 1, "C": len(names)}[case]
        for method, matrix in panel.items():
            if not np.array_equal(matrix[:START], panels["A"][method][:START]):
                raise AssertionError("Decisions changed before first intervention")
            row = {"site": site, "case": case, "method": method}
            fired = matrix > 0
            work = dict(
                row,
                total=int(fired.sum()),
                active_target=int(fired[active, :k].sum()),
                active_other=int(fired[active, k:].sum()),
                outside_target=int(fired[~active, :k].sum()),
                outside_other=int(fired[~active, k:].sum()),
            )
            workload.append(work)
            if case == "A":
                continue
            detail = []
            for episode, start in enumerate(starts, 1):
                for i in range(k):
                    delay, fresh, alarms, hours = measure(times, matrix, start, i)
                    reference, base_fresh, base_count, _ = measure(times, panels["A"][method], start, i)
                    raw = measure(times, panel[method.split("_")[0]], start, i)[0]
                    detail.append(
                        dict(
                            row,
                            episode=episode,
                            address=names[i],
                            start_tick=int(start) + 1,
                            start_time=str(times[start]),
                            end_time=str(times[start + WIDTH - 1]),
                            delay=delay,
                            fresh=fresh,
                            calendar_hours=hours,
                            raw=raw,
                            alarms=alarms,
                            base_delay=reference,
                            base_fresh=base_fresh,
                            base_count=base_count,
                        )
                    )
            episodes.extend(detail)
            out = dict(row, targets=len(detail))
            for d in DEADLINES:
                for key in ("delay", "fresh"):
                    out.update(counts(detail, d, key))
            ontime = [r for r in detail if 0 < r["delay"] <= 576]
            misses = [r for r in detail if not 0 < r["delay"] <= 576]
            missed_flags = sum(not 0 < r["raw"] <= 576 for r in misses)
            repeats = sum(max(0, r["alarms"] - 1) for r in detail)
            assert sum(r["alarms"] for r in detail) == work["active_target"]
            out.update(
                raw_576=sum(0 < r["raw"] <= 576 for r in detail),
                miss_no_flag=missed_flags,
                miss_with_flag=len(misses) - missed_flags,
                repeats=repeats,
                median=float(np.median([r["delay"] for r in ontime])) if ontime else None,
                median_hours=float(np.median([r["calendar_hours"] for r in ontime])) if ontime else None,
                capped_576=(sum(r["delay"] for r in ontime) + len(misses) * 576) / len(detail),
            )
            summary.append(out)
    return summary, episodes, workload


def chart(rows):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.9), sharey=True)
    colors = ("#9AA7B7", "#007669")
    for ax, site in zip(axes, SITES, strict=True):
        chosen = [r for r in rows if r["site"] == site and r["case"] == "B" and r["method"].endswith("_stepup")]
        for i, key in enumerate(("base_delay_576", "delay_576")):
            values = [r[key] / r["targets"] for r in chosen]
            pos = np.arange(3) + (i - 0.5) * 0.32
            bars = ax.barh(
                pos,
                values,
                height=0.28,
                color=colors[i],
                label=("A · исходная ширина", "B · сужение у первого адреса")[i],
            )
            ax.bar_label(bars, labels=[f"{r[key]}/{r['targets']}" for r in chosen], fontsize=9, padding=4)
        ax.axvline(0.8, color="#AA5A21", linestyle="--", linewidth=1.1)
        ax.set_yticks(range(3), DETECTORS)
        ax.set_xticks([0, 0.4, 0.8, 1])
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.set_xlim(0, 1.28)
        ax.set_title(site if site != "Bike" else "Прокат", weight="bold", fontsize=11)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=5)
        ax.grid(axis="x", alpha=0.13)
        ax.set_axisbelow(True)
    axes[0].invert_yaxis()
    fig.suptitle("Подтверждения stepup к 576-му наблюдению на первом адресе", weight="bold", fontsize=14)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.22, top=0.78, wspace=0.18)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=170)
    plt.close(fig)
    return buf.getvalue()


def narrative(meta, summary, work):
    selected = [r for r in summary if r["method"] == "PH_stepup"]
    passed = {
        r["site"]: r["delay_576"] >= 0.8 * r["targets"] and r["delay_576"] > r["base_delay_576"]
        for r in selected
        if r["case"] == "B"
    }
    verdict = "Ориентир выполнен" if all(passed.values()) else "Ориентир не выполнен"
    lines = [
        "# E170. Повторные подтверждения при сужении прогнозных интервалов",
        "",
        (
            f"**{verdict}.** Обе цели для PH с правилом stepup в B достигнуты на {sum(passed.values())} из трёх панелей. "
            "Требовалось на каждой панели обнаружить минимум 80% эпизодов к 576-му наблюдению "
            "и получить больше находок, чем в парных окнах исходной истории."
        ),
        "",
        (
            "За один эпизод берём 640 последовательных пригодных прогнозов с уменьшенным вдвое радиусом. "
            "В B меняется только первый адрес, в C меняются все. В A исходный радиус сохраняется. "
            "Сроки считаем с единицы. В таблице A относится к тем же адресам и позициям, что и в строке с вмешательством."
        ),
        "",
        "## Основная проверка PH и stepup",
        "",
        "| Панель | Вариант | Целей | К 192 | К 576 | A к 576 | Добавлено | Потеряно | Новый флаг к 576¹ | Повторы |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in selected:
        lines.append(
            "| {site} | {case} | {targets} | {delay_192} | {delay_576} | {base_delay_576} | "
            "{added_delay_576} | {lost_delay_576} | {fresh_576} | {repeats} |".format(**r)
        )
    lines.extend(
        [
            "",
            (
                "¹ Число целей с подтверждением в срок, у которого флаг возник не раньше начала сужения. "
                "В основном счётчике допускается более ранний флаг. Повторы — все заявки сверх первой за 640 тактов "
                "на том же адресе. Преждевременная заявка не даёт находку и не исключает дальнейших заявок."
            ),
            "",
            "![Доли эпизодов с подтверждением в двух парных траекториях](paired.png)",
            "",
            "Пунктир отмечает 80%. Критерий задан только для PH. Разные фоновые нагрузки ограничивают сопоставимость детекторов.",
            "",
            "## Причины пропусков и сроки в B",
            "",
            "| Панель | Сырой PH к 576 | Пропуск без флага | Флаг без выпуска в срок | Медиана, такты | Медиана, часы | Среднее со штрафом |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )

    def decimal(x):
        return "—" if x is None else f"{x:.1f}".replace(".", ",")

    for r in selected:
        if r["case"] == "B":
            lines.append(
                f"| {r['site']} | {r['raw_576']} | {r['miss_no_flag']} | {r['miss_with_flag']} | "
                f"{decimal(r['median'])} | {decimal(r['median_hours'])} | {decimal(r['capped_576'])} |"
            )
    lines.extend(
        [
            "",
            (
                "Для пропущенных целей проверяем, был ли в этих 576 тактах хотя бы один сырой флаг. "
                "Даже при наличии флага могло не хватить будущих наблюдений или свидетельств для порога. "
                "Медианы относятся к найденным вовремя. Для календарной задержки к разности меток добавлен час. "
                "Средняя задержка охватывает все цели, пропуски и опоздания получают 576 тактов."
            ),
            "",
            "## Нагрузка PH и stepup",
            "",
            "| Панель | Все заявки A | B внутри, первый | B внутри, другие | B вне, первый | B вне, другие | C внутри | C вне |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for site in SITES:
        a, b, c = [r for r in work if r["site"] == site and r["method"] == "PH_stepup"]
        lines.append(
            f"| {site} | {a['total']} | {b['active_target']} | {b['active_other']} | "
            f"{b['outside_target']} | {b['outside_other']} | {c['active_target']} | {c['outside_target']} |"
        )
    lines.extend(
        [
            "",
            (
                "Вне эпизодов учитываются также промежутки до первого эпизода и остаток ряда. "
                "У остальных адресов в B исходные биты не менялись. Правило stepup использует общую историю решений, "
                "поэтому даже на этих адресах число заявок может измениться."
            ),
            "",
            "## Данные и границы вывода",
            "",
            "| Панель | Адреса | Часы календаря | Исключено | Общие часы | Разрывы | Готовые биты на адрес | Эпизоды | Остаток |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for site, m in meta.items():
        lines.append(
            f"| {site} | {len(m['names'])} | {m['calendar_hours']} | {m['excluded_hours']} | "
            f"{m['common_hours']} | {m['gap_count']} | {m['observations']} | {m['blocks']} | {m['remainder']} |"
        )
    lines.extend(
        [
            "",
            (
                "Использованы [E03](../../E03-scada-residuals/README.md), прогноз мощности по прошлому ветру после обучения "
                "в 2019 г., и [E78](../../E78-bike-sharing-chronological/README.md), почасовой спрос по рабочим дням 2011 г. "
                "Первый адрес — Kelmarsh_01, Penmanshiel_11 или casual. Целевые часы ветропарков 2020–2022, "
                "метки номинальной доступности факта в UTC с лагом один час. Для проката оставлены все пригодные часы 2012 г. "
                "в исходной шкале. Фактические задержки доставки неизвестны. Пропуски не заполняются. "
                "Общий отбор по доступности может менять распределение ошибок."
            ),
            "",
            (
                "Для радиуса каждого прогноза нужны 256 предыдущих пригодных абсолютных ошибок. Бит равен единице "
                "при строгом выходе за радиус, заданный 231-й порядковой статистикой. Сужение меняет только радиус "
                "в позициях 513–1152 каждого полного участка в 1536 прогнозов. Факты и точечные прогнозы остаются теми же. "
                "Каждый вариант проигрывается непрерывно. После первого вмешательства возможны различия в памяти. "
                "При повторных решениях только принятая заявка начинает новую адресную эпоху."
            ),
            "",
            (
                "На этих архивах условные вероятности ошибок неизвестны. Фоновая нагрузка не даёт числа ложных заявок. "
                "Сужение проверяет чувствительность к управляемой смене ширины. Связь с естественной деградацией, "
                "неисправностями и пользой переобучения не установлена. Наблюдения зависимы, архивы использовались ранее. "
                "Для проверки риска на известных законах см. [E169](../../E169-repeat-supfdr/README.md)."
            ),
            "",
            "## Проверка и файлы",
            "",
            (
                "Выполнены три искусственных пути, проверены точные границы сужения и равенства, SHA-256 исходных архивов, "
                "порядок часов, лаги SCADA и неизменность прогнозов проката при изменении будущих данных в трёх точках. "
                "Для каждой принятой заявки прямым счётом проверены произведение на выбранном интервале и номер флага в эпохе. "
                "Отклонений от [протокола](../README.md) нет."
            ),
            "",
            (
                "В [сводке](summary.csv) строки B и C сопоставлены с A для каждого метода. Поля delay и fresh с суффиксом "
                "срока содержат числа целей с любым и с новым подтверждённым флагом. В [эпизодах](episodes.csv) "
                "те же имена без суффикса обозначают первый такт в пределах 640, ноль означает отсутствие. "
                "[Нагрузка](workload.csv) разделяет затронутые и прочие адреса внутри и вне назначенных окон. "
                "У A затронутых адресов нет. Правило mean срабатывает на каждом полном окне из 64 битов с долей единиц не менее 0,30. "
                "У сырого правила и среднего флагом считается сам такт срабатывания."
            ),
            "",
            (
                "Архивы NPZ в results содержат исходные биты каждого варианта, матрицы флагов и записи всех подтверждений. "
                "Время от единицы, адрес от нуля. Общие метки времени лежат в файлах часов. "
                "Повтор команды из карточки сверяет SHA-256 без замены прежнего расчёта. Ключ --verify проверяет сохранённые "
                "входы и воспроизводит сводки без повторного запуска детекторов."
            ),
        ]
    )
    return "\n".join(lines) + "\n"


def table(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode()


def encode(x):
    return (json.dumps(x, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Different content on replay: {path.name}")
    else:
        with path.open("xb") as file:
            file.write(data)


def packed(data):
    buf = io.BytesIO()
    np.savez_compressed(buf, **data)
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    RESULTS.mkdir(exist_ok=True)
    REPORT.mkdir(exist_ok=True)
    statusfile = RESULTS / "status.json"
    sources = [Path(__file__).resolve(), HERE / "scada_inputs.py", ROOT / "fleetcal/confirmation.py", E78 / "replay.py"]
    versions = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "river": river.__version__,
    }
    status = {"versions": versions, "source": {p.relative_to(ROOT).as_posix(): digest(p) for p in sources}}
    if args.verify or statusfile.exists():
        saved = json.loads(statusfile.read_bytes())
        for name, value in status.items():
            if value != saved[name]:
                raise ValueError(f"Changed {name}")
        for name, expected in saved["outputs"].items():
            if digest(HERE / name) != expected:
                raise ValueError(f"Hash mismatch: {name}")
    prepared = {site: prepare(site) for site in SITES}
    meta = {site: prepared[site][2] for site in SITES}
    save(RESULTS / "metadata.json", encode(meta))
    for site, (times, _, _) in prepared.items():
        save(RESULTS / f"{site}_times.npz", packed({"times": times}))
    if not args.verify:
        with ProcessPoolExecutor(max_workers=5) as pool:
            jobs = {
                (site, case): pool.submit(replay, bits)
                for site, (_, variants, _) in prepared.items()
                for case, bits in variants.items()
            }
            for (site, case), job in jobs.items():
                save(RESULTS / f"{site}_{case}.npz", packed(job.result()))
                print(site, case, "replayed", flush=True)
    summaries, episodes, workloads = [], [], []
    for site, (times, variants, info) in prepared.items():
        cases = {}
        for case, bits in variants.items():
            with np.load(RESULTS / f"{site}_{case}.npz", allow_pickle=False) as archive:
                cases[case] = dict(archive)
            np.testing.assert_array_equal(bits, cases[case]["bits"])
        summary, detail, workload = summarize(site, times, info["names"], cases)
        summaries.extend(summary)
        episodes.extend(detail)
        workloads.extend(workload)
    for name, rows in (("summary", summaries), ("episodes", episodes), ("workload", workloads)):
        save(REPORT / f"{name}.csv", table(rows))
    save(REPORT / "paired.png", chart(summaries))
    save(REPORT / "REPORT.md", narrative(meta, summaries, workloads).encode())
    status["state"] = "complete"
    status["outputs"] = {
        p.relative_to(HERE).as_posix(): digest(p)
        for folder in (RESULTS, REPORT)
        for p in sorted(folder.iterdir())
        if p.is_file() and p != statusfile
    }
    save(statusfile, encode(status))
    print(f"Verified {len(status['outputs'])} outputs, {len(summaries)} comparisons and {len(episodes)} episode rows.")


if __name__ == "__main__":
    main()
