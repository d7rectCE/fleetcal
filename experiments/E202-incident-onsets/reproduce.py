"""Simulate and verify E202 using two separate binary-risk clocks."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import math
import platform
import sys
import time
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
from fleetcal.incidents import IncidentMonitor
from fleetcal.risk import RiskMonitor, _log_bound, _stakes

E200 = HERE.parent / "E200-immediate-risk" / "reproduce.py"
spec = importlib.util.spec_from_file_location("e200_for_e202", E200)
e200 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = e200
spec.loader.exec_module(e200)
ph_flags = e200.ph_flags

H = 720
M0 = 480
STEP = 24
CHANGE = 145
K = 100
Q = 0.05 / K
TAIL = 0.05 / (2 * (3 + 3 * 2))
SEEDS = (202016, 202116)
CASES = ("iid", "stationary", "duration", "strong")
SAMPLE_SIZES = (40_000, 40_000, 40_000, 4_000)
MODES = (("flags", 0), ("flags", 96), ("standalone", 0))
METHODS = ("PH+0", "PH+96", "standalone", "PH", "scan E200", "mean")
COLUMNS = (*METHODS, "PH+0 onset end", "PH+96 onset end", "standalone onset end", "reference opportunities")
SMOKE_CASES = (0, 2, 3)
RESULTS = HERE / "results"
REPORT = HERE / "report"


def boundary_table(m, level):
    a, b = _stakes(m, H)
    bounds = _log_bound(m, np.arange(1, H + 1), a, b, 0.0)
    cutoff = math.log((1 + (H - 1) // STEP) * len(a) * len(b) / level)
    # E200 allocates H+1 rows. Only the first m+1 sums are reachable here.
    return e200.boundaries(np.log1p(-a), np.log1p(b), bounds, cutoff)[: m + 1]


@njit
def generate(uniforms, scenario):
    bits = np.empty(uniforms.shape, np.uint8)
    for i in range(len(uniforms)):
        previous = 0
        for t in range(2 * H):
            probability = 0.15
            if scenario == 1 and t > 0:
                probability = 0.915 if previous else 0.015
            elif t >= H + CHANGE - 1:
                if scenario == 2 and previous:
                    probability = 49 / 60
                elif scenario == 3:
                    probability = 0.45
            previous = int(uniforms[i, t] < probability)
            bits[i, t] = previous
    return bits


@njit
def crosses(sums, tick, stop, cut):
    for start in range(0, stop, STEP):
        if sums[tick] - sums[start] >= cut[tick - start]:
            return True
    return False


@njit
def first_releases(paths, rare, risk, onsets):
    output = np.zeros((len(paths), 10), dtype=np.int16)
    sums = np.zeros(H + 1, dtype=np.int32)
    onset_sums = np.zeros(H + 1, dtype=np.int32)
    for i in range(len(paths)):
        path = paths[i]
        ref_size = 0
        ref_onset_sum = 0
        for t in range(1, H):
            if path[t - 1] == 0:
                ref_size += 1
                if ref_size <= M0:
                    ref_onset_sum += path[t]
        output[i, 9] = ref_size
        ref_sum = path[:H].sum()
        flags = ph_flags(path[H:])
        last_flag = 0
        last_onset = 0
        onset_clock = 0
        onset_crosses = False
        for t in range(1, H + 1):
            bit = path[H + t - 1]
            sums[t] = sums[t - 1] + bit
            if flags[t - 1]:
                last_flag = t
                if output[i, 3] == 0:
                    output[i, 3] = t
            if output[i, 4] == 0 and crosses(sums, t, t, rare[ref_sum]):
                output[i, 4] = t
            if output[i, 5] == 0:
                difference = sums[t] / t - ref_sum / H
                if difference >= math.sqrt(0.5 * (1 / H + 1 / t) * math.log(H / Q)):
                    output[i, 5] = t
            if ref_size < M0:
                continue
            if path[H + t - 2] == 0:
                onset_clock += 1
                onset_sums[onset_clock] = onset_sums[onset_clock - 1] + bit
                onset_crosses = crosses(onset_sums, onset_clock, onset_clock, onsets[ref_onset_sum])
                last_onset = t
            if not onset_crosses:
                continue
            active = last_flag > 0 and t - last_flag <= 96
            wants_flag = t == last_flag and output[i, 0] == 0
            wants_followup = active and output[i, 1] == 0
            wants_all = output[i, 2] == 0
            if (wants_flag or wants_all) and crosses(sums, t, t, risk[ref_sum]):
                if wants_flag:
                    output[i, 0] = t
                    output[i, 6] = last_onset
                if wants_all:
                    output[i, 2] = t
                    output[i, 8] = last_onset
            if wants_followup and crosses(sums, t, last_flag, risk[ref_sum]):
                output[i, 1] = t
                output[i, 7] = last_onset
    return output


def draw(seed, scenario, size):
    rng = np.random.default_rng(np.random.SeedSequence([seed, scenario]))
    for offset in range(0, size, 1000):
        yield generate(rng.random((min(1000, size - offset), 2 * H)), scenario)


def check_generator():
    u = np.full((1, 2 * H), 0.3)
    assert not generate(u, 0).any()
    expected = np.arange(2 * H) >= H + CHANGE - 1
    np.testing.assert_array_equal(generate(u, 3)[0], expected)
    assert not generate(u, 2).any()
    u[0, H + CHANGE - 2] = 0.14
    assert generate(u, 2)[0, H + CHANGE - 3 : H + CHANGE + 1].tolist() == [0, 1, 1, 1]
    u[0, H + CHANGE] = 49 / 60
    assert generate(u, 2)[0, H + CHANGE - 2 : H + CHANGE + 1].tolist() == [1, 1, 0]
    u[:] = 0.5
    assert not generate(u, 1).any()
    u[0, 0] = 0.14
    assert generate(u, 1).all()
    u[0, 1:4] = [0.915, 0.015, 0.014]
    assert generate(u, 1)[0, :5].tolist() == [1, 0, 0, 1, 1]


def check_path(path, table, expected, custom_flags=None):
    rare, risk, onsets = table
    reference, live = path[:H], path[H:]
    eligible_reference = reference[1:][reference[:-1] == 0]
    onset_reference = eligible_reference[:M0]
    supported = len(onset_reference) == M0
    assert expected[9] == len(eligible_reference)
    eligible_live = path[H - 1 : -1] == 0
    onset_ticks = np.flatnonzero(eligible_live) + 1
    sums = np.r_[0, np.cumsum(live)]
    onset_sums = np.r_[0, np.cumsum(live[eligible_live])]
    risk_count = int(reference.sum())
    onset_count = int(onset_reference.sum())

    detector = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    flags = []
    for bit in live:
        detector.update(int(bit))
        flags.append(detector.drift_detected)
    np.testing.assert_array_equal(flags, ph_flags(live))
    if custom_flags is not None:
        flags = custom_flags
    old = RiskMonitor({"x": reference}, mode="standalone", alpha=Q)
    first_old = 0
    for t, bit in enumerate(live, 1):
        row = old.update("x", bit, tick=t)
        assert crosses(sums, t, t, rare[risk_count]) == (row.p_value <= Q)
        if row.alert:
            first_old = t
    assert first_old == expected[4]

    for j, (mode, delay) in enumerate(MODES):
        obj = IncidentMonitor({"x": reference}, onset_count=M0, mode=mode, followup=delay, alpha=Q)
        second = RiskMonitor({"x": onset_reference}, mode="standalone") if supported else None
        held_p = 1.0
        held_end = None
        held_start = None
        clock = 0
        last = 0
        first = 0
        onset_end = 0
        for t, (bit, flag) in enumerate(zip(live, flags, strict=True), 1):
            row = obj.update("x", bit, tick=t, flag=bool(flag))
            if flag:
                last = t
            active = last > 0 and t - last <= delay
            stop = last if mode == "flags" and active else t
            allowed = mode == "standalone" or active
            if second is not None and eligible_live[t - 1]:
                clock += 1
                reading = second.update("x", bit, tick=clock)
                held_p = reading.p_value
                held_start = onset_ticks[reading.start - 1]
                held_end = t
            assert row.ready == supported
            assert row.eligible == (supported and clock > 0 and allowed)
            assert row.onset_p == held_p
            assert row.onset_start == held_start and row.onset_end == held_end
            assert row.p_value == min(1.0, 2 * max(row.risk_p, held_p))
            first_crosses = crosses(sums, t, stop, risk[risk_count])
            second_crosses = supported and clock > 0 and crosses(onset_sums, clock, clock, onsets[onset_count])
            assert first_crosses == (row.risk_p <= Q / 2)
            assert second_crosses == (row.onset_p <= Q / 2)
            assert row.alert == (row.eligible and first_crosses and second_crosses and first == 0)
            if row.alert:
                first, onset_end = t, held_end
        if custom_flags is None:
            assert (first, onset_end) == (expected[j], expected[6 + j])


def checked_block(paths, table):
    output = first_releases(paths, *table)
    issued = output[:, :3] > 0
    assert not np.any(issued[:, 0] & ~issued[:, 1])
    assert not np.any(issued[:, 1] & ~issued[:, 2])
    assert not issued[output[:, 9] < M0].any()
    assert np.all(output[:, 6:9] <= output[:, :3])
    assert np.array_equal(output[:, 6:9] > 0, issued)
    return output


def summarize(output, strong):
    result = {"n": len(output), "insufficient_ref": int((output[:, 9] < M0).sum()), "methods": {}}
    for j, name in enumerate(METHODS):
        ticks = output[:, j]
        row = {"issued": int((ticks > 0).sum())}
        if strong:
            row["early"] = int(((ticks > 0) & (ticks < CHANGE)).sum())
            changed_onset = output[:, 6 + j] >= CHANGE if j < len(MODES) else True
            for h in (192, 576):
                timely = (CHANGE <= ticks) & (ticks < CHANGE + h)
                row[f"calendar{h}"] = int(timely.sum())
                row[f"by{h}"] = int((timely & changed_onset).sum())
        result["methods"][name] = row
    return result


def interval(k, n):
    return (
        0.0 if k == 0 else float(beta.ppf(TAIL, k, n - k + 1)),
        1.0 if k == n else float(beta.isf(TAIL, k + 1, n - k)),
    )


def save(path, data, verify):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"{path.relative_to(HERE)} differs from stored result")
        return
    if verify:
        raise FileNotFoundError(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def save_json(path, obj, verify):
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    save(path, data.encode("utf-8"), verify)


def save_array(path, arr, verify):
    blob = io.BytesIO()
    np.save(blob, arr, allow_pickle=False)
    save(path, blob.getvalue(), verify)


def digest(path, protocol_only=False):
    data = path.read_bytes()
    if path.suffix in (".md", ".py"):
        data = data.replace(b"\r\n", b"\n")
    if protocol_only:
        data = data.split("\n## Итог".encode(), 1)[0].rstrip()
    return hashlib.sha256(data).hexdigest()


def source_hashes():
    protocol = HERE / "README.md"
    sources = (protocol, HERE / "reproduce.py", E200, ROOT / "fleetcal/risk.py", ROOT / "fleetcal/incidents.py")
    return {p.relative_to(ROOT).as_posix(): digest(p, protocol_only=p == protocol) for p in sources}


def pilot(table, verify):
    check_generator()
    started = time.perf_counter()
    counts = {}
    for z in SMOKE_CASES:
        paths = next(draw(SEEDS[0], z, 6))
        output = checked_block(paths, table)
        for path, row in zip(paths, output, strict=True):
            check_path(path, table, row)
        counts[CASES[z]] = summarize(output, z == 3)
    # Deterministic paths exercise an empty onset reference and both sides of the boundary transition.
    paths = np.zeros((3, 2 * H), np.uint8)
    paths[0, :H] = 1
    paths[2, H - 1] = 1
    paths[:, H:] = np.resize([1, 1, 0], H)
    output = checked_block(paths, table)
    flags = np.isin(np.arange(1, H + 1), [200, 360])
    for path, row in zip(paths, output, strict=True):
        check_path(path, table, row)
        check_path(path, table, row, custom_flags=flags)
    assert output[0, 9] == 0 and not output[0, :3].any()
    assert (output[1:, 2] > 0).all()
    save_json(
        RESULTS / "pilot.json",
        {"seed": SEEDS[0], "scenarios": counts, "deterministic_paths": 3, "incident_api_ticks_checked": 3 * 24 * H},
        verify,
    )
    print(
        f"Pilot: {len(SMOKE_CASES)} scenarios, 18 sampled and 3 constructed paths, {time.perf_counter() - started:.1f} s"
    )


def report(summary, verify):
    lines = [
        "# E202. Подтверждение новых серий бинарных ошибок",
        "",
        "[Протокол и команды](../README.md) · [Числа](../results/summary.json) · [Манифест](../results/status.json)",
        "",
        "## Контроль ложного двойного утверждения",
        "",
        (
            "В каждой строке локальная доля рассчитана по 40 000 независимым парам опоры и проверки. Верхняя граница "
            "по всем тактам умножена на 100 и применяется к обоим допускам PH, поскольку они могут только исключить "
            "пересечения. Зависимость адресов не моделировалась. Отказы по опоре входят в знаменатель."
        ),
        "",
        "| Сид | Нуль | Недостаточно опоры | PH+0 | PH+96 | Standalone | Верхняя E[V] |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    level_bounds = []
    for seed, scenarios in summary.items():
        for case in CASES[:3]:
            row = scenarios[case]
            counts = [row["methods"][method]["issued"] for method in METHODS[:3]]
            lo, hi = interval(counts[-1], row["n"])
            level_bounds.append((lo, hi))
            lines.append(
                f"| {seed} | {case} | {row['insufficient_ref']} | {counts[0]} | {counts[1]} | {counts[2]} | {K * hi:.5f} |"
            )
    lines.extend(
        [
            "",
            "## Обнаружение сильного роста",
            "",
            (
                "В каждой серии 4000 путей. Преждевременная заявка блокирует успех. Требуем изменённый подходящий такт "
                "в интервале начала серий. В строках приведены нижняя и верхняя односторонние границы с хвостом "
                "0,05/18 для каждого направления. Последний календарный час двух сроков равен 336 и 720."
            ),
            "",
            "| Сид | Режим | Недостаточно опоры | Рано | К 192 | Границы, % | К 576 | Границы, % |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    bounds = {}
    for method in METHODS[:3]:
        bounds[method] = {192: [], 576: []}
        for seed, scenarios in summary.items():
            strong = scenarios["strong"]
            row = strong["methods"][method]
            parts = []
            for h in (192, 576):
                k = row[f"by{h}"]
                lo, hi = interval(k, strong["n"])
                bounds[method][h].append((lo, hi))
                parts.append(f"{k} | {100 * lo:.2f}–{100 * hi:.2f}")
            lines.append(f"| {seed} | {method} | {strong['insufficient_ref']} | {row['early']} | {' | '.join(parts)} |")

    level_passed = all(hi <= Q for _, hi in level_bounds)
    level_refuted = any(lo > Q for lo, _ in level_bounds)
    verdicts = {}
    for method, by_horizon in bounds.items():
        verdicts[method] = {}
        for h, limits in by_horizon.items():
            if level_passed and all(lo >= 0.80 for lo, _ in limits):
                verdict = "подтверждена"
            elif any(hi < 0.80 for _, hi in limits) or (method == "standalone" and level_refuted):
                verdict = "опровергнута"
            else:
                verdict = "не определена"
            verdicts[method][h] = verdict

    lines += ["", "| Режим | Гипотеза к 192 ч | Гипотеза к 576 ч |", "|---|---|---|"]
    for method, by_horizon in verdicts.items():
        lines.append(f"| {method} | {by_horizon[192]} | {by_horizon[576]} |")
    passed = [method for method, decisions in verdicts.items() if set(decisions.values()) == {"подтверждена"}]
    if passed:
        conclusion = "Критерии уровня и обоих сроков одновременно выполнены для " + ", ".join(passed) + "."
    else:
        conclusion = "Совместная приёмка по уровню и двум срокам не пройдена ни одним режимом."
    lines += [
        "",
        conclusion,
        "",
        "![Оценка бюджета и обнаружения по двум сериям](outcomes.png)",
        "",
        "## Сравнение на тех же путях",
        "",
        (
            "Столбцы iid, stationary и duration дают первые заявки. Для E200 в stationary и duration это частота заявок "
            "о его собственном утверждении, которое может быть верно при неизменной вероятности начала. PH не задаёт "
            "нулевую гипотезу. Последние столбцы показывают календарные попадания независимо от второго интервала. "
            "Фактические уровни и гипотезы различаются, поэтому в таблице сравнивается наблюдаемая нагрузка и "
            "своевременность при заданных правилах."
        ),
        "",
        "| Сид | Правило | iid /40000 | stationary /40000 | duration /40000 | strong к 192 /4000 | strong к 576 /4000 |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for seed, scenarios in summary.items():
        for method in METHODS:
            counts = [str(scenarios[case]["methods"][method]["issued"]) for case in CASES[:3]]
            power = scenarios["strong"]["methods"][method]
            lines.append(
                f"| {seed} | {method} | {' | '.join(counts)} | {power['calendar192']} | {power['calendar576']} |"
            )
    plot(summary, verify)
    lines += [
        "",
        "## Воспроизведение и область вывода",
        "",
        (
            "Пилот по трём сценариям и контрольные пути проверены по тактам через River, RiskMonitor и IncidentMonitor. "
            "В полных блоках использованы эквивалентные таблицы границ. Манифест фиксирует версии, входы, оба сида, "
            "порядок столбцов, SHA-256 всех выходов и протокольной части README. Ноль в столбце времени обозначает "
            "отсутствие заявки. Столбцы окончания второго интервала даны в календарной шкале. `--verify` пересчитывает "
            "оба сида, сравнивает байты и проверяет хеши, включая рисунок. Манифест в собственный хеш не входит."
        ),
        "",
        (
            "Проверяем риск промаха при предыдущем нуле на бинарных потерях. Для отдельных данных нужны внешняя "
            "проверка закона и причинный журнал потерь. Отсеивание роста только длительности серий ожидаемо по "
            "постановке и имеет цену, если длительные инциденты важны сами по себе. Итог относится к совместной "
            "случайности опоры и потока, без заявления риска условно на конкретной опоре или факте флага."
        ),
        "",
        "Отклонений от протокола нет.",
    ]
    save(REPORT / "REPORT.md", ("\n".join(lines) + "\n").encode("utf-8"), verify)
    return verdicts


def plot(summary, verify):
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    ax = axes[0]
    for i, (seed, scenarios) in enumerate(summary.items()):
        upper = [K * interval(scenarios[c]["methods"]["standalone"]["issued"], scenarios[c]["n"])[1] for c in CASES[:3]]
        ax.scatter(np.arange(3) + 0.12 * (2 * i - 1), upper, label=str(seed), marker=("o", "s")[i])
    ax.axhline(0.05, color="#984528", linestyle="--", linewidth=1)
    ax.set_xticks(np.arange(3), ["iid", "Стационарный", "Только длительность"])
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Верхняя граница E[V] за 720 ч")
    ax.set_title("Три нуля двойного утверждения", loc="left")
    ax.legend(frameon=False)
    ax = axes[1]
    for i, h in enumerate((192, 576)):
        for j, scenarios in enumerate(summary.values()):
            strong = scenarios["strong"]
            lower = [100 * interval(strong["methods"][method][f"by{h}"], strong["n"])[0] for method in METHODS[:3]]
            ax.scatter(
                lower,
                np.arange(3) + 0.13 * (2 * i - 1),
                color=("#236290", "#398052")[i],
                marker=("o", "s")[j],
                label=f"{h} ч" if j == 0 else None,
                zorder=3,
            )
    ax.axvline(80, color="#984528", linestyle="--", linewidth=1)
    ax.set_yticks(np.arange(3), METHODS[:3])
    ax.set_xlim(-2, 102)
    ax.invert_yaxis()
    ax.set_xlabel("Нижняя граница обнаружения, %")
    ax.set_title("Устойчивый рост с 15% до 45%", loc="left")
    ax.legend(loc="lower right", frameon=False)
    for ax in axes:
        ax.spines[["right", "top"]].set_visible(False)
    blob = io.BytesIO()
    fig.savefig(blob, format="png", dpi=165)
    plt.close(fig)
    save(REPORT / "outcomes.png", blob.getvalue(), verify)


def run(smoke, verify):
    started = time.perf_counter()
    inputs = source_hashes()
    manifest_path = RESULTS / "status.json"
    if verify:
        prior = json.loads(manifest_path.read_bytes())
        if prior["inputs"] != inputs:
            raise ValueError("source SHA-256 differs from the completed run")
        for name, previous in prior["artifacts"].items():
            if digest(HERE / name) != previous:
                raise ValueError(f"artifact SHA-256 differs: {name}")
    table = (boundary_table(H, Q), boundary_table(H, Q / 2), boundary_table(M0, Q / 2))
    pilot(table, verify)
    if smoke:
        return

    summary = {}
    artifacts = [RESULTS / "pilot.json"]
    for seed in SEEDS:
        summary[str(seed)] = {}
        for z, case in enumerate(CASES):
            before = time.perf_counter()
            pieces = []
            for paths in draw(seed, z, SAMPLE_SIZES[z]):
                output = checked_block(paths, table)
                if not pieces:
                    check_path(paths[0], table, output[0])
                pieces.append(output)
            values = np.concatenate(pieces)
            row = summarize(values, case == "strong")
            summary[str(seed)][case] = row
            data_file = RESULTS / f"{seed}-{case}.npy"
            save_array(data_file, values, verify)
            artifacts.append(data_file)
            issued = [row["methods"][method]["issued"] for method in METHODS[:3]]
            print(
                f"{seed} {case}: n={row['n']} insufficient={row['insufficient_ref']} issued={issued} "
                f"elapsed={time.perf_counter() - before:.2f} s",
                flush=True,
            )
    summary_path = RESULTS / "summary.json"
    save_json(summary_path, summary, verify)
    verdicts = report(summary, verify)
    artifacts.extend((summary_path, REPORT / "REPORT.md", REPORT / "outcomes.png"))
    if source_hashes() != inputs:
        raise RuntimeError("sources changed during the run")
    save_json(
        manifest_path,
        {
            "state": "complete",
            "columns": COLUMNS,
            "no_release": 0,
            "seeds": SEEDS,
            "samples_per_seed": dict(zip(CASES, SAMPLE_SIZES, strict=True)),
            "alpha_per_address": Q,
            "inputs": inputs,
            "artifacts": {p.relative_to(HERE).as_posix(): digest(p) for p in artifacts},
            "versions": {
                "python": platform.python_version(),
                **{module.__name__: module.__version__ for module in (np, numba, river, scipy, matplotlib)},
            },
            "verdicts": verdicts,
        },
        verify,
    )
    print(f"{'Verified' if verify else 'Complete'} in {time.perf_counter() - started:.1f} s: {verdicts}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    exclusive = parser.add_mutually_exclusive_group()
    exclusive.add_argument("--smoke", action="store_true", help="run the three-scenario pilot only")
    exclusive.add_argument("--verify", action="store_true", help="reproduce and compare all stored outputs")
    options = parser.parse_args()
    run(options.smoke, options.verify)
