"""Convert a closed forecast schedule and its labels to a LiveFleet replay."""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterator
from contextlib import suppress
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from decimal import MAX_EMAX, MIN_EMIN, ROUND_CEILING, Decimal, Overflow, localcontext
from itertools import groupby
from pathlib import Path
from typing import NamedTuple

from fleetcal.serve import Event, InputError, _json, _load_plan, _read_json

SCHEDULE_FIELDS = {"event_id", "address", "period", "tick", "predicted_at", "target_at", "forecast", "abs_error_limit"}
LABEL_FIELDS = {"event_id", "address", "target_at", "actual", "received_at"}
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


class Timestamp(NamedTuple):
    original: str
    utc: datetime


@dataclass(frozen=True, slots=True)
class Forecast:
    event_id: str
    address: str
    predicted_at: Timestamp
    target_at: Timestamp
    value: Decimal
    limit: Decimal


@dataclass(frozen=True, slots=True)
class Label:
    target_at: Timestamp
    received_at: Timestamp
    loss: int


def _rows(path: Path, fields: set[str]) -> Iterator[tuple[str, dict]]:
    with path.open("rb") as source:
        for line_number, line in enumerate(source, 1):
            where = f"{path}:{line_number}"
            try:
                row = _read_json(line.decode("utf-8-sig" if line_number == 1 else "utf-8"))
                if not isinstance(row, dict) or row.keys() != fields:
                    raise InputError(f"expected exactly {', '.join(sorted(fields))}")
                event_id = row["event_id"]
                if not isinstance(event_id, str) or not event_id.strip():
                    raise InputError("event_id must be a nonempty string")
                event_id.encode("utf-8")
            except (ValueError, ArithmeticError, RecursionError) as error:
                raise InputError(f"{where}: {error}") from error
            yield where, row


def _timestamp(row: dict, field: str, where: str) -> Timestamp:
    value = row[field]
    message = f"{where}: {field} must be an ISO-8601 timestamp with an explicit UTC offset or Z"
    if not isinstance(value, str) or not TIMESTAMP.fullmatch(value) or value.endswith("-00:00"):
        raise InputError(message)
    try:
        return Timestamp(value, datetime.fromisoformat(value).astimezone(UTC))
    except (ValueError, OverflowError) as error:
        raise InputError(message) from error


def _number(row: dict, field: str, where: str) -> Decimal:
    value = row[field]
    if type(value) not in (int, Decimal) or not Decimal(value).is_finite():
        raise InputError(f"{where}: {field} must be a finite JSON number")
    return Decimal(value)


def _exceeds(actual: Decimal, forecast: Decimal, limit: Decimal) -> bool:
    if not limit:
        return actual != forecast
    # Round up in a context that represents the limit exactly, preserving the strict comparison.
    _, digits, exponent = limit.as_tuple()
    with localcontext() as context:
        context.prec = max(len(digits), MIN_EMIN - exponent + 1)
        context.Emin, context.Emax = MIN_EMIN, MAX_EMAX
        context.rounding = ROUND_CEILING
        context.traps[Overflow] = False
        return max(actual, forecast) - min(actual, forecast) > limit


def _schedule(path: Path, addresses: set[str], periods: int, horizon: int) -> dict[tuple[int, int, str], Forecast]:
    schedule = {}
    event_ids = set()
    limits: dict[str, Decimal] = {}
    for where, row in _rows(path, SCHEDULE_FIELDS):
        event_id, address, period, tick = (row[key] for key in ("event_id", "address", "period", "tick"))
        if (
            not isinstance(address, str)
            or address not in addresses
            or type(period) is not int
            or not 1 <= period <= periods
            or type(tick) is not int
            or not 1 <= tick <= horizon
        ):
            raise InputError(f"{where}: address, period or tick is outside the plan")
        slot = (period, tick, address)
        if event_id in event_ids or slot in schedule:
            raise InputError(f"{where}: duplicate event_id or schedule slot")
        predicted_at = _timestamp(row, "predicted_at", where)
        target_at = _timestamp(row, "target_at", where)
        if predicted_at.utc >= target_at.utc:
            raise InputError(f"{where}: predicted_at must precede target_at")
        limit = _number(row, "abs_error_limit", where)
        if limit < 0 or limits.setdefault(address, limit) != limit:
            raise InputError(f"{where}: abs_error_limit must be nonnegative and fixed per address")
        schedule[slot] = Forecast(event_id, address, predicted_at, target_at, _number(row, "forecast", where), limit)
        event_ids.add(event_id)
    expected = len(addresses) * periods * horizon
    if len(schedule) != expected:
        raise InputError(f"{path}: incomplete schedule, found {len(schedule)} of {expected} slots")
    return schedule


def _labels(path: Path, forecasts: dict[str, Forecast]) -> dict[str, Label]:
    labels = {}
    for where, row in _rows(path, LABEL_FIELDS):
        event_id = row["event_id"]
        if event_id not in forecasts or event_id in labels:
            raise InputError(f"{where}: unknown or duplicate label event_id {event_id!r}")
        forecast = forecasts[event_id]
        target_at = _timestamp(row, "target_at", where)
        received_at = _timestamp(row, "received_at", where)
        if row["address"] != forecast.address or target_at.utc != forecast.target_at.utc:
            raise InputError(f"{where}: address and target_at must match the scheduled event")
        if received_at.utc < target_at.utc:
            raise InputError(f"{where}: received_at must be at or after target_at")
        actual = _number(row, "actual", where)
        labels[event_id] = Label(target_at, received_at, int(_exceeds(actual, forecast.value, forecast.limit)))
    if len(labels) != len(forecasts):
        missing = next(event_id for event_id in forecasts if event_id not in labels)
        raise InputError(f"{path}: missing label for {missing!r}")
    return labels


def _past_limit(duration: timedelta, seconds: int) -> bool:
    # Round up so that a fractional second over an integer bound is rejected exactly.
    return duration.days * 86400 + duration.seconds + bool(duration.microseconds) > seconds


def _replay(
    schedule: dict[tuple[int, int, str], Forecast],
    labels: dict[str, Label],
    *,
    max_gap: int | None,
    max_delay: int | None,
) -> Iterator[tuple[Event, dict]]:
    previous_target = ready_at = None
    for (period, tick), slots in groupby(sorted(schedule), key=lambda slot: slot[:2]):
        forecasts = [schedule[slot] for slot in slots]
        target = forecasts[0].target_at.utc
        if any(forecast.target_at.utc != target for forecast in forecasts):
            raise InputError(f"period {period}, tick {tick}: target_at must agree across addresses")
        if previous_target is not None and target <= previous_target:
            raise InputError(f"period {period}, tick {tick}: target_at must strictly increase")
        if previous_target is not None and max_gap is not None and _past_limit(target - previous_target, max_gap):
            raise InputError(f"period {period}, tick {tick}: target_at gap exceeds --max-gap-seconds={max_gap}")
        previous_target = target
        tick_ready = max(labels[forecast.event_id].received_at.utc for forecast in forecasts)
        ready_at = tick_ready if ready_at is None else max(ready_at, tick_ready)
        delay = ready_at - target
        if max_delay is not None and _past_limit(delay, max_delay):
            raise InputError(f"period {period}, tick {tick}: ready_at delay exceeds --max-delay-seconds={max_delay}")
        for forecast in forecasts:
            label = labels[forecast.event_id]
            received = label.received_at.utc
            event = Event(forecast.event_id, forecast.address, period, tick, label.loss)
            yield (
                event,
                {
                    **asdict(event),
                    "predicted_at": forecast.predicted_at.original,
                    "target_at": forecast.target_at.original,
                    "label_target_at": label.target_at.original,
                    "received_at": label.received_at.original,
                    "ready_at": ready_at.isoformat(),
                    "label_delay_seconds": (received - target).total_seconds(),
                    "barrier_wait_seconds": (ready_at - received).total_seconds(),
                    "total_delay_seconds": delay.total_seconds(),
                },
            )


def _write(output: Path, rows: Iterator[tuple[Event, dict]]) -> None:
    output.mkdir()
    created = []
    try:
        events_path, timing_path = output / "events.jsonl", output / "timing.jsonl"
        with events_path.open("x", encoding="utf-8", newline="\n") as events:
            created.append(events_path)
            with timing_path.open("x", encoding="utf-8", newline="\n") as timing:
                created.append(timing_path)
                for event, audit in rows:
                    events.write(_json(asdict(event)) + "\n")
                    timing.write(_json(audit) + "\n")
    except (OSError, ValueError):
        for path in created:
            with suppress(OSError):
                path.unlink()
        with suppress(OSError):
            output.rmdir()
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("plan", type=Path, metavar="PLAN.json")
    parser.add_argument("schedule", type=Path, metavar="SCHEDULE.jsonl")
    parser.add_argument("labels", type=Path, metavar="LABELS.jsonl")
    parser.add_argument("--output", type=Path, required=True, metavar="NEW_DIR")
    parser.add_argument("--max-gap-seconds", type=int, help="maximum time between consecutive targets")
    parser.add_argument("--max-delay-seconds", type=int, help="maximum time from target to fleet readiness")
    args = parser.parse_args(argv)
    if args.max_gap_seconds is not None and args.max_gap_seconds <= 0:
        parser.error("--max-gap-seconds must be a positive integer")
    if args.max_delay_seconds is not None and args.max_delay_seconds < 0:
        parser.error("--max-delay-seconds must be a nonnegative integer")
    try:
        monitor, _, _ = _load_plan(args.plan)
        schedule = _schedule(args.schedule, set(monitor.addresses), monitor._periods, monitor._horizon)
        labels = _labels(args.labels, {forecast.event_id: forecast for forecast in schedule.values()})
        rows = _replay(schedule, labels, max_gap=args.max_gap_seconds, max_delay=args.max_delay_seconds)
        _write(args.output, rows)
    except (OSError, ValueError, ArithmeticError) as error:
        parser.exit(2, f"error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
