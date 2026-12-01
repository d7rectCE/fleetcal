"""Correct E147's development API parity to the 12 E05 eligible windows only.

This is a technical supplement to the frozen synthetic benchmark: it consumes
only window starts already recorded in E05's matched-baseline API CSV and does
not calculate p-values, calibration cutoffs, or a null audit.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

os.environ["DO_NOT_TRACK"] = "1"
os.environ["NML_DISABLE_USAGE_LOGGING"] = "1"

import native

ROOT = Path(__file__).resolve().parent
CODE = ROOT.parents[1]
E05 = ROOT.parent / "E05-fleet-policies"
E03 = ROOT.parent / "E03-scada-residuals" / "results"
MATCHED = E05 / "results" / "matched-baseline-api.csv"
TURBINES = ("Kelmarsh_01", "Kelmarsh_02", "Penmanshiel_11")
WINDOW = 168
REFERENCE_SIZE = 2000
EXPECTED_PER_TURBINE = 4
ATOL = 1e-12


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write(path: Path, value: dict[str, Any]) -> None:
    path.write_text(_canonical(value), encoding="utf-8")


def _sources() -> dict[str, str]:
    paths = {
        "development_eligible.py": ROOT / "development_eligible.py",
        "native.py": ROOT / "native.py",
        "kernels.py": ROOT / "kernels.py",
        "e05_external_replay.py": E05 / "external_replay.py",
        "e05_verify_matched_baselines.py": E05 / "verify_matched_baselines.py",
        "e05_matched_baseline_api.csv": MATCHED,
    }
    return {name: _sha256(path) for name, path in paths.items()}


def _load_expected() -> pd.DataFrame:
    rows = pd.read_csv(MATCHED)
    expected_columns = {"turbine", "start_2021", "available", "mae", "wasserstein"}
    if set(rows.columns) != expected_columns:
        raise ValueError(f"unexpected matched-baseline CSV columns: {list(rows.columns)!r}")
    if len(rows) != len(TURBINES) * EXPECTED_PER_TURBINE:
        raise ValueError("matched-baseline CSV must contain exactly 12 recorded API windows")
    if set(rows["turbine"]) != set(TURBINES):
        raise ValueError("matched-baseline CSV has an unexpected turbine set")
    if rows.duplicated(["turbine", "start_2021"]).any():
        raise ValueError("matched-baseline CSV contains duplicate recorded windows")
    grouped = rows.groupby("turbine", sort=False)
    if any(len(grouped.get_group(turbine)) != EXPECTED_PER_TURBINE for turbine in TURBINES):
        raise ValueError("each turbine must have exactly four recorded eligible windows")
    if (rows["available"] < 135).any() or (rows["available"] > WINDOW).any():
        raise ValueError("recorded E05 windows must retain its 135-of-168 eligibility rule")
    return rows


def _kernel_scores(reference: np.ndarray, paths: np.ndarray) -> np.ndarray:
    """Use the project environment for numba without modifying the E05 venv."""
    payload = io.BytesIO()
    np.savez(payload, reference=reference, paths=paths)
    code = (
        "import io, sys, numpy as np; "
        f"sys.path.insert(0, {str(ROOT)!r}); "
        "import kernels; "
        "x=np.load(io.BytesIO(sys.stdin.buffer.read()),allow_pickle=False); "
        "np.save(sys.stdout.buffer,kernels.native_scores(x['reference'],x['paths'],168),allow_pickle=False)"
    )
    executable = CODE / ".venv" / "Scripts" / "python.exe"
    completed = subprocess.run(
        [str(executable), "-B", "-X", "utf8", "-c", code],
        input=payload.getvalue(),
        capture_output=True,
        check=False,
        timeout=180,
    )
    if completed.returncode:
        detail = completed.stderr.decode("utf-8", errors="replace")[-1600:]
        raise RuntimeError(f"project kernel subprocess failed: {detail}")
    return np.load(io.BytesIO(completed.stdout), allow_pickle=False)


def _single_chunk_scores(values: np.ndarray, count: int) -> np.ndarray:
    scores = np.asarray(values, dtype=float)
    if scores.shape != (count, 1, 2):
        raise ValueError(f"expected ({count}, 1, 2) scores, got {scores.shape}")
    if not np.isfinite(scores).all():
        raise ValueError("eligible windows must have finite scores")
    return scores[:, 0, :]


def _check_alerts(library_flags: np.ndarray, two_sided: np.ndarray, count: int) -> None:
    flags = np.asarray(library_flags)
    expected = np.asarray(two_sided)
    if flags.shape != (count, 1, 2) or expected.shape != (count, 1):
        raise ValueError("unexpected native alert axes")
    if not np.array_equal(flags[:, :, 1], expected):
        raise AssertionError("NannyML alert extraction mismatch")


def _prepare_destination(destination: Path) -> tuple[Path, Path]:
    output = destination / "development-eligible.json"
    receipt = destination / "development-eligible-receipt.json"
    if output.exists() or receipt.exists():
        raise RuntimeError("supplemental output or receipt already exists; do not overwrite a correction record")
    destination.mkdir(parents=True, exist_ok=False)
    return output, receipt


def _record_turbine(expected: pd.DataFrame) -> dict[str, Any]:
    turbine = str(expected["turbine"].iloc[0])
    selected = expected.sort_values("start_2021", kind="stable").reset_index(drop=True)
    starts = selected["start_2021"].to_numpy(dtype=int)
    reference_frame, stream = native._development_frames(
        E03 / f"{turbine}.csv.gz", REFERENCE_SIZE, int(starts.max()) + WINDOW
    )
    reference = (reference_frame["y"] - reference_frame["prediction"]).to_numpy(dtype=np.float64)
    paths = np.stack(
        [
            (stream["y"].iloc[start : start + WINDOW] - stream["prediction"].iloc[start : start + WINDOW]).to_numpy(
                dtype=np.float64
            )
            for start in starts
        ]
    )
    available = np.isfinite(paths).sum(axis=1)
    expected_available = selected["available"].to_numpy(dtype=int)
    if not np.array_equal(available, expected_available):
        raise AssertionError(f"{turbine}: preserved mask no longer matches E05 recorded availability")
    if not np.all(available >= 135):
        raise AssertionError(f"{turbine}: selected E05 windows must all be eligible")

    api = native._score_paths(reference, paths, WINDOW, reference_pair=reference_frame)
    scores = _single_chunk_scores(api["scores"], len(starts))
    kernel = _single_chunk_scores(_kernel_scores(reference[np.isfinite(reference)], paths), len(starts))
    if not np.allclose(scores, kernel, atol=ATOL, rtol=0, equal_nan=True):
        error = float(np.nanmax(np.abs(scores - kernel)))
        raise AssertionError(f"{turbine}: API/kernel score parity failed ({error})")
    expected_scores = np.column_stack(
        [selected["wasserstein"].to_numpy(dtype=float), selected["mae"].to_numpy(dtype=float)]
    )
    if not np.allclose(scores, expected_scores, atol=ATOL, rtol=0):
        error = float(np.max(np.abs(scores - expected_scores)))
        raise AssertionError(f"{turbine}: API scores differ from saved E05 rows ({error})")
    _check_alerts(api["library_flags"], api["nanny_two_sided"], len(starts))

    return {
        "source_id": turbine,
        "reference_year": 2020,
        "stream_year": 2021,
        "recorded_start_2021": starts.tolist(),
        "window_size": WINDOW,
        "minimum_available": 135,
        "available": available.tolist(),
        "coverage": 1.0,
        "reference_sha256": hashlib.sha256(np.ascontiguousarray(reference).tobytes()).hexdigest(),
        "scores": scores.tolist(),
        "kernel_scores": kernel.tolist(),
        "native_flags_upper": api["native_flags_upper"][:, 0, :].tolist(),
        "library_flags": api["library_flags"][:, 0, :].tolist(),
        "nanny_two_sided": api["nanny_two_sided"][:, 0].tolist(),
        "upper": api["upper"],
        "lower": api["lower"],
        "reference_chunking": api["reference_chunking"],
        "api_alert_fixtures": api["api_alert_fixtures"],
        "checks": {
            "saved_e05_api_rows_atol_1e12": True,
            "kernel_scores_atol_1e12": True,
            "nanny_library_alert_equals_two_sided": True,
        },
        "timing": api["timing"],
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "supplemental-v2")
    args = parser.parse_args(argv)
    destination = args.output_dir
    output, receipt = _prepare_destination(destination)
    sources = _sources()
    _write(
        receipt,
        {
            "state": "running",
            "scope": "technical correction of E05 eligible development API parity only",
            "sources": sources,
            "no_null_audit": True,
            "no_p_values": True,
            "no_synthetic_cutoffs": True,
        },
    )
    try:
        expected = _load_expected()
        records = [_record_turbine(expected.loc[expected["turbine"].eq(turbine)]) for turbine in TURBINES]
        if sum(len(record["recorded_start_2021"]) for record in records) != 12:
            raise AssertionError("supplement must cover all and only 12 recorded E05 API rows")
        result = {
            "schema": "fleetcal.e147.development-eligible.v2",
            "correction": "Explicit single-chunk axes replace accidental pairwise NumPy broadcasting; original STOP preserved.",
            "scope": "technical correction of E05 eligible development API parity only",
            "sources": sources,
            "coverage": {"turbines": 3, "eligible_windows": 12, "expected_windows": 12, "complete": True},
            "records": records,
            "no_null_audit": True,
            "no_p_values": True,
            "no_synthetic_cutoffs": True,
            "note": "Only starts already exposed in E05 matched-baseline-api.csv were read; no 2022+ stream rows or new windows were used.",
        }
        _write(output, result)
        _write(
            receipt,
            {
                "state": "complete",
                "output": output.name,
                "output_sha256": _sha256(output),
                "sources": sources,
                "coverage": result["coverage"],
                "no_null_audit": True,
                "no_p_values": True,
                "no_synthetic_cutoffs": True,
            },
        )
    except Exception as error:
        _write(
            receipt,
            {
                "state": "STOP",
                "error_type": type(error).__name__,
                "reason": str(error),
                "sources": sources,
                "no_null_audit": True,
            },
        )
        raise


if __name__ == "__main__":
    main()
