"""Replay the three frozen RiskMonitor policies on CARE v6 Farm C."""

import argparse
import csv
import hashlib
import importlib
import io
import json
import math
import os
import platform
import runpy
import sys
import tempfile
from pathlib import Path

# The E13 import registers unused legacy Numba kernels with cache=True.
sys.dont_write_bytecode = True
os.environ["NUMBA_DISABLE_JIT"] = "1"

import numpy as np
import pandas as pd
import river
from river.drift import PageHinkley

from fleetcal import RiskMonitor

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
EXPERIMENTS = HERE.parent
E05J = EXPERIMENTS / "E05J-real-score-transfer"
E13 = EXPERIMENTS / "E13-care-field-horizons"
E75 = EXPERIMENTS / "E75-care-measured-forecast-loss"
ARCHIVE = E05J / "input/care-index.tsv"
LABELS = E05J / "input/care/Wind Farm C/event_info.csv"
EFFECTS = E75 / "results/episodes.json"
HOUR = pd.Timedelta(hours=1)
DAY = 24
M = HORIZON = 720
FOLLOWUP = COMMON = 96
STRIDE, FIT, MIN_FIT, MIN_PAIRS = 24, 2160, 1296, 18
ALPHA, DELTA = 0.05, 0.0
ADDRESS = "power_6_avg"
MODES = {"flags": ("flags", 0), "followup96": ("flags", FOLLOWUP), "standalone": ("standalone", 0)}
METHODS = ("raw", "mean", *MODES)
NAMES = {
    "raw": "Page–Hinkley",
    "mean": "Среднее",
    "flags": "На флаге",
    "followup96": "Флаг + 96 фактов",
    "standalone": "Без флага",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True) + "\n").encode()


def csv_bytes(rows, columns=None):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=columns if columns is not None else list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def use_sources():
    # Fail on any attempted filesystem write by the reused source import chain.
    guarded = True

    def audit(event, args):
        if not guarded:
            return
        if event == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            raise RuntimeError(f"Source import tried to write {args[0]}")
        if event in {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "subprocess.Popen", "socket.connect"}:
            raise RuntimeError(f"Source import tried {event}")

    sys.addaudithook(audit)
    try:
        e75 = runpy.run_path(str(E75 / "replay.py"))
        e13 = e75["load_existing"]()
    finally:
        guarded = False
    check(e13["FIT_HOURS"] == FIT and e75["DAY"] == DAY and e75["MINIMUM"] == MIN_PAIRS, "source protocol changed")
    return e13, e75["normal_hours"]


def archive_index():
    prefix = "CARE_To_Compare/Wind Farm C/datasets/"
    with ARCHIVE.open(encoding="utf-8", newline="") as file:
        return {
            int(Path(name).stem): int(crc, 16)
            for name, _, _, crc in csv.reader(file, delimiter="\t")
            if name.startswith(prefix) and name.endswith(".csv")
        }


def reference_hours(errors, clean, other, split):
    start = np.arange(split - DAY, max(FIT, split - 270 * DAY) - 1, -DAY)[::-1]
    days = start[:, None] + np.arange(DAY)
    finite = np.isfinite(errors)
    usable = (clean[days].sum(axis=1) >= MIN_PAIRS) & ~other[days].any(axis=1)
    usable &= finite[days].sum(axis=1) >= MIN_PAIRS
    # Keep both the E75 day pools and the individual hours admissible for E201.
    selected = days[usable].ravel()
    return selected, selected[finite[selected] & clean[selected]]


def prepare(meta, source, statuses, archive_crc, inputs):
    ep = int(meta.event_id)
    projection = E13 / "input" / f"{ep}.csv.gz"
    receipt = projection.with_suffix(".json")
    provenance = json.loads(receipt.read_bytes())
    check(provenance["episode"] == ep and provenance["crc"] == archive_crc[ep], f"{ep}: release CRC")
    expected_columns = [
        "time_stamp",
        "asset_id",
        "id",
        "train_test",
        "status_type_id",
        *source["CHANNELS"],
        *source["EXOGENOUS"],
    ]
    check(provenance["columns"] == expected_columns, f"{ep}: receipt schema")
    for path in (projection, receipt):
        inputs[path.relative_to(CODE).as_posix()] = sha(path)
    check(inputs[projection.relative_to(CODE).as_posix()] == provenance["sha256"], f"{ep}: projection hash")
    frame, split, onset, end = source["load_hourly"](meta)
    start = frame.index[split]
    study = frame.index[split : split + HORIZON]
    info = {
        "episode": ep,
        "asset": int(meta.asset_id),
        "address": ADDRESS,
        "label": meta.event_label,
        "onset": str(onset),
        "event_end": str(end),
        "prediction_start": str(start),
        "prediction_hours": len(frame) - split,
        "study_hours": len(study),
        "study_end": str(study[-1] + HOUR) if len(study) else str(start),
        "fit_pairs": 0,
        "eligible_reference_hours": 0,
        "reference_count": 0,
        "available": False,
        "exclusion": None,
        "scale": None,
        "reference_mean": None,
        "reference_clipped": None,
        "first_reference_close": None,
        "last_reference_close": None,
        "study_facts": None,
        "common_facts": None,
        "study_clipped": None,
    }
    if split < FIT:
        info["exclusion"] = "short_train"
        return info, None, None, None
    residuals, fit_count = source["residuals"](frame, FIT)
    info["fit_pairs"] = fit_count
    if residuals is None:
        info["exclusion"] = "insufficient_fit_pairs"
        return info, None, None, None

    errors = abs(residuals["context"][:, 0])
    train_errors = errors[:FIT]
    scale = max(1e-6, float(np.nanquantile(train_errors, 0.95, method="linear")))
    clean, other = statuses(projection, {"timestamps": frame.index, "split": start})
    days, ref = reference_hours(errors, clean, other, split)
    within = slice(split, split + len(study))
    finite = np.isfinite(errors[within])
    test_loss = pd.Series(np.minimum(1, errors[within][finite] / scale), index=study[finite] + HOUR)
    info.update(
        scale=scale,
        eligible_reference_hours=len(ref),
        study_facts=len(test_loss),
        common_facts=int((test_loss.index <= start + COMMON * HOUR).sum()),
        study_clipped=int((errors[within][finite] > scale).sum()),
    )
    if len(ref) < M or test_loss.empty:
        info["exclusion"] = "insufficient_reference" if len(ref) < M else "no_prediction_facts"
        return info, None, None, None
    ref = ref[-M:]
    ref_loss = pd.Series(np.minimum(1, errors[ref] / scale), index=frame.index[ref] + HOUR)
    check(ref[0] >= FIT and ref[-1] < split and ref_loss.index[-1] <= start < test_loss.index[0], f"{ep}: overlap")
    check(len(ref_loss) == M and ref_loss.index.is_monotonic_increasing, f"{ep}: reference order")
    check(test_loss.index.is_monotonic_increasing and test_loss.index.is_unique, f"{ep}: live order")
    # Future truth and scenario length cannot change any residual before the cut.
    boundary = min(split + COMMON, len(frame))
    prefix, prefix_count = source["residuals"](frame.iloc[:boundary], FIT)
    check(fit_count == prefix_count, f"{ep}: prefix fit count")
    np.testing.assert_array_equal(prefix["context"][:, 0], residuals["context"][:boundary, 0])
    info.update(
        available=True,
        reference_count=M,
        reference_mean=float(ref_loss.mean()),
        reference_clipped=int((errors[ref] > scale).sum()),
        first_reference_close=str(ref_loss.index[0]),
        last_reference_close=str(ref_loss.index[-1]),
    )
    # Keep this evidence separate from detector inputs; inspect only after replay.
    return info, ref_loss, test_loss, (frame.index, errors, train_errors, days)


def run_modes(reference, live, flags=None):
    monitors = {
        name: RiskMonitor(
            {ADDRESS: reference.to_numpy()},
            horizon=HORIZON,
            stride=STRIDE,
            delta=DELTA,
            alpha=ALPHA,
            mode=mode,
            followup=followup,
        )
        for name, (mode, followup) in MODES.items()
    }
    ph = PageHinkley(mode="up", threshold=8, delta=0.01)
    reading_rows = []
    total, first_mean, first_raw = 0.0, False, False
    ref_mean = float(reference.mean())
    for t, (clock, loss) in enumerate(live.items(), 1):
        ph.update(loss)
        flag = bool(ph.drift_detected) if flags is None else t in flags
        total += loss
        mean = total / t
        boundary = math.sqrt(math.log(HORIZON / ALPHA) * (1 / M + 1 / t) / 2)
        mean_hit = mean - ref_mean > boundary
        row = {
            "tick": t,
            "close": str(clock),
            "loss": loss,
            "raw_flag": flag,
            "raw_issued": flag and not first_raw,
            "prefix_mean": mean,
            "mean_boundary": boundary,
            "mean_hit": mean_hit,
            "mean_issued": mean_hit and not first_mean,
        }
        first_mean |= mean_hit
        first_raw |= flag
        for name, monitor in monitors.items():
            result = monitor.update(ADDRESS, loss, flag=flag, tick=t)
            check(result.tick == t and result.flag == flag and result.reference_mean == ref_mean, "input mismatch")
            row.update(
                {
                    f"{name}_p": result.p_value,
                    f"{name}_start": result.start,
                    f"{name}_start_close": str(live.index[result.start - 1]),
                    f"{name}_mean": result.window_mean,
                    f"{name}_last_flag": result.last_flag,
                    f"{name}_eligible": result.eligible,
                    f"{name}_hit": result.eligible and result.p_value <= ALPHA,
                    f"{name}_issued": result.alert,
                }
            )
            if name == "followup96" and result.eligible:
                check(result.start <= result.last_flag <= t <= result.last_flag + FOLLOWUP, "invalid followup interval")
            if name == "flags":
                check(result.eligible == flag, "unexpected flags eligibility")
            if result.alert:
                check(row[f"{name}_hit"], "release outside budget")
        if flag:
            check(len({row[f"{name}_p"] for name in MODES}) == 1, "modes disagree at native flag")
            check(len({row[f"{name}_start"] for name in MODES}) == 1, "witness differs at native flag")
        reading_rows.append(row)
    return reading_rows


def pilot():
    ref = pd.Series(np.full(M, 0.05))
    clock = pd.date_range("2020-01-01", periods=160, freq="h")
    conditions = {
        "flat": (np.full(160, 0.05), {25}),
        "large_with_flag": (np.ones(160), {60}),
        "rise_after_flag": (np.r_[np.full(24, 0.05), np.ones(136)], {23}),
    }
    result = {}
    for name, (values, flags) in conditions.items():
        rows = run_modes(ref, pd.Series(values, index=clock), flags)
        decisions = {mode: next((r["tick"] for r in rows if r[f"{mode}_issued"]), None) for mode in MODES}
        result[name] = decisions
    check(all(t is None for t in result["flat"].values()), "pilot flat")
    large = result["large_with_flag"]
    check(large["flags"] == large["followup96"] == 60 and 1 <= large["standalone"] < 60, "pilot strong loss")
    delayed = result["rise_after_flag"]
    check(
        delayed["flags"] is None and 24 < delayed["standalone"] <= delayed["followup96"] <= 23 + FOLLOWUP,
        "pilot delayed loss",
    )
    return result


def effects_for_episode(info, evidence, prior):
    if not info["available"] or info["label"] != "anomaly":
        return None, None
    times, errors, train_errors, bank = evidence
    onset, end = pd.Timestamp(info["onset"]), pd.Timestamp(info["event_end"])
    deadline = onset + DAY * HOUR
    selected = (times >= onset) & (times + HOUR <= deadline) & np.isfinite(errors)
    check(deadline <= min(pd.Timestamp(info["study_end"]), end) and selected.sum() >= MIN_PAIRS, "effect coverage")
    baseline = float(np.median(np.nanmean(errors[bank.reshape(-1, DAY)], axis=1)))
    spread = float(np.diff(np.nanquantile(train_errors, [0.25, 0.75]))[0])
    actual = float(errors[selected].mean())
    threshold = max(1.5 * baseline, baseline + 0.5 * max(spread, 1e-6))
    np.testing.assert_allclose(
        [baseline, threshold, actual],
        [
            prior["baseline_mae"][0],
            prior["effect_floor"][0],
            prior["effect_mae"][0],
        ],
        atol=1e-12,
        rtol=0,
    )
    target = actual >= threshold
    check(prior["effect_status"] == "measured" and target == prior["targets"][0], "E75 target identity")
    return target, actual


def episode_outcomes(info, rows):
    start, onset, end = map(pd.Timestamp, (info["prediction_start"], info["onset"], info["event_end"]))
    last = pd.Timestamp(info["study_end"])
    check([r["tick"] for r in rows] == list(range(1, len(rows) + 1)), "nonconsecutive observed clock")
    times = [pd.Timestamp(r["close"]) for r in rows]
    info["native_flags"] = sum(r["raw_flag"] for r in rows)
    info["common_native_flags"] = sum(
        r["raw_flag"] for t, r in zip(times, rows, strict=True) if t <= start + COMMON * HOUR
    )
    info["decisions"] = {}
    for method in METHODS:
        first = [t for t, r in zip(times, rows, strict=True) if r[f"{method}_issued"]]
        check(len(first) <= 1, "method spent more than one release")
        begin = first[0] if first else None
        details = {
            "first_close": str(begin) if first else None,
            "first_hour": float((begin - start) / HOUR) if first else None,
            "first_delay": float((begin - onset) / HOUR) if first and info["label"] == "anomaly" else None,
            "by_common_96": bool(first and begin <= start + COMMON * HOUR),
        }
        if info["label"] == "anomaly":
            eligible = "raw_flag" if method == "raw" else f"{method}_hit"
            for duration in (DAY, COMMON):
                deadline = min(onset + duration * HOUR, end, last)
                alternatives = [t for t, r in zip(times, rows, strict=True) if onset < t <= deadline and r[eligible]]
                early = bool(first and begin <= onset)
                details[f"at_{duration}"] = {
                    "complete": deadline == onset + duration * HOUR,
                    "early": early,
                    "timely": bool(first and onset < begin <= deadline),
                    "late": bool(first and begin > deadline),
                    "stolen": early and bool(alternatives),
                    "first_opportunity": str(alternatives[0]) if alternatives else None,
                }
        info["decisions"][method] = details


def rollup(episodes):
    cohorts = {
        "all": episodes,
        "normal": [x for x in episodes if x["label"] == "normal"],
        "anomaly": [x for x in episodes if x["label"] == "anomaly"],
        "power_targets": [x for x in episodes if x["power_target"]],
    }
    output = {}
    for name, members in cohorts.items():
        stats = {"episodes": len(members), "available": sum(x["available"] for x in members)}
        stats["raw_flags"] = sum(x["native_flags"] for x in members)
        stats["raw_flags_common_96"] = sum(x["common_native_flags"] for x in members)
        for method in METHODS:
            outcomes = [x["decisions"][method] for x in members]
            these = {
                "first_total": sum(y["first_close"] is not None for y in outcomes),
                "first_common_96": sum(y["by_common_96"] for y in outcomes),
            }
            if name in ("anomaly", "power_targets"):
                for duration in (DAY, COMMON):
                    evaluated = list(zip(members, outcomes, strict=True))
                    for metric in ("complete", "early", "timely", "late", "stolen"):
                        these[f"{metric}_{duration}"] = sum(y[f"at_{duration}"][metric] for _, y in evaluated)
                    these[f"stolen_ids_{duration}"] = [
                        x["episode"] for x, y in evaluated if y[f"at_{duration}"]["stolen"]
                    ]
                    delays = [y["first_delay"] for _, y in evaluated if y[f"at_{duration}"]["timely"]]
                    these[f"median_timely_hours_{duration}"] = float(np.median(delays)) if delays else None
                these["no_first"] = sum(y["first_close"] is None for y in outcomes)
            stats[method] = these
        output[name] = stats
    return output


def calculate():
    import matplotlib

    matplotlib.use("Agg")
    # Initialize the plotting cache inside our own temporary directory.
    importlib.import_module("matplotlib.pyplot")
    source, statuses = use_sources()
    episodes, trace, refs, evidence = [], [], [], {}
    inputs = {
        p.relative_to(CODE).as_posix(): sha(p)
        for p in (
            ARCHIVE,
            LABELS,
            EFFECTS,
            E13 / "prepare.py",
            E13 / "run.py",
            E75 / "replay.py",
            E05J / "replay.py",
            E05J / "care_inputs.py",
            CODE / "fleetcal/risk.py",
        )
    }
    index = source["event_index"]()
    archive_crc = archive_index()
    check(set(index["event_id"]) == set(archive_crc), "Farm C IDs do not match the release")
    for meta in index.itertuples(index=False):
        info, reference, live, effect = prepare(meta, source, statuses, archive_crc, inputs)
        identity = {key: info[key] for key in ("episode", "asset", "address")}
        rows = []
        if info["available"]:
            rows = run_modes(reference, live)
            prefix = live.loc[live.index <= pd.Timestamp(info["prediction_start"]) + COMMON * HOUR]
            check(run_modes(reference, prefix) == rows[: len(prefix)], f"{info['episode']}: noncausal prefix")
            refs.extend({**identity, "close": str(t), "loss": loss} for t, loss in reference.items())
            trace.extend({**identity, **row} for row in rows)
        episode_outcomes(info, rows)
        evidence[info["episode"]] = effect
        episodes.append(info)
    prior = {row["episode"]: row for row in json.loads(EFFECTS.read_bytes())}
    for info in episodes:
        ep = info["episode"]
        check(prior[ep]["label"] == info["label"] and prior[ep]["asset"] == info["asset"], "E75 episode identity")
        info["power_target"], info["effect_mae_unclipped"] = effects_for_episode(info, evidence[ep], prior[ep])
    check(sum(x["power_target"] is True for x in episodes) == 8, "unexpected registered power-target cohort")
    flags = [row for row in trace if row["raw_flag"]]
    stats = rollup(episodes)
    artifacts = {
        "results/episodes.json": json_bytes(episodes),
        "results/summary.json": json_bytes(stats),
        "results/reference.csv": csv_bytes(refs),
        "results/trace.csv": csv_bytes(trace),
        "results/flags.csv": csv_bytes(flags, list(trace[0])),
        "results/pilot.json": json_bytes(pilot()),
        "report/REPORT.md": report(stats, episodes, flags).encode(),
        "report/timeline.png": draw(stats, episodes),
    }
    status = {
        "state": "complete",
        "config": {"m": M, "horizon": HORIZON, "stride": STRIDE, "delta": DELTA, "alpha": ALPHA},
        "inputs_sha256": inputs,
        "script_sha256": sha(Path(__file__)),
        "results_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in artifacts.items()},
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "river": river.__version__,
            "matplotlib": matplotlib.__version__,
        },
    }
    artifacts["results/status.json"] = json_bytes(status)
    return artifacts, stats


def report(stats, episodes, flags):
    normal, anomaly, target = (stats[key] for key in ("normal", "anomaly", "power_targets"))
    excluded = ", ".join(
        f"{e['episode']} ({e['exclusion']}, {e['fit_pairs']} пар)" for e in episodes if not e["available"]
    )
    coverage = [e["study_facts"] for e in episodes if e["available"]]
    ref_clipped = sum(e["reference_clipped"] for e in episodes if e["available"])
    test_clipped = sum(e["study_clipped"] for e in episodes if e["available"])
    eligible = stats["all"]["available"]
    cap = [e for e in episodes if e["available"] and e["study_hours"] == HORIZON]
    target_ids = {e["episode"] for e in episodes if e["power_target"]}
    lines = [
        "# E201. Риск в момент флага на CARE C",
        "",
        f"Прогнано {eligible}/58 эпизодов. На исключённых эпизодах решение недоступно: {excluded or 'нет'}.",
        f"Доступно {min(coverage)}–{max(coverage)} часовых фактов на эпизод за горизонт до 720 календарных часов.",
        (
            f"Полный календарный горизонт доступен у {len(cap)} эпизодов, "
            f"из них {sum(e['label'] == 'normal' for e in cap)} normal."
        ),
        f"Отсечка потери сработала в {ref_clipped}/{M * eligible} часах опоры и {test_clipped}/{sum(coverage)} часах проверки.",
        "",
        (
            f"Число сырых флагов в первые 96 часов в группах normal и anomaly составило "
            f"{normal['raw_flags_common_96']} и {anomaly['raw_flags_common_96']}, за весь доступный горизонт "
            f"{normal['raw_flags']} и {anomaly['raw_flags']}."
        ),
        "",
        "| Режим | Normal, первые 96 ч | Anomaly, первые 96 ч | Normal, весь период | Anomaly, весь период |",
        "|---|---:|---:|---:|---:|",
    ]
    for method in METHODS:
        a, b = normal[method], anomaly[method]
        lines.append(
            f"| {NAMES[method]} | {a['first_common_96']}/31 | {b['first_common_96']}/27 | "
            f"{a['first_total']}/31 | {b['first_total']}/27 |"
        )
    for duration in (DAY, COMMON):
        lines.extend(
            [
                "",
                f"## Срок {duration} ч от начала события",
                "",
                (
                    f"Полностью покрыты календарём и границами события {anomaly['flags'][f'complete_{duration}']}/27 "
                    f"инцидентов и {target['flags'][f'complete_{duration}']}/8 целей мощности."
                ),
                "Своевременность оценивается до ближайшей из границ срока, метки и доступной записи.",
                "",
                (
                    "| Режим | В срок, все инциденты | В срок, цели E75 | Рано / поздно / без выпуска, цели | "
                    "Рано заняли решение, все / цели | Медиана среди своевременных целей, ч |"
                ),
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        for method in METHODS:
            a, b = anomaly[method], target[method]
            delay = b[f"median_timely_hours_{duration}"]
            lines.append(
                f"| {NAMES[method]} | {a[f'timely_{duration}']}/27 | {b[f'timely_{duration}']}/8 | "
                f"{b[f'early_{duration}']} / {b[f'late_{duration}']} / {b['no_first']} | "
                f"{a[f'stolen_{duration}']} / {b[f'stolen_{duration}']} | "
                f"{f'{delay:.1f}' if delay is not None else '—'} |"
            )
    found = target["flags"]["timely_24"]
    lines.extend(
        [
            "",
            "## Итог",
            "",
            f"Основной режим дал первое решение в срок на {found}/8 заранее заданных целях мощности. "
            + (
                "Архив содержит пример своевременного подтверждения на флаге."
                if found
                else "Своевременное подтверждение на флаге в этой группе не продемонстрировано."
            ),
            (
                "Занятое ранним выпуском решение учитывается только при наличии допустимого позднейшего такта "
                "в целевом окне, даже если API уже выпустил единственную заявку."
            ),
            (
                "Таблицы описывают наблюдаемые заявки. Метки CARE и подкласс E75 не определяют условный риск, "
                "а неполные наблюдения и повторяющиеся активы ограничивают область вывода."
            ),
            (
                "Сутки опоры отбирались по уже известным историческим статусам, а в prediction "
                "режим работал по совместной доступности измерений без фильтра по статусу. "
                "Полученные средние относятся к выбранным наблюдаемым часам и ограниченной потере, "
                "тогда как цели E75 определены по необрезанной MAE."
            ),
            "",
            (
                "Календарные оси сохраняют разрывы. Номера тактов, окна RiskMonitor и ожидание followup "
                "считаются по наблюдаемым фактам. Историю нормальных эпизодов после 720 часов не экстраполируем."
            ),
            "",
        ]
    )
    if found:
        selected = {
            e["episode"]: e
            for e in episodes
            if e["episode"] in target_ids and e["decisions"]["flags"]["at_24"]["timely"]
        }
        lines.extend(["## Подтверждение на флаге", ""])
        for flag in flags:
            ep = flag["episode"]
            if ep not in selected or not flag["flags_issued"]:
                continue
            observed = selected[ep]
            lines.append(
                f"В эпизоде {ep} (актив {flag['asset']}) решение на флаге принято "
                f"в {flag['close']}, через {observed['decisions']['flags']['first_delay']:g} ч от начала "
                f"по журналу. p = {flag['flags_p']:.6g}, средняя ограниченная потеря на отрезке "
                f"{flag['flags_mean']:.4f}, в опоре {observed['reference_mean']:.4f}. "
                f"Интервал от {flag['flags_start_close']} до {flag['close']}, "
                f"наблюдения {flag['flags_start']}–{flag['tick']}. "
                "Начало и конец интервала относятся ко времени доступности фактов."
            )
        lines.append("")
    lines.extend(
        [
            "![Первый выпуск режимов относительно начала события](timeline.png)",
            "",
            (
                "Для поиска конкретного флага используйте [flags.csv](../results/flags.csv), для полного пути "
                "[trace.csv](../results/trace.csv), для опоры [reference.csv](../results/reference.csv) и для "
                "сопоставления с физическим событием [episodes.json](../results/episodes.json). Столбец "
                "`<режим>_start_close` — время доступности первого факта выбранного отрезка, `close` — последнего, "
                "`<режим>_p` — текущее p на этом отрезке."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def draw(stats, episodes):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(11, 10), layout="constrained")
    FigureCanvasAgg(fig)
    counts, timeline = fig.subplots(2, 1, gridspec_kw={"height_ratios": [1, 4]})
    positions = np.arange(len(METHODS))
    groups = [
        ("normal", "Normal · 31", "#38758b"),
        ("anomaly", "Anomaly · 27", "#b2523c"),
        ("power_targets", "Цели мощности · 8", "#725692"),
    ]
    for i, (name, label, color) in enumerate(groups):
        values = [stats[name][method]["first_common_96"] for method in METHODS]
        bars = counts.bar(positions + (i - 1) * 0.24, values, width=0.24, label=label, color=color)
        counts.bar_label(bars, padding=2, fontsize=8)
    counts.set_xticks(positions, [NAMES[m] for m in METHODS])
    counts.set_ylabel("Эпизоды")
    counts.set_title("Первые выпуски за общие 96 календарных часов", loc="left")
    counts.set_ylim(0, max(5, counts.get_ylim()[1] * 1.28))
    counts.legend(ncol=3, loc="upper left", frameon=False, fontsize=9)

    anomaly = [e for e in episodes if e["label"] == "anomaly"]
    timeline.axvspan(0, 24, color="#e5eee8", zorder=0)
    timeline.axvline(0, color="#69776b", linewidth=1)
    colors = ("#6b6b6b", "#9d682e", "#206c50", "#6357a0", "#2475a6")
    for i, (method, color) in enumerate(zip(METHODS, colors, strict=True)):
        points = [(e["decisions"][method]["first_delay"], j + (i - 2) * 0.13) for j, e in enumerate(anomaly)]
        x = [v for v, _ in points if v is not None and -72 <= v <= 96]
        y = [j for v, j in points if v is not None and -72 <= v <= 96]
        timeline.scatter(x, y, s=14, color=color, label=NAMES[method], zorder=3)
    timeline.set_yticks(range(len(anomaly)), [f"{e['episode']}{' *' if e['power_target'] else ''}" for e in anomaly])
    timeline.set_ylim(len(anomaly) - 0.2, -0.8)
    timeline.set_xlim(-73, 97)
    timeline.set_xticks([-72, -48, -24, 0, 24, 48, 72, 96])
    timeline.set_ylabel("ID события (* цель мощности E75)")
    timeline.set_xlabel("Календарные часы от отмеченного начала")
    timeline.set_title("Время первого решения в окне от −72 до +96 ч", loc="left")
    timeline.grid(axis="y", alpha=0.2, linewidth=0.6)
    timeline.legend(ncol=5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.07), fontsize=9)
    out = io.BytesIO()
    fig.savefig(out, dpi=145)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group(required=True)
    for option in ("smoke", "run", "verify"):
        operation.add_argument(f"--{option}", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        print(json_bytes(pilot()).decode(), end="")
        return
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".mpl-") as mpl_cache:
        os.environ["MPLCONFIGDIR"] = mpl_cache
        artifacts, stats = calculate()
    for name, data in artifacts.items():
        path = HERE / name
        if args.verify:
            check(path.read_bytes() == data, f"reproduction mismatch: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print(
        f"E201 {'verified' if args.verify else 'complete'}: {len(artifacts)} files, {stats['all']['available']}/58 usable"
    )
    print(json.dumps(stats["power_targets"], ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
