"""Offline annotation of closed native-score periods from a validated JSON log."""

from __future__ import annotations

import argparse
import json
import math
import sys
from bisect import bisect_left
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fleetcal.period import conditional_rank_bounds

MAX_HORIZON = 100_000
MAX_PERIODS = 10_000
MAX_TOTAL_TICKS = 1_000_000


class InputError(ValueError):
    """The input log is not safe to pass to a calibration object."""


@dataclass(frozen=True)
class Tick:
    tick: int
    flag: bool
    raw_score: int | float | None
    score: float | None
    score_present: bool


@dataclass(frozen=True)
class Period:
    period_id: str
    normal: bool | None
    detector_identity: str
    ticks: tuple[Tick, ...]


@dataclass(frozen=True)
class Log:
    address_id: str
    horizon: int
    score_scope: str
    detector_identity: str
    reference_cohort_id: str
    query_cohort_id: str
    reference_periods: tuple[Period, ...]
    query_periods: tuple[Period, ...]


def _nonempty_string(value: object, path: str) -> str:
    if type(value) is not str or not value.strip():
        raise InputError(f"{path} must be a non-empty string")
    return value


def _strict_bool(value: object, path: str) -> bool:
    if type(value) is not bool:
        raise InputError(f"{path} must be a JSON boolean")
    return value


def _finite_score(value: object, path: str) -> tuple[int | float, float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{path} must be a finite JSON number, not a boolean or string")
    try:
        numeric = float(value)
    except OverflowError as error:
        raise InputError(f"{path} must be finite") from error
    if not math.isfinite(numeric):
        raise InputError(f"{path} must be finite")
    if isinstance(value, int) and numeric != value:
        raise InputError(f"{path} integer must be exactly representable as finite binary64")
    return value, numeric


def _object(value: object, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InputError(f"{path} must be a JSON object")
    return value


def _array(value: object, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise InputError(f"{path} must be a JSON array")
    return value


def _parse_periods(
    values: list[Any],
    *,
    path: str,
    horizon: int,
    score_scope: str,
    detector_identity: str,
    require_normal: bool,
    period_ids: set[str],
) -> tuple[Period, ...]:
    periods = []
    for period_index, raw_period in enumerate(values):
        period_path = f"{path}[{period_index}]"
        item = _object(raw_period, period_path)
        period_id = _nonempty_string(item.get("period_id"), f"{period_path}.period_id")
        if period_id in period_ids:
            raise InputError(f"duplicate period_id across reference/query: {period_id!r}")
        period_ids.add(period_id)

        period_detector = item.get("detector_identity", detector_identity)
        period_detector = _nonempty_string(period_detector, f"{period_path}.detector_identity")
        if period_detector != detector_identity:
            raise InputError(f"{period_path}.detector_identity does not match the top-level detector_identity")

        if require_normal:
            if item.get("normal") is not True:
                raise InputError(f"{period_path}.normal must be explicitly true for every reference period")
            normal: bool | None = True
        else:
            normal = item.get("normal")
            if normal is not None and type(normal) is not bool:
                raise InputError(f"{period_path}.normal must be true, false, null, or omitted")

        raw_ticks = _array(item.get("ticks"), f"{period_path}.ticks")
        if len(raw_ticks) != horizon:
            raise InputError(f"{period_path}.ticks must contain exactly horizon={horizon} entries")
        ticks = []
        for tick_index, raw_tick in enumerate(raw_ticks):
            expected_tick = tick_index + 1
            tick_path = f"{period_path}.ticks[{tick_index}]"
            tick_item = _object(raw_tick, tick_path)
            tick_value = tick_item.get("tick")
            if isinstance(tick_value, bool) or not isinstance(tick_value, int):
                raise InputError(f"{tick_path}.tick must be an integer")
            if tick_value != expected_tick:
                raise InputError(
                    f"{tick_path}.tick must be {expected_tick}; duplicates, missing ticks, and out-of-order ticks fail closed"
                )
            observed = _strict_bool(tick_item.get("observed"), f"{tick_path}.observed")
            flag = _strict_bool(tick_item.get("flag"), f"{tick_path}.flag")
            if not observed:
                raise InputError(
                    f"{tick_path} is incomplete (observed=false); it cannot be calibrated as an empty tick"
                )

            score_present = "native_score" in tick_item
            raw_score = score = None
            if score_present:
                raw_score, score = _finite_score(tick_item["native_score"], f"{tick_path}.native_score")
            if score_scope == "flags" and flag and not score_present:
                raise InputError(f"{tick_path}.native_score is required when flag=true")
            if score_scope == "all_ticks" and not score_present:
                raise InputError(f"{tick_path}.native_score is required for score_scope=all_ticks")
            ticks.append(Tick(expected_tick, flag, raw_score, score, score_present))
        periods.append(Period(period_id, normal, period_detector, tuple(ticks)))
    return tuple(periods)


def validate_log(document: object) -> Log:
    """Validate the complete log before constructing any calibration object."""
    root = _object(document, "input")
    if root.keys() & {
        "assumption",
        "reviewed_exchangeable_full_periods",
        "reviewed_iid_full_periods",
        "calibration_delta",
        "report_level",
        "fixed_bank",
    }:
        raise InputError("statistical assumptions are CLI-only; remove them from untrusted JSON")

    horizon = root.get("horizon")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or not 1 <= horizon <= MAX_HORIZON:
        raise InputError(f"horizon must be an integer between 1 and {MAX_HORIZON}")
    score_scope = root.get("score_scope")
    if score_scope not in ("flags", "all_ticks"):
        raise InputError("score_scope must be 'flags' or 'all_ticks'")
    address_id = _nonempty_string(root.get("address_id"), "address_id")
    detector_identity = _nonempty_string(root.get("detector_identity"), "detector_identity")

    reference = _object(root.get("reference_pool"), "reference_pool")
    query = _object(root.get("query"), "query")
    reference_cohort_id = _nonempty_string(reference.get("cohort_id"), "reference_pool.cohort_id")
    query_cohort_id = _nonempty_string(query.get("cohort_id"), "query.cohort_id")
    if reference_cohort_id == query_cohort_id:
        raise InputError("reference_pool.cohort_id and query.cohort_id must be different")
    raw_reference_periods = _array(reference.get("periods"), "reference_pool.periods")
    raw_query_periods = _array(query.get("periods"), "query.periods")
    if not raw_reference_periods:
        raise InputError("reference_pool.periods must contain at least one complete normal period")
    if not raw_query_periods:
        raise InputError("query.periods must contain at least one complete closed period")
    period_count = len(raw_reference_periods) + len(raw_query_periods)
    if period_count > MAX_PERIODS:
        raise InputError(f"the combined period count exceeds {MAX_PERIODS}")
    if period_count * horizon > MAX_TOTAL_TICKS:
        raise InputError(f"the combined tick count exceeds {MAX_TOTAL_TICKS}")

    period_ids: set[str] = set()
    reference_periods = _parse_periods(
        raw_reference_periods,
        path="reference_pool.periods",
        horizon=horizon,
        score_scope=score_scope,
        detector_identity=detector_identity,
        require_normal=True,
        period_ids=period_ids,
    )
    query_periods = _parse_periods(
        raw_query_periods,
        path="query.periods",
        horizon=horizon,
        score_scope=score_scope,
        detector_identity=detector_identity,
        require_normal=False,
        period_ids=period_ids,
    )
    return Log(
        address_id,
        horizon,
        score_scope,
        detector_identity,
        reference_cohort_id,
        query_cohort_id,
        reference_periods,
        query_periods,
    )


def _tick_echo(tick: Tick) -> dict[str, object]:
    output: dict[str, object] = {"tick": tick.tick, "observed": True, "flag": tick.flag}
    if tick.score_present:
        output["native_score"] = tick.raw_score
    return output


def _assumption_output(reviewed_exchangeable_full_periods: bool) -> dict[str, object]:
    if reviewed_exchangeable_full_periods:
        return {
            "name": "exchangeable_full_periods",
            "source": "explicit_cli_switch",
            "scope": "marginal_across_exchangeable_whole_paths",
            "conditional_on_fixed_bank": False,
        }
    return {
        "name": "empirical_tail",
        "source": "default",
        "scope": "diagnostic_only",
        "conditional_on_fixed_bank": False,
    }


def _annotate_periods(
    log: Log, reviewed: bool, bounds: tuple[float, ...] | None
) -> tuple[list[dict[str, object]], int]:
    all_ticks = log.score_scope == "all_ticks"
    maxima = []
    for period in log.reference_periods:
        maximum = max(
            (tick.score for tick in period.ticks if (all_ticks or tick.flag) and tick.score is not None),
            default=None,
        )
        if maximum is not None:
            maxima.append(maximum)
    maxima.sort()
    # Empty but complete flag periods contribute to m, not to the exceedance
    # count for a finite score. They do not need a fake numeric maximum.
    m = len(log.reference_periods)
    outputs = []
    for period in log.query_periods:
        running_min = fixed_running_min = 1.0
        ticks = []
        for tick in period.ticks:
            output = _tick_echo(tick)
            if all_ticks or tick.flag:
                if tick.score is None:
                    raise AssertionError("validated ranked tick has no native score")
                exceedances = len(maxima) - bisect_left(maxima, tick.score)
                current_rank = (1 + exceedances) / (m + 1)
                running_min = min(running_min, current_rank)
                output.update(
                    current_score_rank=current_rank,
                    running_min_rank=running_min,
                    p_value=current_rank if reviewed else None,
                    running_min_p_value=running_min if reviewed else None,
                )
                if bounds is not None:
                    fixed_current = bounds[exceedances]
                    fixed_running_min = min(fixed_running_min, fixed_current)
                    output.update(fixed_bank_p_value=fixed_current, running_min_fixed_bank_p_value=fixed_running_min)
            ticks.append(output)
        period_output: dict[str, object] = {
            "period_id": period.period_id,
            "normal": period.normal,
            "detector_identity": period.detector_identity,
            "flag_count": sum(tick.flag for tick in period.ticks),
            "closed_period_rank": running_min,
            "p_value": running_min if reviewed else None,
            "ticks": ticks,
        }
        if bounds is not None:
            period_output["fixed_bank_p_value"] = fixed_running_min
        outputs.append(period_output)
    return outputs, m - len(maxima)


def _open_probability(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0.0 < value < 1.0:
        raise InputError(f"{name} must be strictly between zero and one")
    return float(value)


def annotate(
    document: object,
    *,
    reviewed_exchangeable_full_periods: bool = False,
    reviewed_iid_full_periods: bool = False,
    calibration_delta: float | None = None,
    report_level: float | None = None,
) -> dict[str, object]:
    """Validate and annotate closed periods without changing native flags or scores.

    The IID assertion requires review of the sampling of complete normal
    periods under a separately frozen detector protocol. Structural journal
    validation cannot establish physical-period provenance or non-overlap and
    does not justify either statistical mode on its own.
    """
    if type(reviewed_exchangeable_full_periods) is not bool:
        raise InputError("reviewed_exchangeable_full_periods must be a boolean")
    if type(reviewed_iid_full_periods) is not bool:
        raise InputError("reviewed_iid_full_periods must be a boolean")
    if reviewed_iid_full_periods and reviewed_exchangeable_full_periods:
        raise InputError("the exchangeable and IID assumptions are mutually exclusive")
    if reviewed_iid_full_periods and calibration_delta is None:
        raise InputError("the IID assumption requires an explicit calibration_delta")
    if not reviewed_iid_full_periods and (calibration_delta is not None or report_level is not None):
        raise InputError("calibration_delta and report_level require the IID assumption")

    log = validate_log(document)
    reviewed = reviewed_exchangeable_full_periods or reviewed_iid_full_periods
    assumption = _assumption_output(reviewed)
    bounds = None
    fixed_bank: dict[str, object] | None = None
    if reviewed_iid_full_periods:
        delta = _open_probability(calibration_delta, "calibration_delta")
        level = _open_probability(0.05 if report_level is None else report_level, "report_level")
        m = len(log.reference_periods)
        bounds = conditional_rank_bounds(m, delta)
        assumption.update(name="iid_full_periods", source="explicit_operator_assertion")
        fixed_bank = {
            "method": "bates_simes",
            "scope": "calibration_conditional_with_high_probability",
            "calibration_delta": delta,
            "reference_periods": m,
            "report_level": level,
            "minimum_rank_grid_p_value": bounds[0],
            "report_level_status": "possible_on_rank_grid" if bounds[0] <= level else "unreachable_on_rank_grid",
        }
    periods, empty_reference_periods = _annotate_periods(log, reviewed, bounds)
    result: dict[str, object] = {
        "schema": "fleetcal.native-score-annotation.v1",
        "address_id": log.address_id,
        "horizon": log.horizon,
        "score_scope": log.score_scope,
        "detector_identity": log.detector_identity,
        "reference_pool": {
            "cohort_id": log.reference_cohort_id,
            "period_count": len(log.reference_periods),
            "empty_complete_periods": empty_reference_periods,
            "normal_required": True,
        },
        "query": {"cohort_id": log.query_cohort_id, "periods": periods},
        "rank_direction": "larger_native_score_is_more_extreme",
        "ties": "conservative_greater_or_equal",
        "assumption": assumption,
        "decisions_or_thresholds": False,
    }
    if fixed_bank is not None:
        result["fixed_bank"] = fixed_bank
    return result


def _reject_json_constant(value: str) -> None:
    raise InputError(f"non-standard JSON numeric constant is not allowed: {value}")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for key, value in pairs:
        if key in output:
            raise InputError(f"duplicate JSON object key is not allowed: {key!r}")
        output[key] = value
    return output


def load_document(path: Path) -> object:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream, parse_constant=_reject_json_constant, object_pairs_hook=_reject_duplicate_keys)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Annotate complete closed native-score periods from one address; writes JSON to stdout."
    )
    parser.add_argument("input", type=Path, metavar="INPUT.json")
    assumptions = parser.add_mutually_exclusive_group()
    assumptions.add_argument(
        "--assume-exchangeable-full-periods",
        action="store_true",
        help=(
            "issue marginal p-values only after external review established exchangeability of complete paths; "
            "the input JSON cannot enable this assumption"
        ),
    )
    assumptions.add_argument(
        "--assume-iid-full-periods",
        action="store_true",
        help="report fixed-bank p-values only for independently justified IID full normal periods",
    )
    parser.add_argument(
        "--calibration-delta", type=float, help="required in IID mode; upper bound on the probability of a bad bank"
    )
    parser.add_argument(
        "--report-level", type=float, help="diagnostic target level in IID mode (default 0.05); no decision is made"
    )
    args = parser.parse_args(argv)
    try:
        document = load_document(args.input)
        output = annotate(
            document,
            reviewed_exchangeable_full_periods=args.assume_exchangeable_full_periods,
            reviewed_iid_full_periods=args.assume_iid_full_periods,
            calibration_delta=args.calibration_delta,
            report_level=args.report_level,
        )
    except UnicodeDecodeError as error:
        parser.exit(2, f"error: input is not valid UTF-8: {error}\n")
    except (InputError, json.JSONDecodeError, OSError) as error:
        parser.exit(2, f"error: {error}\n")
    json.dump(output, sys.stdout, ensure_ascii=False, indent=2, allow_nan=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
