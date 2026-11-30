"""Rebuild documentary claims and selected evidence; never imports simulation code."""

import csv
import hashlib
import io
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCES = {}
EVIDENCE = {}
CLAIMS = []


def read(rel):
    path = ROOT / rel
    data = path.read_bytes()
    SOURCES[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    return data


def text(rel):
    return read(rel).decode("utf-8-sig")


def anchor(rel, needle, page=None):
    if page:
        digest = hashlib.sha256(read(rel)).hexdigest()
        content = (HERE / "extracted" / f"{digest[:12]}_p{page:02d}.txt").read_text(encoding="utf-8")
        normalized = " ".join(content.split())
        assert needle in normalized, (rel, page, needle)
        return {"path": rel, "locator": f"PDF page {page}", "quote": needle}
    lines = text(rel).splitlines()
    matches = [i for i, line in enumerate(lines, 1) if needle in line]
    assert matches, (rel, needle)
    line = matches[0]
    return {"path": rel, "locator": f"line {line}", "quote": lines[line - 1]}


def doc(label, rel, needle, page=None):
    EVIDENCE[label] = {"kind": "document_or_implementation", **anchor(rel, needle, page)}


def rows(label, rel, filters, config=None):
    selected = []
    for line, row in enumerate(csv.DictReader(io.StringIO(text(rel))), 2):
        cfg = json.loads(row.get("configuration") or "{}")
        if all(row.get(k) in (v if isinstance(v, list) else [v]) for k, v in filters.items()) and all(
            cfg.get(k) == v for k, v in (config or {}).items()
        ):
            selected.append({"path": rel, "csv_line": line, "row": row})
    assert selected, (label, filters, config)
    for key, wanted in filters.items():
        if isinstance(wanted, list):
            assert set(wanted) <= {r["row"][key] for r in selected}, (label, key, "missing selector value")
    EVIDENCE[label] = {"kind": "csv", "selector": filters, "configuration_filter": config, "selected": selected}


def wilson(count, n):
    z = 1.959963984540054
    p = count / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [max(0, center - half), min(1, center + half)]


def old_raw():
    """Only three E01 cells lacking CSVs; no full old payload audit."""
    cases = {
        "old_counts": ("e1", "noisegauss_phi0.6"),
        "old_level": ("e2", "n2000_noisegauss_phi0.6_iid-mbb-sb-sieve"),
        "old_tolerance": ("e4", "delta0.5_phi0.6_schemesieve_tol0.25"),
    }
    for label, (block, config) in cases.items():
        directory = ROOT / "code/experiments/E01-feasibility/results" / block
        files = sorted(directory.glob(config + "__c*.npz"))
        assert files
        arrays = {}
        names = None
        for path in files:
            rel = path.relative_to(ROOT).as_posix()
            data = read(rel)
            with np.load(io.BytesIO(data), allow_pickle=False) as raw:
                if "det_names" in raw:
                    names = raw["det_names"].tolist()
                keys = ["alarms", "river_counts"] if block == "e1" else ["p"]
                for key in keys:
                    arrays.setdefault(key, []).append(raw[key])
        arrays = {k: np.concatenate(v) for k, v in arrays.items()}
        values = []
        if block == "e1":
            values = [
                {
                    "key": "alarms[:,2,1]",
                    "detector": "cusum_0.5",
                    "N": len(arrays["alarms"]),
                    "count": int(arrays["alarms"][:, 2, 1].sum()),
                    "q": 0.0005,
                    "measure": "one period alarm per model",
                },
                {
                    "key": "river_counts[:,0]",
                    "detector": "ADWIN",
                    "N": len(arrays["river_counts"]),
                    "count": int(arrays["river_counts"][:, 0].sum()),
                    "q": "library defaults",
                    "measure": "repeated alarms per monitored period",
                },
                {
                    "key": "river_counts[:,1]",
                    "detector": "PageHinkley",
                    "N": len(arrays["river_counts"]),
                    "count": int(arrays["river_counts"][:, 1].sum()),
                    "q": "library defaults",
                    "measure": "repeated alarms per monitored period",
                },
            ]
            for row in values:
                row["per_model_mean"] = row["count"] / row["N"]
                row["K100_expected_count"] = 100 * row["per_model_mean"]
        else:
            index = names.index("cusum_0.5") if names else 1
            arms = [(0, "tol0.25"), (1, "tol0")] if block == "e4" else [(1, "mbb"), (2, "sb"), (3, "sieve")]
            for arm, name in arms:
                observed = arrays["p"][:, arm, index] <= 0.0005
                count, n = int(observed.sum()), len(observed)
                values.append(
                    {
                        "key": f"p[:,{arm},{index}]<=0.0005",
                        "variant": name,
                        "detector": "cusum_0.5",
                        "q": 0.0005,
                        "N": n,
                        "count": count,
                        "rate": count / n,
                        "CI95_Wilson": wilson(count, n),
                    }
                )
        EVIDENCE[label] = {
            "kind": "targeted_raw_aggregation",
            "config": config,
            "files": [p.relative_to(ROOT).as_posix() for p in files],
            "values": values,
            "reason": "E01 has no source summary CSV for these claims",
        }


def claim(
    cid,
    title,
    kind,
    status,
    source,
    needle,
    evidence,
    follows,
    excludes,
    correction,
    page=None,
    new="Нет: правка вывода",
    affected=None,
):
    CLAIMS.append(
        {
            "claim_id": cid,
            "title": title,
            "type": kind,
            "status": status,
            **anchor(source, needle, page),
            "evidence_ids": evidence,
            "follows": follows,
            "does_not_follow": excludes,
            "minimal_correction": correction,
            "new_experiment": new,
            "affected_documents": affected or [source],
        }
    )


def setup_evidence():
    old_raw()
    base = "code/experiments/"
    rows(
        "B_level",
        base + "E01B-level-confirmation/report/summary.csv",
        {"kind": "null", "detector": "cusum_0.25", "q": ["0.005", "0.0005"]},
    )
    rows(
        "C_fleet",
        base + "E01C-fleet-correction/report/summary.csv",
        {"kind": "fleet", "preprocessing": "median", "detector": "cusum_0.25"},
    )
    rows("D_slow", base + "E01D-slow-null-diagnostic/report/summary.csv", {"detector": "cusum_0.25", "q": "0.005"})
    rows(
        "F_latent",
        base + "mechanism_audit/evidence.csv",
        {"group": "F", "noise": "t3", "kind": "null", "detector": "cusum_0.25", "q": "0.005"},
    )
    rows(
        "E_estimation",
        base + "mechanism_audit/paired_evidence.csv",
        {"group": "E", "variant_a": "arp_t", "variant_b": "oracle", "detector": "cusum_0.25", "q": "0.005"},
    )
    rows("G_double", base + "mechanism_audit/evidence.csv", {"group": "G", "detector": "cusum_0.25", "q": "0.005"})
    rows(
        "G_paired", base + "mechanism_audit/paired_evidence.csv", {"group": "G", "detector": "cusum_0.25", "q": "0.005"}
    )
    rows(
        "H_loss",
        base + "mechanism_audit/paired_evidence.csv",
        {"group": "H", "config": "7df56c3fb0b1b783", "variant_a": "oracle_tol", "detector": "cusum_0.25", "q": "0.005"},
    )
    metrics = {
        "I_scores": (
            "E01I-detector-portfolio",
            {"cohort": "all", "q": "0.005", "detector": ["cusum025", "clipped_cusum"], "scene": ["null", "step_mid"]},
            {"noise": "t3"},
        ),
        "J_context": (
            "E01J-seasonal-options",
            {
                "cohort": "all",
                "q": "0.005",
                "detector": "cusum025",
                "variant": ["raw", "context"],
                "scene": ["null", "step_mid"],
            },
            {"season": "year", "n": 2000},
        ),
        "K_partial": (
            "E01K-panel-options",
            {
                "cohort": "all",
                "nominal_fleet_budget": "0.05",
                "detector": "mean672",
                "variant": ["raw", "pca_fixed"],
                "scene": ["null", "local10", "mass60"],
            },
            {"k": 10, "rho": 0.0, "hetero": False},
        ),
        "K_mass": (
            "E01K-panel-options",
            {
                "cohort": "all",
                "nominal_fleet_budget": "0.05",
                "detector": "cusum025",
                "variant": ["raw", "median"],
                "scene": ["null", "mass100"],
            },
            {"k": 30, "rho": 0.6, "hetero": True},
        ),
        "L_fitted": (
            "E01L-calibrator-screen",
            {"cohort": "all", "q": "0.005", "detector": "cusum025", "variant": "arp_t", "scene": "null"},
            {"noise": "t3"},
        ),
        "M_losses": (
            "E01M-robust-loss",
            {
                "cohort": "all",
                "nominal_budget": "0.005",
                "method": "raw/clip3",
                "scene": ["null", "dense_025", "sparse5_025"],
            },
            {"noise": "t3"},
        ),
        "N_common": (
            "E01N-two-channel",
            {
                "cohort": "all",
                "nominal_budget": "0.05",
                "method": ["median/cusum025/local_only", "median/cusum025/dual"],
                "scene": ["null", "mass100"],
            },
            {"k": 30, "rho": 0.6},
        ),
        "O_context": (
            "E01O-context-misspecification",
            {
                "cohort": "all",
                "nominal_budget": "0.005",
                "method": ["linear_xw/cusum025", "raw/cusum025"],
                "scene": ["null", "covariate_shift", "measurement_error"],
            },
            {"noise": "ar03", "link": "linear"},
        ),
    }
    for label, (folder, filters, cfg) in metrics.items():
        rows(label, base + folder + "/report/metrics.csv", filters, cfg)
    doc("p_formula", "code/fleetcal/calib.py", "def pvalues_from_max")
    doc("kinds", "code/fleetcal/detectors.py", "KIND_NAMES =")
    doc("EV", "code/docs/methodology.md", "если p-значения валидны")
    doc("PH", "code/tests/test_river_parity.py", "def test_page_hinkley_matches_river")
    doc("PH_RUN", "code/tests/test_river_parity.py", "def test_kernel_matches_python_running_mean_variant")
    doc("ADWIN", "code/tests/test_stage1_queue.py", "def test_adwin_e01_integration_matches_direct_river")
    doc("count_contract", base + "E01-feasibility/exps.py", '"river_counts":')
    doc("E02_N", base + "E02-calibration-robustness/README.md", "20 000 (гаусс), 8000")
    doc("budgetB", base + "E01-feasibility/exps.py", "B =")
    doc("G_scope", base + "mechanism_audit/SCIENTIFIC_REVIEW.md", "Минимальное adjusted p=.001")
    doc(
        "literature",
        "code/docs/research/calibration-literature-2026-11-14/METHOD_COMPARISON.md",
        "Полный алгоритм 2009 ещё не прочитан",
    )
    doc(
        "literature_depth", "code/docs/research/calibration-literature-2026-11-14/README.md", "Приоритет полного чтения"
    )
    doc("Mathieu", "code/docs/research/calibration-literature-2026-11-14/README.md", "PDF pp.7–10")
    doc("risk_tolerance", "отчеты/Обзор_литературы_испр.pdf", "Podkopaev и Ramdas (ICLR 2022)", 25)
    doc("gap", "code/docs/project/stage1-gap-audit-2026-11-16.md", "4. Методика и согласование")
    doc("goal", "PLAN.md", "Предоставленная пользователем спецификация")
    doc("P_optional", "PLAN.md", "Неудача дополнительного E01P")


def main():
    setup_evidence()
    from claims_spec import register

    register(claim)
    assert 20 <= len(CLAIMS) <= 35
    assert len({c["claim_id"] for c in CLAIMS}) == len(CLAIMS)
    for c in CLAIMS:
        assert all(e in EVIDENCE for e in c["evidence_ids"])
        for rel in c["affected_documents"]:
            read(rel)
    # Context and prior audits are read-only provenance, not rerun validations.
    context = [
        "AGENTS.md",
        "CLAUDE.md",
        "PLAN.md",
        "CURRENT_CONTEXT.md",
        "PROJECT_PLAN.md",
        "code/AGENTS.md",
        "code/PROJECT_PLAN.md",
        "code/docs/project/STATE.md",
        ".workflow-setup/codex/STATE.md",
        "code/docs/research/experiment-map/README.md",
        "code/docs/research/experiment-map/inventory.json",
        "code/docs/research/experiment-map/INTERPRETATION_NOTES.md",
        "code/docs/project/stage1-gap-audit-2026-11-16.md",
        "code/experiments/stage1_audit/E01_report_reconciliation.md",
    ]
    for folder in ["stage1_audit", "mechanism_audit", "breadth_audit", "independent_audit"]:
        context += [f"code/experiments/{folder}/validation.json"]
    for group in "BCDIJKLMNO":
        for path in (ROOT / "code/experiments").glob(f"E01{group}-*/RESULTS.md"):
            context.append(path.relative_to(ROOT).as_posix())
    for queue in ["stage1_queue", "mechanism_queue", "breadth_queue", "independent_queue"]:
        context.append(f"code/experiments/{queue}/status.json")
    for rel in context:
        read(rel)
    for entry in json.loads((HERE / "pdf_inventory.json").read_text(encoding="utf-8"))["files"]:
        read(entry["path"])
    (HERE / "evidence.json").write_text(json.dumps(EVIDENCE, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(CLAIMS[0]) + ["evidence_details"]
    with (HERE / "claims.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for c in CLAIMS:
            row = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v for k, v in c.items()}
            row["evidence_details"] = json.dumps({e: EVIDENCE[e] for e in c["evidence_ids"]}, ensure_ascii=False)
            writer.writerow(row)
    parts = [
        "# E01A: генерируемый реестр ключевых тезисов\n",
        "Источник — claims.csv; это самопроверенный реестр, не независимая приёмка.\n",
    ]
    for c in CLAIMS:
        quote_display = c["quote"].replace("[", "\\[")
        parts += [
            f"\n## {c['claim_id']} — {c['title']}\n",
            f"**{c['type']}; {c['status']}**. `{c['path']}`: {c['locator']}.\n",
            f"> {quote_display}\n",
            f"Следует: {c['follows']}. Не следует: {c['does_not_follow']}.\n",
            f"Правка: {c['minimal_correction']}. Новый опыт: {c['new_experiment']}.\n",
            "Затронутые документы: " + "; ".join(f"`{p}`" for p in c["affected_documents"]) + ".\n",
        ]
        for e in c["evidence_ids"]:
            data = EVIDENCE[e]
            if data["kind"] == "csv":
                for selected in data["selected"]:
                    parts.append(
                        f"- `{selected['path']}:{selected['csv_line']}`: `{json.dumps(selected['row'], ensure_ascii=False)}`\n"
                    )
            elif data["kind"] == "targeted_raw_aggregation":
                parts.append(
                    f"- `{evidence_path(e)}`: `{json.dumps(data['values'], ensure_ascii=False)}`; полные NPZ-пути в evidence.json.\n"
                )
            else:
                parts.append(f"- `{data['path']}` ({data['locator']}): {data['quote']}\n")
    (HERE / "MAPPING.md").write_text("\n".join(parts), encoding="utf-8")
    snapshot = {
        "created_local": datetime.now().astimezone().isoformat(),
        "scope": "Read documents, selected CSV rows, 3 targeted E01 raw cells only",
        "files": SOURCES,
    }
    (HERE / "SOURCE_SNAPSHOT.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"claims": len(CLAIMS), "evidence_groups": len(EVIDENCE), "source_files": len(SOURCES)}))


def evidence_path(label):
    return "evidence.json#" + label


if __name__ == "__main__":
    main()
