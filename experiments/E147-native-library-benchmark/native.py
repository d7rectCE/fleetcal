"""Run the installed Evidently and NannyML APIs for E147 score parity.

The regular command consumes signed residual arrays.  It deliberately invokes the
public libraries rather than E147's numerical kernel, so it is suitable only
for the small parity gate, not the registered large simulation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

# These must precede importing either external library.
os.environ["DO_NOT_TRACK"] = "1"
os.environ["NML_DISABLE_USAGE_LOGGING"] = "1"

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
E05_ROOT = ROOT.parent / "E05-fleet-policies"
E03_INPUT = ROOT.parent / "E03-scada-residuals" / "results"
_NATIVE_W1_THRESHOLD = 0.1


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"


def _load_residuals(path: Path, label: str, dimensions: int) -> np.ndarray:
    try:
        values = np.load(path, allow_pickle=False)
    except (OSError, ValueError) as error:
        raise ValueError(f"cannot load {label} .npy array: {path}") from error
    if not isinstance(values, np.ndarray) or values.ndim != dimensions:
        raise ValueError(f"{label} must be a {dimensions}-dimensional numeric .npy array")
    if not np.issubdtype(values.dtype, np.number):
        raise ValueError(f"{label} must have a numeric dtype")
    values = np.asarray(values, dtype=np.float64)
    if not values.size or np.isinf(values).any():
        raise ValueError(f"{label} must be nonempty and may not contain infinity")
    return values


def _validate(reference: np.ndarray, paths: np.ndarray, window: int) -> None:
    if reference.size < 2 or not np.isfinite(reference).all():
        raise ValueError("reference must contain at least two finite signed residuals")
    if paths.shape[0] == 0 or paths.shape[1] == 0:
        raise ValueError("paths must contain at least one nonempty path")
    if window <= 0 or paths.shape[1] % window:
        raise ValueError("window must be positive and divide the path horizon exactly")


def _libraries():
    """Import APIs after telemetry has been disabled, returning their symbols."""
    started = time.perf_counter()
    import evidently
    import nannyml
    from evidently import DataDefinition, Dataset, Report
    from evidently.metrics import ValueDrift

    return evidently, nannyml, DataDefinition, Dataset, Report, ValueDrift, time.perf_counter() - started


def _loss_frame(residual: np.ndarray) -> pd.DataFrame:
    """Build the forecast-pair representation stipulated for this benchmark."""
    return pd.DataFrame({"y": residual, "prediction": np.zeros(len(residual), dtype=np.float64)})


def _result_value(frame: pd.DataFrame, field: str) -> float:
    key = ("mae", field)
    if key not in frame:
        raise RuntimeError(f"NannyML response lacks MAE {field!r}")
    value = float(frame[key].iloc[0])
    if not np.isfinite(value):
        raise RuntimeError(f"NannyML returned nonfinite MAE {field!r}")
    return value


def _boundary_fixtures(
    report: Any,
    reference_dataset: Any,
    reference_loss: pd.Series,
    schema: Any,
    nanny: Any,
    upper: float,
    lower: float,
    window: int,
) -> dict[str, Any]:
    """Exercise boundary decisions through the installed APIs, not the kernel."""
    mae = []
    for name, value in (
        ("at_upper", upper),
        ("below_upper", np.nextafter(upper, -np.inf)),
        ("above_upper", np.nextafter(upper, np.inf)),
    ):
        frame = nanny.calculate(_loss_frame(np.full(window, value))).filter(period="analysis").to_df()
        observed = _result_value(frame, "value")
        alert = bool(frame[("mae", "alert")].iloc[0])
        expected = (observed > upper) or (observed < lower)
        if alert != expected:
            raise AssertionError("NannyML alert disagrees with its two-sided thresholds")
        mae.append({"case": name, "value": observed, "library_alert": alert})

    scale = max(float(reference_loss.std(ddof=0)), 0.001)
    shifted = reference_loss.to_numpy(dtype=np.float64) + _NATIVE_W1_THRESHOLD * scale
    payload = report.run(
        type(reference_dataset).from_pandas(pd.DataFrame({"loss": shifted}), data_definition=schema), reference_dataset
    ).dict()["metrics"][0]
    score = float(payload["value"])
    threshold = float(payload["config"]["threshold"])
    if not np.isclose(score, threshold, atol=2e-12, rtol=0):
        raise AssertionError("Evidently boundary fixture did not produce W1 threshold")
    return {
        "nannyml_mae": mae,
        "evidently_w1": {
            "score": score,
            "configured_threshold": threshold,
            "metric_result_has_boolean_alert": "alert" in payload,
            "native_metric_threshold_alert": score >= threshold,
        },
    }


def _score_paths(
    reference: np.ndarray, paths: np.ndarray, window: int, *, reference_pair: pd.DataFrame | None = None
) -> dict[str, Any]:
    """Score complete residual paths through both native public APIs."""
    (
        evidently,
        nannyml,
        DataDefinition,
        Dataset,
        Report,
        ValueDrift,
        import_seconds,
    ) = _libraries()
    setup_started = time.perf_counter()
    schema = DataDefinition(numerical_columns=["loss"])
    if reference_pair is None:
        reference_pair = _loss_frame(reference)
    reference_loss = (reference_pair["y"] - reference_pair["prediction"]).abs().dropna()
    if len(reference_loss) < 2:
        raise ValueError("reference must contain at least two available residuals")
    reference_dataset = Dataset.from_pandas(reference_loss.to_frame("loss"), data_definition=schema)
    evidently_report = Report([ValueDrift(column="loss", method="wasserstein", threshold=_NATIVE_W1_THRESHOLD)])
    nanny = nannyml.PerformanceCalculator(
        y_pred="prediction",
        y_true="y",
        problem_type="regression",
        metrics=["mae"],
        chunk_size=window,
    )
    nanny.fit(reference_pair)
    # The final non-full reference chunk is intentionally included, as in NannyML.
    fitted = nanny.calculate(reference_pair).filter(period="analysis").to_df()
    upper = _result_value(fitted, "upper_threshold")
    lower = _result_value(fitted, "lower_threshold")
    setup_seconds = time.perf_counter() - setup_started

    started = time.perf_counter()
    count, horizon = paths.shape
    chunks = horizon // window
    scores = np.full((count, chunks, 2), np.nan, dtype=np.float64)
    native_flags = np.zeros((count, chunks, 2), dtype=bool)
    library_flags = np.zeros((count, chunks, 2), dtype=bool)
    two_sided = np.zeros((count, chunks), dtype=bool)
    minimum_available = int(np.ceil(0.8 * window))
    for row in range(count):
        for chunk in range(chunks):
            residual = paths[row, chunk * window : (chunk + 1) * window]
            available = residual[np.isfinite(residual)]
            if len(available) < minimum_available:
                continue
            loss_dataset = Dataset.from_pandas(pd.DataFrame({"loss": np.abs(available)}), data_definition=schema)
            metric = evidently_report.run(loss_dataset, reference_dataset).dict()["metrics"][0]
            score = float(metric["value"])
            metric_threshold = float(metric["config"]["threshold"])
            if not np.isfinite(score) or metric_threshold != _NATIVE_W1_THRESHOLD:
                raise RuntimeError("Evidently returned an invalid Wasserstein metric result")
            scores[row, chunk, 0] = score
            # ValueDrift's installed result supplies a score/configuration, not a boolean.
            library_flags[row, chunk, 0] = score >= metric_threshold
            native_flags[row, chunk, 0] = score >= _NATIVE_W1_THRESHOLD
            calculated = nanny.calculate(_loss_frame(residual)).filter(period="analysis").to_df()
            mae = _result_value(calculated, "value")
            alert = bool(calculated[("mae", "alert")].iloc[0])
            expected_two_sided = (mae > upper) or (mae < lower)
            if alert != expected_two_sided:
                raise AssertionError("NannyML alert disagrees with fitted two-sided thresholds")
            scores[row, chunk, 1] = mae
            native_flags[row, chunk, 1] = mae > upper
            library_flags[row, chunk, 1] = alert
            two_sided[row, chunk] = alert
    score_seconds = time.perf_counter() - started
    reference_rows = len(reference_pair)
    full_chunks, partial = divmod(reference_rows, window)
    return {
        "versions": {"evidently": evidently.__version__, "nannyml": nannyml.__version__},
        "upper": upper,
        "lower": lower,
        "scores": scores,
        "native_flags_upper": native_flags,
        "library_flags": library_flags,
        "nanny_two_sided": two_sided,
        "reference_chunking": {
            "rows": reference_rows,
            "available_losses": len(reference_loss),
            "chunk_size": window,
            "full_chunks": full_chunks,
            "partial_chunk_rows": partial,
            "chunks_including_partial": full_chunks + int(partial > 0),
        },
        "api_alert_fixtures": _boundary_fixtures(
            evidently_report, reference_dataset, reference_loss, schema, nanny, upper, lower, window
        ),
        "timing": {
            "import_seconds": import_seconds,
            "setup_seconds": setup_seconds,
            "score_seconds": score_seconds,
            "total_seconds": import_seconds + setup_seconds + score_seconds,
        },
    }


def _nullable_list(values: np.ndarray) -> list[Any]:
    return np.where(np.isfinite(values), values, None).tolist()


def _json_result(reference: np.ndarray, scored: dict[str, Any]) -> dict[str, Any]:
    return {
        "versions": scored["versions"],
        "reference_sha256": hashlib.sha256(np.ascontiguousarray(reference).tobytes()).hexdigest(),
        "upper": scored["upper"],
        "lower": scored["lower"],
        "scores": _nullable_list(scored["scores"]),
        "native_flags_upper": scored["native_flags_upper"].tolist(),
        "library_flags": scored["library_flags"].tolist(),
        "nanny_two_sided": scored["nanny_two_sided"].tolist(),
        "reference_chunking": scored["reference_chunking"],
        "api_alert_fixtures": scored["api_alert_fixtures"],
        "timing": scored["timing"],
    }


def _development_frames(path: Path, needed_reference: int, needed_stream: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read only 2020 and the requested initial 2021 stream prefix.

    Chunks are filtered before forecast pairs are formed.  The early exit occurs
    in 2021, so CSV records from 2022 onward are not read.
    """
    fields = ["target_year", "healthy_soft", "power_pu", "prediction_healthy_soft_curve"]
    reference_parts: list[pd.DataFrame] = []
    stream_parts: list[pd.DataFrame] = []
    reference_count = stream_count = 0
    for raw in pd.read_csv(path, usecols=fields, chunksize=128):
        year = raw["target_year"]
        if reference_count < needed_reference:
            part = raw.loc[year.eq(2020), ["healthy_soft", "power_pu", "prediction_healthy_soft_curve"]]
            if not part.empty:
                take = part.iloc[: needed_reference - reference_count]
                reference_parts.append(take)
                reference_count += len(take)
        if stream_count < needed_stream:
            part = raw.loc[year.eq(2021), ["healthy_soft", "power_pu", "prediction_healthy_soft_curve"]]
            if not part.empty:
                take = part.iloc[: needed_stream - stream_count]
                stream_parts.append(take)
                stream_count += len(take)
        if reference_count == needed_reference and stream_count == needed_stream:
            break
    if reference_count != needed_reference or stream_count != needed_stream:
        raise ValueError(f"{path.name}: missing requested 2020 reference or early-2021 stream rows")

    def pairs(parts: list[pd.DataFrame]) -> pd.DataFrame:
        raw = pd.concat(parts, ignore_index=True)
        healthy = raw["healthy_soft"].astype(bool)
        return pd.DataFrame(
            {
                "y": raw["power_pu"].where(healthy),
                "prediction": raw["prediction_healthy_soft_curve"].where(healthy),
            }
        )

    return pairs(reference_parts), pairs(stream_parts)


def _real_development() -> dict[str, Any]:
    """Replay precisely the three open E05 matched API development prefixes."""
    window, reference_size, chunks = 168, 2000, 4
    turbines = ("Kelmarsh_01", "Kelmarsh_02", "Penmanshiel_11")
    records = []
    total_timing = {"import_seconds": 0.0, "setup_seconds": 0.0, "score_seconds": 0.0, "total_seconds": 0.0}
    versions: dict[str, str] | None = None
    for turbine in turbines:
        reference_frame, stream = _development_frames(E03_INPUT / f"{turbine}.csv.gz", reference_size, window * chunks)
        reference = (reference_frame["y"] - reference_frame["prediction"]).to_numpy(dtype=np.float64)
        paths = (stream["y"] - stream["prediction"]).to_numpy(dtype=np.float64).reshape(1, window * chunks)
        scored = _score_paths(reference, paths, window, reference_pair=reference_frame)
        versions = scored["versions"]
        scores = scored["scores"][0]
        available = np.isfinite(paths[0]).reshape(chunks, window).sum(axis=1)
        expected_mae = np.empty(chunks, dtype=np.float64)
        expected_w1 = np.empty(chunks, dtype=np.float64)
        from scipy.stats import wasserstein_distance

        reference_loss = np.abs(reference[np.isfinite(reference)])
        reference_scale = max(float(np.std(reference_loss, ddof=0)), 0.001)
        for index in range(chunks):
            residual = paths[0, index * window : (index + 1) * window]
            loss = np.abs(residual[np.isfinite(residual)])
            expected_mae[index] = float(loss.mean())
            expected_w1[index] = wasserstein_distance(reference_loss, loss) / reference_scale
        eligible = available >= 135
        if not np.array_equal(eligible, np.ones(chunks, dtype=bool)):
            # This is retained as data rather than silently changing E05's rule.
            scores[~eligible] = np.nan
        if not np.allclose(scores[eligible, 0], expected_w1[eligible], atol=1e-12, rtol=0):
            raise AssertionError(f"{turbine}: Evidently W1 differs from scipy")
        if not np.allclose(scores[eligible, 1], expected_mae[eligible], atol=1e-12, rtol=0):
            raise AssertionError(f"{turbine}: NannyML MAE differs from direct MAE")
        for key, value in scored["timing"].items():
            total_timing[key] += value
        records.append(
            {
                "source_id": turbine,
                "reference_year": 2020,
                "stream_year": 2021,
                "windows": [0, 1, 2, 3],
                "window_size": window,
                "minimum_available": 135,
                "available": available.tolist(),
                "coverage": float(eligible.mean()),
                "reference_sha256": hashlib.sha256(np.ascontiguousarray(reference).tobytes()).hexdigest(),
                "upper": scored["upper"],
                "lower": scored["lower"],
                "scores": _nullable_list(scores),
                "native_flags_upper": scored["native_flags_upper"][0].tolist(),
                "library_flags": scored["library_flags"][0].tolist(),
                "nanny_two_sided": scored["nanny_two_sided"][0].tolist(),
                "reference_chunking": scored["reference_chunking"],
                "api_alert_fixtures": scored["api_alert_fixtures"],
                "verified_parity": {"scipy_wasserstein": True, "mae": True},
            }
        )
    return {
        "versions": versions,
        "mode": "real_development_only",
        "source_ids": list(turbines),
        "records": records,
        "timing": total_timing,
        "note": "Development API parity only; no formal p-values or synthetic cutoffs are applied.",
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--paths", type=Path)
    parser.add_argument("--window", type=int)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--real-development", action="store_true")
    args = parser.parse_args(argv)
    if args.real_development:
        if args.reference is not None or args.paths is not None or args.window is not None:
            parser.error("--real-development generates its own E05-matched arrays; do not supply array arguments")
        result = _real_development()
    else:
        if args.reference is None or args.paths is None or args.window is None:
            parser.error("--reference, --paths, and --window are required unless --real-development is used")
        reference = _load_residuals(args.reference, "reference", 1)
        paths = _load_residuals(args.paths, "paths", 2)
        _validate(reference, paths, args.window)
        result = _json_result(reference, _score_paths(reference, paths, args.window))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(_canonical(result), encoding="utf-8")


if __name__ == "__main__":
    main()
