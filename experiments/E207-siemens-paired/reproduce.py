"""Reproduce the local, non-commercial Siemens AOI paired-monitor replay."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import tempfile
from dataclasses import dataclass, field
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

sys.dont_write_bytecode = True

import numpy as np
from river.drift import PageHinkley
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.special import expit

from fleetcal import paired, risk

ROOT = Path(__file__).resolve().parent
DEFAULT_ARCHIVE = ROOT.parents[2] / "tmp/production-holdout/siemens-aoi-99jzmh9658-v1.zip"
SOURCE = "https://data.mendeley.com/datasets/99jzmh9658/1"
ARTICLE = "https://doi.org/10.1016/j.dib.2024.110110"
ARCHIVE_SHA = "da43c707e3783e4767fd614855960338b0e417c9fe35139918eb6f80515cf6ee"
DATA_SHA = "53e8568743216d556856ed69b388f6750fbfa0b8c59ad31f970515ac9eb10e62"
PROTOCOL_SHA = "86063ddcb160c30f0121553122f3d97b4de60bd8999253b448510f522ec5eb07"
PROTOCOL_END = b"<!-- end-protocol -->\n"
ADDRESSES = ("0", "1", "2", "3", "4")
FEATURES = ("meta_feat1", "meta_feat2", "meta_feat3", "meta_feat4")
HORIZON, ONSET, STRIDE = 720, 145, 24
DEADLINES = (96, 192, 576)
ALPHA = 0.05
QUOTA = ALPHA / len(ADDRESSES)
POLICIES = {"flag": ("flags", 0), "followup": ("flags", 96), "standalone": ("standalone", 0)}
POLICY_NAMES = {"flag": "PH на флаге", "followup": "PH+96", "standalone": "Самостоятельно"}
SCENARIO_NAMES = {
    "identity": "Совпадающие версии",
    "flip_025": "Вмешательство r=0,25",
    "flip_060": "Вмешательство r=0,60",
    "reduced": "Сокращённая модель",
}


@dataclass
class Group:
    timestamp: str
    predictors: list[tuple[str, ...]] = field(default_factory=list)
    labels: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class Logistic:
    columns: dict[tuple[int, str], int]
    feature_count: int
    coefficients: np.ndarray

    def predict(self, rows: list[tuple[str, ...]]) -> np.ndarray:
        design = encode(rows, self.columns, self.feature_count)
        return expit(self.coefficients[0] + design @ self.coefficients[1:])


@dataclass(frozen=True)
class Predictions:
    probability: np.ndarray
    labels: np.ndarray
    sizes: np.ndarray

    def loss(self, inversion: float = 0.0) -> np.ndarray:
        starts = np.r_[0, self.sizes.cumsum()[:-1]]
        probability = self.probability.copy()
        if inversion:
            live = probability[starts[ONSET - 1] :]
            live[:] = (1 - inversion) * live + inversion * (1 - live)
        return np.add.reduceat((probability - self.labels) ** 2, starts) / self.sizes


@dataclass(frozen=True)
class FirstRelease:
    tick: int
    start: int
    last_flag: int | None


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def protocol_hash() -> str:
    body = (ROOT / "README.md").read_bytes()
    before, found, _ = body.partition(PROTOCOL_END)
    digest = hashlib.sha256(before + found).hexdigest()
    if not found or digest != PROTOCOL_SHA:
        raise ValueError("the protocol section differs from the pre-label digest")
    return digest


def load(archive: Path) -> dict[str, dict[str, list[Group]]]:
    if sha256_file(archive) != ARCHIVE_SHA:
        raise ValueError("the source ZIP differs from the predeclared v1 archive")
    data: dict[str, dict[str, list[Group]]] = {
        role: {address: [] for address in ADDRESSES} for role in ("train", "reference", "test")
    }
    with ZipFile(archive) as source:
        (member,) = [name for name in source.namelist() if Path(name).name == "dataset.csv"]
        with source.open(member) as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != DATA_SHA:
                raise ValueError("dataset.csv does not match the repository SHA-256")
        with io.TextIOWrapper(source.open(member), encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream)
            header = next(rows)
            indices = [header.index(name) for name in ("timestamp", "inspection_type", "class", *FEATURES)]
            timestamp_index, address_index, label_index, *feature_indices = indices
            previous = ""
            for row in rows:
                timestamp = row[timestamp_index]
                if not timestamp or timestamp < previous:
                    raise ValueError("missing timestamp or source is not monotone")
                previous = timestamp
                day = timestamp[:10]
                if day < "1970-07-26":
                    role = "train"
                elif "1970-08-01" <= day < "1970-09-01":
                    role = "reference"
                elif "1970-09-01" <= day < "1970-10-01":
                    role = "test"
                else:
                    continue
                groups = data[role][row[address_index]]
                if groups and groups[-1].timestamp == timestamp:
                    group = groups[-1]
                elif role == "train" or len(groups) < HORIZON:
                    group = Group(timestamp)
                    groups.append(group)
                else:
                    continue
                label = float(row[label_index])
                if label not in (0, 1):
                    raise ValueError("missing or nonbinary class on a selected group")
                group.labels.append(int(label))
                group.predictors.append(tuple(row[index] for index in feature_indices))
    for address in ADDRESSES:
        train, reference, test = (data[role][address] for role in data)
        if not train or len(reference) != HORIZON or len(test) != HORIZON:
            raise ValueError(f"incomplete split for address {address}")
        if not train[-1].timestamp < reference[0].timestamp < reference[-1].timestamp < test[0].timestamp:
            raise ValueError(f"split overlap or ordering problem for address {address}")
    return data


def encode(rows: list[tuple[str, ...]], columns: dict[tuple[int, str], int], n: int) -> csr_matrix:
    row_indices = []
    column_indices = []
    for i, row in enumerate(rows):
        for key in enumerate(row[:n]):
            column = columns.get(key)
            if column is not None:
                row_indices.append(i)
                column_indices.append(column)
    return csr_matrix((np.ones(len(row_indices)), (row_indices, column_indices)), shape=(len(rows), len(columns)))


def flatten(groups: list[Group]) -> tuple[list[tuple[str, ...]], np.ndarray]:
    rows = [row for group in groups for row in group.predictors]
    labels = np.array([label for group in groups for label in group.labels], dtype=float)
    return rows, labels


def fit(groups: list[Group], n: int) -> Logistic:
    rows, labels = flatten(groups)
    values = sorted({key for row in rows for key in enumerate(row[:n])})
    columns = {key: i for i, key in enumerate(values)}
    design = encode(rows, columns, n)

    def objective(coefficients: np.ndarray) -> tuple[float, np.ndarray]:
        intercept, weights = coefficients[0], coefficients[1:]
        score = intercept + design @ weights
        residual = expit(score) - labels
        penalty = 0.5 * (weights @ weights)
        prior = np.logaddexp(0, intercept) + np.logaddexp(0, -intercept)
        total = (np.logaddexp(0, score) - labels * score).sum() + penalty + prior
        gradient = np.r_[residual.sum() + 2 * expit(intercept) - 1, design.T @ residual + weights]
        return float(total), gradient

    result = minimize(
        objective,
        np.zeros(len(columns) + 1),
        method="L-BFGS-B",
        jac=True,
        options={"maxiter": 2000, "ftol": 1e-12, "gtol": 1e-7},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"logistic fit did not converge: {result.message}")
    return Logistic(columns, n, result.x)


def predict(model: Logistic, groups: list[Group]) -> Predictions:
    rows, labels = flatten(groups)
    return Predictions(model.predict(rows), labels, np.array([len(group.labels) for group in groups]))


def mean_test_first(values: np.ndarray, reference: np.ndarray | None = None) -> int | None:
    count = np.arange(1, HORIZON + 1)
    difference = values.cumsum() / count
    if reference is None:
        widths = 4 / count
    else:
        difference -= reference.mean()
        widths = 1 / count + 1 / len(reference)
    critical = np.sqrt(np.log(HORIZON / QUOTA) * widths / 2)
    hits = np.flatnonzero(difference >= critical)
    return int(hits[0]) + 1 if hits.size else None


def replay(
    schedule: list[tuple[str, str, int]],
    references: dict[str, np.ndarray],
    current: dict[str, np.ndarray],
    control: dict[str, np.ndarray],
) -> dict[str, dict]:
    monitors = {
        policy: (
            paired.PairedMonitor(ADDRESSES, horizon=HORIZON, stride=STRIDE, alpha=ALPHA, mode=m, followup=f),
            risk.RiskMonitor(references, horizon=HORIZON, stride=STRIDE, alpha=ALPHA, mode=m, followup=f),
        )
        for policy, (m, f) in POLICIES.items()
    }
    detectors = {address: PageHinkley(mode="up", threshold=8, delta=0.01) for address in ADDRESSES}
    flags = {address: [] for address in ADDRESSES}
    releases: dict[str, dict[str, dict[str, FirstRelease | None]]] = {
        policy: {address: {"paired": None, "risk": None} for address in ADDRESSES} for policy in POLICIES
    }
    for _, address, index in schedule:
        tick = index + 1
        live, base = float(current[address][index]), float(control[address][index])
        detector = detectors[address]
        detector.update(live)
        flag = bool(detector.drift_detected)
        if flag:
            flags[address].append(tick)
        for policy, (pair_monitor, risk_monitor) in monitors.items():
            paired_reading = pair_monitor.update(address, live, base, flag=flag, tick=tick)
            risk_reading = risk_monitor.update(address, live, flag=flag, tick=tick)
            for name, reading in (("paired", paired_reading), ("risk", risk_reading)):
                if reading.alert:
                    if releases[policy][address][name] is not None:
                        raise RuntimeError("an address released twice under one policy")
                    releases[policy][address][name] = FirstRelease(tick, reading.start, reading.last_flag)

    by_address = {}
    for address in ADDRESSES:
        difference = current[address] - control[address]
        by_address[address] = {
            "brier": {
                "reference": float(references[address].mean()),
                "current": float(current[address].mean()),
                "control": float(control[address].mean()),
                "difference": float(difference.mean()),
                "mean_absolute_difference": float(np.abs(difference).mean()),
                "positive_groups": int((difference > 0).sum()),
                "negative_groups": int((difference < 0).sum()),
                "before_145": float(difference[: ONSET - 1].mean()),
                "after_145": float(difference[ONSET - 1 :].mean()),
                "from_145_through_deadline": {
                    str(d): float(difference[ONSET - 1 : ONSET - 1 + d].mean()) for d in DEADLINES
                },
            },
            "native_ph": {"flags": len(flags[address]), "first": min(flags[address], default=None)},
            "mean_prefix_paired": mean_test_first(difference),
            "mean_prefix_risk": mean_test_first(current[address], references[address]),
            "policies": {policy: releases[policy][address] for policy in POLICIES},
        }
    return by_address


def release_record(release: FirstRelease | None) -> dict | None:
    if release is None:
        return None
    return {"tick": release.tick, "start": release.start, "last_flag": release.last_flag}


def delay(tick: int | None, deadline: int) -> int | None:
    if tick is not None and ONSET <= tick < ONSET + deadline:
        return tick - ONSET + 1
    return None


def deadline_metrics(pairs: list[tuple[int | None, int | None]], deadline: int) -> dict:
    matches = [(delay(p, deadline), delay(r, deadline)) for p, r in pairs]
    both = sum(p is not None and r is not None for p, r in matches)
    paired_only = sum(p is not None and r is None for p, r in matches)
    risk_only = sum(p is None and r is not None for p, r in matches)
    metrics = {
        "both": both,
        "paired_only": paired_only,
        "risk_only": risk_only,
        "neither": len(matches) - both - paired_only - risk_only,
    }
    for j, name in enumerate(("paired", "risk")):
        hits = [entry[j] for entry in matches if entry[j] is not None]
        penalties = [entry[j] if entry[j] is not None else deadline for entry in matches]
        metrics[name] = {
            "conditional_delay": sum(hits) / len(hits) if hits else None,
            "penalized_delay": sum(penalties) / len(penalties),
        }
    return metrics


def scenario_summary(rows: dict[str, dict], intervention: bool) -> dict:
    policies = {}
    for policy in POLICIES:
        releases = [(row["policies"][policy]["paired"], row["policies"][policy]["risk"]) for row in rows.values()]
        ticks = [(p.tick if p else None, r.tick if r else None) for p, r in releases]
        policies[policy] = {
            "releases": {name: sum(row[i] is not None for row in ticks) for i, name in enumerate(("paired", "risk"))},
            "early": (
                {
                    name: sum(row[i] is not None and row[i] < ONSET for row in ticks)
                    for i, name in enumerate(("paired", "risk"))
                }
                if intervention
                else None
            ),
            "deadlines": {str(d): deadline_metrics(ticks, d) for d in DEADLINES} if intervention else None,
        }
    for row in rows.values():
        row["policies"] = {
            policy: {method: release_record(value) for method, value in methods.items()}
            for policy, methods in row["policies"].items()
        }
    return {
        "by_address": rows,
        "policies": policies,
        "mean_difference": float(np.mean([row["brier"]["difference"] for row in rows.values()])),
        "mean_absolute_difference": float(np.mean([row["brier"]["mean_absolute_difference"] for row in rows.values()])),
    }


def run(archive: Path) -> dict:
    data = load(archive)
    refs_full, refs_reduced, test_full, test_reduced, coverage = {}, {}, {}, {}, {}
    for address in ADDRESSES:
        training, reference, test = (data[role][address] for role in data)
        full, reduced = fit(training, len(FEATURES)), fit(training, 1)
        refs_full[address] = predict(full, reference).loss()
        refs_reduced[address] = predict(reduced, reference).loss()
        test_full[address] = predict(full, test)
        test_reduced[address] = predict(reduced, test)
        coverage[address] = {
            role: {"groups": len(groups[address]), "rows": sum(len(g.labels) for g in groups[address])}
            for role, groups in data.items()
        }
        coverage[address]["distinct_model_predictions"] = int(
            np.count_nonzero(test_full[address].probability != test_reduced[address].probability)
        )
    schedule = sorted(
        (group.timestamp, address, index)
        for address, groups in data["test"].items()
        for index, group in enumerate(groups)
    )
    control = {address: test_full[address].loss() for address in ADDRESSES}
    streams = {
        "identity": (refs_full, control),
        "flip_025": (refs_full, {address: test_full[address].loss(0.25) for address in ADDRESSES}),
        "flip_060": (refs_full, {address: test_full[address].loss(0.60) for address in ADDRESSES}),
        "reduced": (refs_reduced, {address: test_reduced[address].loss() for address in ADDRESSES}),
    }
    scenarios = {}
    for scenario, (reference, current) in streams.items():
        rows = replay(schedule, reference, current, control)
        scenarios[scenario] = scenario_summary(rows, scenario.startswith("flip"))
    if any(row["paired"] for row in (policy["releases"] for policy in scenarios["identity"]["policies"].values())):
        raise RuntimeError("identical versions produced a paired alert")
    main = scenarios["flip_025"]["policies"]["followup"]["deadlines"]["192"]
    return {
        "coverage": coverage,
        "test_calendar_groups": len({row[0] for row in schedule}),
        "scenarios": scenarios,
        "primary_passed": main["both"] + main["paired_only"] >= 4
        and main["paired_only"] >= 1
        and main["risk_only"] == 0,
    }


def smoke() -> None:
    training = [Group("0", [("x", "a"), ("x", "b"), ("x", "b")], [0, 1, 1])]
    groups = [Group(str(i), [("x", "a"), ("x", "b")], [0, 1]) for i in range(HORIZON)]
    full, reduced = (predict(fit(training, n), groups) for n in (2, 1))
    assert not np.array_equal(full.probability, reduced.probability)
    assert np.isclose(full.loss()[0], np.mean((full.probability[:2] - full.labels[:2]) ** 2))
    base = np.zeros(HORIZON)
    severity = 0.6
    toy = Predictions(base, base, np.ones(HORIZON, dtype=int)).loss(severity)
    assert np.array_equal(toy[: ONSET - 1], base[: ONSET - 1])
    assert np.allclose(toy[ONSET - 1 :], severity**2)
    references = dict.fromkeys(ADDRESSES, base)
    schedule = [(str(i), address, i) for i in range(HORIZON) for address in ADDRESSES]
    for current in (base, toy, reduced.loss()):
        result = replay(schedule, references, dict.fromkeys(ADDRESSES, current), references)
        standalone = result["0"]["policies"]["standalone"]["paired"]
        if current is base:
            assert standalone is None and result["0"]["brier"]["difference"] == 0
        if current is toy:
            assert standalone and ONSET <= standalone.tick < ONSET + 96
    assert delay(ONSET - 1, 96) is None and delay(ONSET + 95, 96) == 96
    assert delay(ONSET + 96, 96) is None
    assert deadline_metrics([(144, 145), (240, None)], 96)["paired"]["penalized_delay"] == 96
    print("SMOKE OK: three deterministic inputs, group Brier, matched forecasts and deadline boundaries")


def json_bytes(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def figure(result: dict) -> bytes:
    # Keep Matplotlib's font cache inside the experiment, including on verify.
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        os.environ["MPLCONFIGDIR"] = temp
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure

        plot = Figure(figsize=(11, 6.3), layout="constrained")
        FigureCanvasAgg(plot)
        plot.suptitle("E207 · Первые заявки на производственных данных Siemens AOI")
        axes = plot.subplots(2, 3, sharex=True, sharey=True)
        for i, scenario in enumerate(("flip_025", "flip_060")):
            for j, policy in enumerate(POLICIES):
                axis = axes[i, j]
                values = result["scenarios"][scenario]["policies"][policy]["deadlines"]
                components = (
                    ("both", "Оба", "#264f70"),
                    ("paired_only", "Только парный", "#2c9b8b"),
                    ("risk_only", "Только исторический", "#d78845"),
                )
                bottom = np.zeros(len(DEADLINES), dtype=int)
                for key, label, color in components:
                    heights = np.array([values[str(d)][key] for d in DEADLINES])
                    axis.bar(range(len(DEADLINES)), heights, bottom=bottom, label=label, color=color)
                    bottom += heights
                axis.set_title(f"{POLICY_NAMES[policy]} · r={0.25 if i == 0 else 0.60:.2f}")
                axis.set_ylim(0, len(ADDRESSES) + 0.1)
                axis.set_yticks(range(6))
                axis.set_xticks(range(len(DEADLINES)), DEADLINES)
                axis.grid(axis="y", alpha=0.3)
                axis.set_axisbelow(True)
        axes[0, 0].set_ylabel("Адресов из пяти")
        axes[1, 0].set_ylabel("Адресов из пяти")
        axes[1, 1].set_xlabel("Срок в фактах с начала вмешательства")
        plot.legend(
            *axes[0, 0].get_legend_handles_labels(),
            loc="outside lower center",
            ncols=3,
            frameon=False,
        )
        buffer = io.BytesIO()
        plot.savefig(buffer, format="png", dpi=150, metadata={"Software": "fleetcal E207"})
        return buffer.getvalue()


def report(result: dict) -> bytes:
    main = result["scenarios"]["flip_025"]["policies"]["followup"]["deadlines"]["192"]
    paired_hits = main["both"] + main["paired_only"]
    risk_hits = main["both"] + main["risk_only"]
    verdict = "выполнен" if result["primary_passed"] else "не выполнен"
    lines = [
        "# E207. Результаты архивного повтора Siemens AOI",
        "",
        "[Протокол](../README.md) · [Агрегаты](../results/summary.json) · [Хеши](../results/status.json)",
        "",
        (
            f"Первичный критерий {verdict}. В PH+96 при r=0,25 к 192-му факту "
            f"парный монитор выдал {paired_hits}/5, исторический — {risk_hits}/5. "
            f"Только парный монитор успел на {main['paired_only']} адресах."
        ),
        "",
        "## Сроки внесённого сбоя",
        "",
        (
            "Задержки указаны в фактах. В каждой ячейке задержки сначала приведено среднее среди "
            "своевременных заявок, затем среднее по пяти адресам со штрафом в размере срока."
        ),
        "",
        "| r | Политика | Срок | Оба | Только парный | Только исторический | Ни одного | Парный | Исторический |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    def delay_cell(values: dict) -> str:
        conditional = values["conditional_delay"]
        left = "—" if conditional is None else f"{conditional:.1f}"
        return f"{left} / {values['penalized_delay']:.1f}"

    for scenario, r in (("flip_025", "0,25"), ("flip_060", "0,60")):
        for policy, values in result["scenarios"][scenario]["policies"].items():
            for deadline, metrics in values["deadlines"].items():
                lines.append(
                    f"| {r} | {POLICY_NAMES[policy]} | {deadline} | {metrics['both']} | "
                    f"{metrics['paired_only']} | {metrics['risk_only']} | {metrics['neither']} | "
                    f"{delay_cell(metrics['paired'])} | {delay_cell(metrics['risk'])} |"
                )
    lines.extend(
        [
            "",
            "![Число совместных и отдельных своевременных заявок](deadlines.png)",
            "",
            "## Наблюдаемые потери и нагрузка",
            "",
            (
                "| Сценарий | Среднее D по 720 фактам | Среднее абсолютное D | "
                "D с 145 по 240 | D с 145 по 336 | D с 145 по 720 | Первый PH на адресах |"
            ),
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for scenario, payload in result["scenarios"].items():
        by_address = payload["by_address"]
        means = [
            np.mean([row["brier"]["from_145_through_deadline"][str(d)] for row in by_address.values()])
            for d in DEADLINES
        ]
        deadline_cells = " | ".join(f"{n:.5f}" for n in means) if scenario.startswith("flip") else "— | — | —"
        flags = sum(row["native_ph"]["first"] is not None for row in by_address.values())
        lines.append(
            f"| {SCENARIO_NAMES[scenario]} | {payload['mean_difference']:.5f} | "
            f"{payload['mean_absolute_difference']:.5f} | {deadline_cells} | {flags}/5 |"
        )
    weak_paths = result["scenarios"]["flip_025"]["by_address"]
    weak_negative = [address for address, row in weak_paths.items() if row["brier"]["after_145"] < 0]
    if weak_negative:
        by_address = ", ".join(weak_negative)
        lines.extend(
            [
                "",
                (
                    f"При r=0,25 среднее D после 145-го факта оказалось отрицательным для конфигураций "
                    f"{by_address}. Вмешательство фиксирует момент изменения прогноза. Ухудшение "
                    "реализованной потери на всём последующем отрезке зависит от конфигурации."
                ),
            ]
        )
    lines.extend(
        [
            "",
            (
                "| Сценарий | Политика | Парные заявки | Исторические заявки | "
                "Преждевременные парные | Преждевременные исторические |"
            ),
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for scenario, payload in result["scenarios"].items():
        for policy, values in payload["policies"].items():
            p, r = (values["releases"][name] for name in ("paired", "risk"))
            early = values["early"] or {"paired": "—", "risk": "—"}
            lines.append(
                f"| {SCENARIO_NAMES[scenario]} | {POLICY_NAMES[policy]} | {p} | {r} | "
                f"{early['paired']} | {early['risk']} |"
            )
    lines.extend(
        [
            "",
            "## Контраст двух обученных моделей",
            "",
            (
                "| Конфигурация | Полный Brier | Сокращённый Brier | D | "
                "Групп с D > 0 | Групп с D < 0 | Различные прогнозы из выбранных строк |"
            ),
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for address, row in result["scenarios"]["reduced"]["by_address"].items():
        brier, coverage = row["brier"], result["coverage"][address]
        lines.append(
            f"| {address} | {brier['control']:.5f} | {brier['current']:.5f} | "
            f"{brier['difference']:.5f} | {brier['positive_groups']} | {brier['negative_groups']} | "
            f"{coverage['distinct_model_predictions']}/{coverage['test']['rows']} |"
        )
    lines.extend(
        [
            "",
            (
                "У каждой конфигурации 720 групп в опоре и 720 в проверке. "
                f"В проверке {result['test_calendar_groups']} разных времён на пять конфигураций. "
                "Первые нативные флаги, первые выпуски и ориентиры среднего по конфигурациям "
                "доступны в агрегатах."
            ),
            "",
            (
                "Метки вручную проверенных точек взяты из Siemens AOI. Вмешательство меняет только прогноз. "
                "Архив содержит случаи, отобранные AOI, и не даёт времени поступления метки MIS. "
                "Единица задержки — факт, а совпадение моделей даёт D=0 по построению. "
                "Из такого повтора нельзя оценить фактический E[V] либо установить равенство уровней. "
                "Сравнение описывает результат двух разных гипотез при общем номинале."
            ),
            "",
            (
                "Протокол, модели, адреса и сроки зафиксированы до чтения меток. "
                "Исходная история и построчные прогнозы остаются локальными. "
                "Отклонений от протокола нет."
            ),
            "",
            (
                "Korbinian Pfab, Roman Eichler, Adarsh Mallandur и Marcel Rothering. "
                "Локальный некоммерческий тест в связи со статьёй. Обозначение лицензии в карточке "
                f"CC BY-NC 3.0 и Legal Notice © Siemens Aktiengesellschaft. [Статья]({ARTICLE}) · "
                f"[Набор и Legal Notice]({SOURCE})"
            ),
            "",
        ]
    )
    return "\n".join(lines).encode()


def checksums(files: dict[str, bytes]) -> dict[str, str]:
    return {path: hashlib.sha256(content).hexdigest() for path, content in files.items()}


def reproduce(archive: Path, verify: bool) -> None:
    digest = protocol_hash()
    status_path = ROOT / "results/status.json"
    if status_path.exists() != verify:
        raise RuntimeError("use --verify for a completed run or run without it for a fresh calculation")
    sources = {"reproduce.py": Path(__file__), "paired.py": Path(paired.__file__), "risk.py": Path(risk.__file__)}
    source_hashes = {name: sha256_file(path) for name, path in sources.items()}
    result = run(archive)
    artifacts = {
        "results/summary.json": json_bytes(result),
        "report/REPORT.md": report(result),
        "report/deadlines.png": figure(result),
    }
    if {name: sha256_file(path) for name, path in sources.items()} != source_hashes:
        raise RuntimeError("a pinned source changed during calculation")
    status = {
        "state": "complete",
        "archive": {"url": SOURCE, "zip_sha256": ARCHIVE_SHA, "csv_sha256": DATA_SHA},
        "protocol_sha256": digest,
        "source_sha256": source_hashes,
        "versions": {
            "python": sys.version.split()[0],
            **{name: version(name) for name in ("numpy", "scipy", "river", "matplotlib")},
        },
        "artifacts": checksums(artifacts),
    }
    artifacts["results/status.json"] = json_bytes(status)
    if verify:
        for relative, expected in artifacts.items():
            if (ROOT / relative).read_bytes() != expected:
                raise RuntimeError(f"recalculation differs: {relative}")
        print("VERIFY OK: summary, report, PNG and status match byte for byte")
        return
    for relative, value in artifacts.items():
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(value)
    print(f"COMPLETE: 5 addresses x 4 scenarios x 720 groups; primary_passed={result['primary_passed']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--smoke", action="store_true")
    modes.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        protocol_hash()
        smoke()
    else:
        reproduce(args.archive, args.verify)


if __name__ == "__main__":
    main()
