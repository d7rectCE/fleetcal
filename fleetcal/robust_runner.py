"""Run one predeclared RobustMarkovMonitor period with a local, replayable SQLite journal."""

import argparse
import hashlib
import json
import os
import platform
import sqlite3
import sys
from contextlib import ExitStack, closing
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from tempfile import TemporaryDirectory

from .annotate_markov import _object
from .annotate_robust import as_json
from .markov import _bit, _integer, _labels, _text
from .robust_markov import RobustMarkovMonitor

_APP = 0x524D4B56  # RMKV
_FORMAT = 1
_RIVER = "0.26.1"
_SCHEMA = {
    "period": """CREATE TABLE period (
        id INTEGER PRIMARY KEY CHECK(id=1),
        plan TEXT NOT NULL, runtime TEXT NOT NULL,
        compact INTEGER NOT NULL CHECK(compact IN (0,1)),
        closed INTEGER NOT NULL CHECK(closed IN (0,1)),
        n INTEGER NOT NULL CHECK(n>=0), digest TEXT NOT NULL
    ) STRICT""",
    "events": """CREATE TABLE events (
        seq INTEGER PRIMARY KEY CHECK(seq>0),
        address TEXT NOT NULL, tick INTEGER NOT NULL CHECK(tick>0), fact_id TEXT NOT NULL,
        fact TEXT NOT NULL, decision TEXT NOT NULL,
        UNIQUE(address,tick), UNIQUE(address,fact_id)
    ) STRICT""",
}


def _json(obj):
    # _object parses JSON decimals as Decimal. A decimal plan probability
    # and its exact text representation have the same meaning in the core.
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False, default=str)


def _chain(*parts):
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _runtime(river):
    modules = (
        "robust_runner.py",
        "robust_markov.py",
        "annotate_robust.py",
        "_markov_transfer.py",
        "markov.py",
        "_markov_exact.py",
        "annotate_markov.py",
    )
    packages = {name: version(name) for name in ("river", "numpy", "scipy")} if river else {}
    if river and packages["river"] != _RIVER:
        raise ValueError(f"local detectors require river=={_RIVER}")
    return _json(
        {
            "python": [platform.python_implementation(), platform.python_version()],
            "system": [platform.system(), platform.machine()],
            "sqlite": sqlite3.sqlite_version,
            "packages": packages,
            "modules": {
                name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in modules
            },
        }
    )


def _detectors(names):
    if not names:
        return {}
    from river import drift

    factories = {
        "adwin": drift.ADWIN,
        "ddm": drift.binary.DDM,
        "ph": lambda: drift.PageHinkley(mode="up", threshold=8, delta=0.01),
    }
    return {name: factories[name]() for name in names}


class _Period:
    """The monitor and the detectors are rebuilt from committed facts on each open."""

    def __init__(self, path):
        plan = _object(path.read_text(encoding="utf-8-sig"))
        self.plan = _json(plan)
        river = _labels(plan.pop("river", ()), "river detector")
        if not set(river) <= {"adwin", "ddm", "ph"}:
            raise ValueError("river accepts only adwin, ddm and ph")
        external = _labels(plan.get("sources", ()), "external source")
        if any(name.strip().casefold() in river for name in external):
            raise ValueError("a local River detector cannot be an external source")
        self.sources = frozenset(external)
        plan["sources"] = (*external, *river)
        self.monitor = RobustMarkovMonitor(**plan)
        self.runtime = _runtime(river)
        self.horizon = plan.get("horizon", 720)
        self.banks = {name: _detectors(river) for name in plan["references"]}
        self.ticks = dict.fromkeys(self.banks, 0)

    def parse(self, line):
        row = _object(line)
        if set(row) - {"flags"} != {"address", "tick", "fact_id", "error"}:
            raise ValueError("expected address, tick, fact_id, error and optionally flags")
        address = _text(row["address"], "address")
        if address not in self.banks:
            raise ValueError("undeclared address")
        _text(row["fact_id"], "fact_id")
        if not 1 <= _integer(row["tick"], "tick") <= self.horizon:
            raise ValueError("tick outside the period")
        _bit(row["error"])
        row["flags"] = _labels(row.get("flags", ()), "flag")
        if not self.sources.issuperset(row["flags"]):
            raise ValueError("only declared external flags may be supplied")
        return row

    def apply(self, row, compact):
        address, tick, bit = row["address"], row["tick"], row["error"]
        if tick != self.ticks[address] + 1:
            raise ValueError(f"expected tick {self.ticks[address] + 1} for {address!r}")
        # River performs its own resets on the update after each detection.
        # Neither an alert nor another detector's flag affects these instances.
        hits = []
        for name, detector in self.banks[address].items():
            detector.update(bit)
            if detector.drift_detected:
                hits.append(name)
        reading = self.monitor.update(address, tick, row["fact_id"], bit, (*row["flags"], *hits))
        self.ticks[address] = tick
        data = json.loads(as_json(reading, compact=compact))
        data.update(input_flags=row["flags"], river_flags=hits, duplicate=False)
        return _json(data)


def _begin(db, readonly):
    db.execute("PRAGMA trusted_schema = OFF")
    if not readonly:
        db.execute("PRAGMA synchronous = FULL")
        if db.execute("PRAGMA locking_mode = EXCLUSIVE").fetchone() != ("exclusive",):
            raise ValueError("cannot acquire exclusive locking mode")
    # Keep the writer lock between commits, including while waiting for stdin.
    db.execute("BEGIN" if readonly else "BEGIN EXCLUSIVE")
    if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
        raise ValueError("expected a local SQLite DELETE journal")


def _initialize(path, period, compact):
    if path.exists():
        return
    if any(Path(str(path) + suffix).exists() for suffix in ("-journal", "-wal", "-shm")):
        raise ValueError("orphaned SQLite side files, restore the original state")
    # Never publish a zero-length reservation. An interrupted initialization
    # leaves either no target or a complete database with a pinned plan.
    with TemporaryDirectory(prefix=".robust-", dir=path.parent) as directory:
        pending = Path(directory) / "ready.sqlite"
        with closing(sqlite3.connect(pending, isolation_level=None, timeout=0)) as db:
            _begin(db, False)
            db.execute(f"PRAGMA application_id={_APP}")
            db.execute(f"PRAGMA user_version={_FORMAT}")
            for statement in _SCHEMA.values():
                db.execute(statement)
            digest = _chain(period.plan, period.runtime, str(int(compact)))
            db.execute("INSERT INTO period VALUES(1,?,?,?,0,0,?)", (period.plan, period.runtime, compact, digest))
            db.execute("COMMIT")
        try:
            path.hardlink_to(pending)
        except FileExistsError:
            # A concurrent initializer won. Lock and authenticate its plan below.
            pass


class _Journal:
    def __init__(self, db, period, *, readonly, compact):
        self.db = db
        self.period = period
        _begin(db, readonly)
        if (
            db.execute("PRAGMA application_id").fetchone() != (_APP,)
            or db.execute("PRAGMA user_version").fetchone() != (_FORMAT,)
            or db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
            or dict(db.execute("SELECT name,sql FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*'")) != _SCHEMA
        ):
            raise ValueError("invalid or incompatible robust journal")
        records = db.execute("SELECT id,plan,runtime,compact,closed,n,digest FROM period").fetchall()
        if len(records) != 1 or records[0][0] != 1:
            raise ValueError("invalid journal metadata")
        _, plan, runtime, style, self.closed, n, digest = records[0]
        if (plan, runtime) != (period.plan, period.runtime):
            raise ValueError("plan or runtime differs from this journal")
        if compact and not style:
            raise ValueError("journal initialized without --compact")
        self.compact = bool(style)
        self.digest = _chain(plan, runtime, str(style))
        self.n = 0
        for seq, addr, tick, uid, raw, result in db.execute(
            "SELECT seq,address,tick,fact_id,fact,decision FROM events ORDER BY seq"
        ):
            row = period.parse(raw)
            if (
                seq != self.n + 1
                or (addr, tick, uid) != (row["address"], row["tick"], row["fact_id"])
                or raw != _json(row)
                or result != period.apply(row, self.compact)
            ):
                raise ValueError(f"journal replay mismatch at row {seq}")
            self.digest = _chain(self.digest, raw, result)
            self.n = seq
        if self.closed:
            period.monitor.close()
            self.digest = _chain(self.digest, "closed")
        if (self.n, self.digest) != (n, digest):
            raise ValueError("incomplete or modified journal")
        if not readonly:
            db.execute("COMMIT")

    def accept(self, line):
        row = self.period.parse(line)
        raw = _json(row)
        address, tick, uid = row["address"], row["tick"], row["fact_id"]
        # Two unique-index lookups, without scanning large decision payloads
        # from other ticks. Equality of the canonical fact also compares tick.
        previous = self.db.execute(
            "SELECT fact,decision FROM events WHERE address=? AND fact_id=?", (address, uid)
        ).fetchone()
        if previous:
            if previous[0] != raw:
                raise ValueError("conflicting fact_id for this address")
            reply = json.loads(previous[1])
            reply.update(duplicate=True, status="duplicate", alert=False, would_alert=False)
            return _json(reply)
        if self.db.execute("SELECT 1 FROM events WHERE address=? AND tick=?", (address, tick)).fetchone():
            raise ValueError("conflicting tick for this address")
        if self.closed:
            raise ValueError("period is closed")

        # Abort the entire session on any exception. In-memory detector
        # updates must never be reused after a failed transaction or write.
        self.db.execute("BEGIN IMMEDIATE")
        result = self.period.apply(row, self.compact)
        digest = _chain(self.digest, raw, result)
        self.db.execute("INSERT INTO events VALUES(?,?,?,?,?,?)", (self.n + 1, address, tick, uid, raw, result))
        self.db.execute("UPDATE period SET n=?,digest=? WHERE id=1", (self.n + 1, digest))
        self.db.execute("COMMIT")
        self.n += 1
        self.digest = digest
        return result

    def close(self):
        if not self.closed:
            self.period.monitor.close()
            digest = _chain(self.digest, "closed")
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("UPDATE period SET closed=1,digest=? WHERE id=1", (digest,))
            self.db.execute("COMMIT")
            self.closed = True
            self.digest = digest


class _OutputError(OSError):
    pass


def _emit(line):
    data = (line + "\n").encode("utf-8")
    try:
        if sys.stdout.buffer.write(data) != len(data):
            raise OSError("short stdout write")
        sys.stdout.buffer.flush()
    except OSError as exc:
        raise _OutputError(f"stdout failed: {exc}. Recover original decisions with --dump.") from exc


def _run(args):
    period = _Period(args.plan)
    path = args.state.resolve()
    with ExitStack() as stack:
        source = None
        if args.events is not None:
            source = sys.stdin.buffer if args.events == "-" else stack.enter_context(Path(args.events).open("rb"))
            _initialize(path, period, args.compact)
        if not path.stat().st_size:
            raise ValueError("empty database, restore a valid journal or choose a new path")
        mode = "ro" if args.dump else "rw"
        db = stack.enter_context(
            closing(sqlite3.connect(f"{path.as_uri()}?mode={mode}", uri=True, isolation_level=None, timeout=0))
        )
        journal = _Journal(db, period, readonly=args.dump, compact=args.compact)
        if args.dump:
            for (decision,) in db.execute("SELECT decision FROM events ORDER BY seq"):
                _emit(decision)
            return
        if source is not None:
            for number, line in enumerate(source, 1):
                try:
                    output = journal.accept(line.decode("utf-8-sig" if number == 1 else "utf-8"))
                except (ValueError, TypeError, ArithmeticError, RecursionError) as exc:
                    raise ValueError(f"line {number}: {exc}") from exc
                _emit(output)
        if args.close:
            journal.close()


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("plan", type=Path, metavar="PLAN.json")
    cli.add_argument("events", nargs="?", metavar="FACTS.jsonl", help="file or - for stdin")
    cli.add_argument("--state", required=True, type=Path, metavar="FILE.sqlite")
    cli.add_argument("--compact", action="store_true", help="store and emit rounded values from initialization onward")
    action = cli.add_mutually_exclusive_group()
    action.add_argument("--close", action="store_true", help="require a complete period and seal the journal")
    action.add_argument("--dump", action="store_true", help="replay and export original committed decisions")
    args = cli.parse_intermixed_args(argv)
    if args.dump and args.events is not None:
        cli.error("--dump does not accept events")
    if not (args.dump or args.close) and args.events is None:
        args.events = "-"
    try:
        _run(args)
    except _OutputError as exc:
        print(f"robust_runner: {exc}", file=sys.stderr)
        return 1
    except sqlite3.Error as exc:
        message = str(exc)
        if args.dump and getattr(exc, "sqlite_errorcode", None) == sqlite3.SQLITE_READONLY_ROLLBACK:
            message = (
                "SQLite needs to roll back an interrupted transaction. Keep the database and -journal together, "
                "run once with the same plan, state and an empty facts file in write mode, then retry --dump."
            )
        print(f"robust_runner: {args.state}: {message}", file=sys.stderr)
        return 2
    except (
        OSError,
        ValueError,
        TypeError,
        ArithmeticError,
        RecursionError,
        PackageNotFoundError,
    ) as exc:
        print(f"robust_runner: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    status = main()
    if status == 1:
        # Suppress the interpreter's second flush to a broken stdout pipe.
        with open(os.devnull, "wb") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
    raise SystemExit(status)
