"""Run a finite LiveFleet plan against JSONL, with a durable SQLite event log."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sqlite3
import sys
from contextlib import ExitStack, closing
from dataclasses import asdict, dataclass
from decimal import Decimal
from fractions import Fraction
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import BinaryIO

from fleetcal.annotate import InputError, _reject_duplicate_keys, _reject_json_constant
from fleetcal.live import LiveFleet

APPLICATION_ID = 0x464C434C  # FLCL
STATE_VERSION = 1
SQLITE_MAX_INT = 2**63 - 1
SCHEMA = {
    "plan": """CREATE TABLE plan (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        specification TEXT NOT NULL,
        runtime TEXT NOT NULL,
        event_count INTEGER NOT NULL CHECK (event_count >= 0),
        digest TEXT NOT NULL
    ) STRICT""",
    "events": """CREATE TABLE events (
        sequence INTEGER PRIMARY KEY CHECK (sequence > 0),
        event_id TEXT NOT NULL UNIQUE,
        address TEXT NOT NULL,
        period INTEGER NOT NULL CHECK (period > 0),
        tick INTEGER NOT NULL CHECK (tick > 0),
        loss INTEGER NOT NULL CHECK (loss IN (0, 1)),
        reading TEXT NOT NULL,
        UNIQUE (address, period, tick)
    ) STRICT""",
}


class StateError(ValueError):
    """A state file cannot be used with this plan and runtime."""


class OutputError(OSError):
    """The output stream failed after a decision could have been committed."""


def _json(value: object) -> str:
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def _read_json(text: str) -> object:
    return json.loads(
        text, parse_float=Decimal, object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_json_constant
    )


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _runtime(has_bank: bool) -> str:
    modules = ["serve.py", "live.py", "risk.py", "online.py", "incidents.py"]
    if has_bank:
        modules.append("native.py")
    try:
        installed_version = version("fleetcal")
    except PackageNotFoundError:
        installed_version = None
    return _json(
        {
            "python": [platform.python_implementation(), platform.python_version()],
            "platform": [platform.system(), platform.machine()],
            "fleetcal_distribution": installed_version,
            "packages": {name: version(name) for name in ("numpy", "scipy", "river")},
            "sources": {
                name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in modules
            },
        }
    )


def _validate_bits(bits: object) -> None:
    if not isinstance(bits, list) or any(type(bit) is not int or bit not in (0, 1) for bit in bits):
        raise InputError("reference and calibration paths must be arrays of JSON integers 0 or 1")


def _validate_sqlite_count(name: str, value: object) -> None:
    if type(value) is not int or not 1 <= value <= SQLITE_MAX_INT:
        raise InputError(f"{name} must be a positive JSON integer representable in SQLite")


def _load_plan(path: Path) -> tuple[LiveFleet, str, str]:
    try:
        plan = _read_json(path.read_text(encoding="utf-8-sig"))
        if not isinstance(plan, dict) or "references" not in plan:
            raise InputError("plan must be a JSON object with references and optional LiveFleet settings")
        references = plan["references"]
        if not isinstance(references, dict):
            raise InputError("references must be a JSON object keyed by address")
        for bits in references.values():
            _validate_bits(bits)
        bank = plan.get("calibration_periods")
        if bank is not None:
            if not isinstance(bank, dict) or any(not isinstance(paths, list) for paths in bank.values()):
                raise InputError("calibration_periods must map addresses to arrays of paths")
            for paths in bank.values():
                for bits in paths:
                    _validate_bits(bits)

        options = dict(sorted(plan.items()))
        options["references"] = dict(sorted(references.items()))
        for name in ("periods", "horizon"):
            if name in plan:
                _validate_sqlite_count(name, plan[name])
        for name in ("fleet_budget", "fdr", "delta"):
            if name not in plan:
                continue
            number = plan[name]
            if type(number) not in (int, Decimal) or not 0 <= number < 1:
                raise InputError(f"{name} must be a JSON number in [0, 1)")
            if name == "delta":
                options[name] = float(number or 0)
                if number > 0 and not 0 < options[name] < 1:
                    raise InputError("delta rounds outside (0, 1) in LiveFleet's floating-point representation")
            else:
                if number < sys.float_info.min:
                    raise InputError(f"{name} must be a positive normal probability")
                options[name] = Fraction(number)
            # Compare exact values in state identity, independent of their JSON spelling.
            plan[name] = number.as_integer_ratio()
        monitor = LiveFleet(**options)
        # Reject escaped lone surrogates even in a detector plan that never uses the address.
        json.dumps(plan, ensure_ascii=False, allow_nan=False).encode("utf-8")
        specification = _json(plan)
    except (ValueError, TypeError, RecursionError, ArithmeticError) as error:
        raise InputError(f"{path}: {error}") from error
    return monitor, specification, _runtime(bank is not None)


@dataclass(frozen=True, slots=True)
class Event:
    event_id: str
    address: str
    period: int
    tick: int
    loss: int

    @classmethod
    def parse(cls, line: bytes, *, first: bool) -> Event:
        row = _read_json(line.decode("utf-8-sig" if first else "utf-8"))
        if not isinstance(row, dict) or row.keys() != {"event_id", "address", "period", "tick", "loss"}:
            raise InputError("event must contain exactly event_id, address, period, tick and loss")
        for field in ("event_id", "address"):
            if not isinstance(row[field], str):
                raise InputError(f"{field} must be a JSON string")
            row[field].encode("utf-8")
        if not row["event_id"].strip():
            raise InputError("event_id must not be empty or whitespace")
        for field in ("period", "tick"):
            _validate_sqlite_count(field, row[field])
        if type(row["loss"]) is not int or row["loss"] not in (0, 1):
            raise InputError("loss must be the JSON integer 0 or 1")
        return cls(**row)

    def reading(self, monitor: LiveFleet) -> str:
        reading = monitor.update(self.address, self.loss, period=self.period, tick=self.tick)
        return _json({**asdict(reading), "event_id": self.event_id})


def _reserve(path: Path) -> bool:
    """Distinguish a newly allocated file from an existing empty or foreign file."""
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return False
    os.close(fd)
    return True


class State:
    def __init__(
        self,
        db: sqlite3.Connection,
        monitor: LiveFleet,
        specification: str,
        runtime: str,
        *,
        new: bool,
        read_only: bool,
    ) -> None:
        self.db = db
        self.monitor = monitor
        self.event_count = 0
        self.digest = _digest(_json([specification, runtime]))

        db.execute("PRAGMA trusted_schema = OFF")
        if not read_only:
            db.execute("PRAGMA synchronous = FULL")
            # Keep the SQLite lock across per-event commits and while waiting on stdin.
            db.execute("PRAGMA locking_mode = EXCLUSIVE")
        db.execute("BEGIN" if read_only else "BEGIN EXCLUSIVE")
        if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
            raise StateError("state requires SQLite DELETE journal mode")

        if new:
            db.execute(f"PRAGMA application_id = {APPLICATION_ID}")
            db.execute(f"PRAGMA user_version = {STATE_VERSION}")
            for statement in SCHEMA.values():
                db.execute(statement)
            db.execute("INSERT INTO plan VALUES (1, ?, ?, 0, ?)", (specification, runtime, self.digest))
        else:
            self._restore(specification, runtime)
        if not read_only:
            db.execute("COMMIT")

    def _restore(self, specification: str, runtime: str) -> None:
        db = self.db
        if db.execute("PRAGMA application_id").fetchone() != (APPLICATION_ID,):
            raise StateError("file is not an initialized fleetcal state")
        if db.execute("PRAGMA user_version").fetchone() != (STATE_VERSION,):
            raise StateError("incompatible fleetcal state format version")
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise StateError("SQLite integrity check failed")
        schema = dict(db.execute("SELECT name, sql FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*'"))
        if schema != SCHEMA:
            raise StateError("unexpected SQLite state schema")
        records = db.execute("SELECT id, specification, runtime, event_count, digest FROM plan").fetchall()
        if len(records) != 1 or records[0][0] != 1:
            raise StateError("missing or invalid state metadata")
        _, stored_plan, stored_runtime, count, digest = records[0]
        if specification != stored_plan:
            raise StateError("plan does not match the initialized state")
        if runtime != stored_runtime:
            raise StateError("runtime version does not match the initialized state")

        rows = db.execute(
            "SELECT sequence, event_id, address, period, tick, loss, reading FROM events ORDER BY sequence"
        )
        for sequence, event_id, address, period, tick, loss, stored in rows:
            if sequence != self.event_count + 1:
                raise StateError(f"state event sequence is broken at row {sequence}")
            try:
                computed = Event(event_id, address, period, tick, loss).reading(self.monitor)
            except (ValueError, ArithmeticError) as error:
                raise StateError(f"state replay failed at row {sequence}: {error}") from error
            if computed != stored:
                raise StateError(f"state decision differs from replay at row {sequence}")
            self.event_count = sequence
            self.digest = _digest(self.digest + computed)
        if (self.event_count, self.digest) != (count, digest):
            raise StateError("state event count or digest differs from replay")

    def accept(self, event: Event) -> str:
        db = self.db
        saved = db.execute(
            "SELECT address, period, tick, loss, reading FROM events WHERE event_id = ?", (event.event_id,)
        ).fetchone()
        if saved is not None:
            address, period, tick, loss, reading = saved
            if (address, period, tick, loss) != (event.address, event.period, event.tick, event.loss):
                raise InputError(f"event_id {event.event_id!r} already belongs to a different fact")
            replay = json.loads(reading)
            replay["alert"] = False
            replay["duplicate"] = True
            return _json(replay)

        saved_id = db.execute(
            "SELECT event_id FROM events WHERE address = ? AND period = ? AND tick = ?",
            (event.address, event.period, event.tick),
        ).fetchone()
        if saved_id is not None:
            raise InputError(f"address, period and tick already belong to event_id {saved_id[0]!r}")

        reading = event.reading(self.monitor)
        sequence = self.event_count + 1
        digest = _digest(self.digest + reading)
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?)",
            (sequence, event.event_id, event.address, event.period, event.tick, event.loss, reading),
        )
        db.execute("UPDATE plan SET event_count = ?, digest = ? WHERE id = 1", (sequence, digest))
        db.execute("COMMIT")
        self.event_count, self.digest = sequence, digest
        return reading


def _emit(line: str) -> None:
    try:
        print(line, flush=True)
    except OSError as error:
        raise OutputError(f"stdout failed: {error}. Recover saved decisions with --dump.") from error


def _consume(source: BinaryIO, label: str, state: State) -> None:
    for number, line in enumerate(source, start=1):
        try:
            reading = state.accept(Event.parse(line, first=number == 1))
        except (ValueError, RecursionError, ArithmeticError) as error:
            raise InputError(f"{label}:{number}: {error}") from error
        _emit(reading)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("plan", type=Path, metavar="PLAN.json")
    parser.add_argument("events", nargs="?", metavar="EVENTS.jsonl", help="use - for UTF-8 stdin")
    parser.add_argument("--state", required=True, type=Path, metavar="FILE.sqlite")
    parser.add_argument("--dump", action="store_true", help="export saved original decisions without ingesting events")
    args = parser.parse_args(argv)
    if args.dump == (args.events is not None):
        parser.error("specify either EVENTS.jsonl or --dump")

    try:
        monitor, specification, runtime = _load_plan(args.plan)
        with ExitStack() as stack:
            source = None
            if not args.dump:
                source = sys.stdin.buffer if args.events == "-" else stack.enter_context(Path(args.events).open("rb"))
            path = args.state.resolve()
            new = not args.dump and _reserve(path)
            if not new and path.stat().st_size == 0:
                raise StateError("file is not an initialized fleetcal state (empty file)")
            mode = "ro" if args.dump else "rw"
            connection = sqlite3.connect(f"{path.as_uri()}?mode={mode}", uri=True, timeout=0, isolation_level=None)
            db = stack.enter_context(closing(connection))
            state = State(db, monitor, specification, runtime, new=new, read_only=args.dump)
            if source is None:
                for (reading,) in db.execute("SELECT reading FROM events ORDER BY sequence"):
                    _emit(reading)
            else:
                _consume(source, "<stdin>" if args.events == "-" else args.events, state)
    except OutputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except (StateError, sqlite3.Error) as error:
        message = str(error)
        if args.dump and getattr(error, "sqlite_errorcode", None) == sqlite3.SQLITE_READONLY_ROLLBACK:
            message = (
                "SQLite must roll back an interrupted transaction. Keep the state file and its -journal together. "
                "Run once in write mode with the same plan and state and an empty EVENTS.jsonl, then retry --dump."
            )
        parser.exit(2, f"error: {args.state}: {message}\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"error: {error}\n")
    return 0


if __name__ == "__main__":
    status = main()
    if status == 1:
        # Avoid a second flush to a broken pipe during interpreter shutdown.
        with open(os.devnull, "wb") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
    raise SystemExit(status)
