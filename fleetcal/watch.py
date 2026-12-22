"""Paired forecasts to recurrent decisions, in actual receipt order.

python -m fleetcal.watch PLAN.json FACTS.jsonl --state FILE.sqlite [--summary]
Use '-' for streaming stdin. Re-submit the same facts after a crash. --dump
recovers original decisions, which consumers must deduplicate by id.
Plans with external_flags=true require a boolean flag on every fact.
"""

import argparse
import hashlib
import json
import math
import os
import sqlite3
import sys
from contextlib import ExitStack, closing
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from fleetcal.agreement import AgreementMonitor
from fleetcal.annotate import _reject_duplicate_keys, _reject_json_constant
from fleetcal.guarded import GuardedMonitor
from fleetcal.recurrent import RecurrentMonitor
from fleetcal.serve import _digest, _json, _runtime
from fleetcal.shadow import _timestamp
from fleetcal.transition import TransitionMonitor

REQUIRED = {"address", "id", "predicted_at", "observed_at", "received_at", "candidate", "control", "actual"}
OPTIONAL = {"feature_received", "index", "delay_seconds", "arrival_hour"}
MODULES = ("watch", "shadow", "episodes", "recurrent", "paired")
APP_ID = 0x46504352


def average_loss(prediction, actual, scale):
    error = abs(prediction - actual)
    return 1.0 if error >= scale else error / scale


def signed_loss(prediction, actual, scale):
    error = prediction - actual
    if abs(error) >= scale:
        return 1.0 if error > 0 else -1.0
    return error / scale


def read_json(line):
    row = json.loads(line, object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_json_constant)
    if not isinstance(row, dict):
        raise TypeError("JSON object required")
    return row


class Stream:
    def __init__(self, path):
        plan = read_json(path.read_text(encoding="utf-8-sig"))
        self.plan = _json(plan)
        self.scale = plan.pop("scale")
        if type(self.scale) not in (int, float) or not 0 < self.scale or not math.isfinite(self.scale):
            raise ValueError("scale must be a positive finite absolute-error cap")
        if "references" in plan or "ddm" in plan.get("detectors", []):
            raise ValueError("paired clipped losses require a pair and continuous detectors")
        self.external_flags = plan.pop("external_flags", False)
        if type(self.external_flags) is not bool:
            raise ValueError("external_flags must be a boolean")
        if plan.get("mode", "flags") == "flags" and not (plan.get("detectors") or self.external_flags):
            raise ValueError("flags mode needs at least one detector or external_flags=true in the plan")
        self.guard_target = None
        self.agreement_recovery = False
        modules = MODULES
        if "guard_mode" in plan:
            guard_mode = plan.pop("guard_mode")
            if guard_mode in ("agreement", "transition"):
                if "guard_limit" in plan or not {"agreement_limit", "loss_limit"} <= plan.keys():
                    raise ValueError(
                        f"{guard_mode} guard_mode requires agreement_limit and loss_limit without guard_limit"
                    )
                self.agreement_recovery = True
                modules += ("agreement",)
                if guard_mode == "transition":
                    self.monitor = TransitionMonitor(**plan)
                    modules += ("transition",)
                else:
                    self.monitor = AgreementMonitor(**plan)
            elif guard_mode in ("bias", "contrast"):
                if "guard_limit" not in plan:
                    raise ValueError("guard_mode requires guard_limit")
                self.guard_target = "actual" if guard_mode == "bias" else "control"
                self.monitor = GuardedMonitor(**plan)
                modules += ("guarded",)
            else:
                raise ValueError("guard_mode must be bias, contrast, agreement or transition")
        else:
            if "guard_limit" in plan:
                raise ValueError("guard_limit requires guard_mode")
            self.monitor = RecurrentMonitor(**plan)
        self.counts = dict.fromkeys(plan["addresses"], 0)
        self.last = None
        self.releases = self.flag_count = self.recoveries = self.duplicates = self.count = 0
        self.digest = _digest(
            self.plan
            + _runtime(False)
            + "".join(
                hashlib.sha256(Path(__file__).with_name(name + ".py").read_bytes()).hexdigest() for name in modules
            )
        )
        self.start = self.digest

    def apply(self, row):
        if self.external_flags:
            if type(row.get("flag")) is not bool:
                raise ValueError("external_flags requires a boolean flag on every fact")
            flag = row["flag"]
            fields = row.keys() - {"flag"}
        else:
            if "flag" in row:
                raise ValueError("flag requires external_flags=true in the plan")
            flag = False
            fields = row.keys()
        if not REQUIRED <= fields <= REQUIRED | OPTIONAL:
            raise ValueError(
                "expected id/address, predicted_at, observed_at, received_at, candidate, control and actual"
            )
        key = row["address"]
        if not isinstance(key, str) or key not in self.counts:
            raise ValueError("address outside fixed fleet")
        if not isinstance(row["id"], str) or not row["id"].strip():
            raise ValueError("id must be a nonempty string unique across the plan")
        predicted, actual, received = [
            _timestamp(row, k, "event").utc for k in ("predicted_at", "observed_at", "received_at")
        ]
        if not predicted < actual <= received or (self.last is not None and received < self.last):
            raise ValueError("expected predicted_at < observed_at <= received_at and chronological receipt order")
        if "feature_received" in row and _timestamp(row, "feature_received", "event").utc > predicted:
            raise ValueError("feature unavailable at forecast time")
        for field in ("control", "candidate", "actual"):
            if type(row[field]) not in (int, float) or not math.isfinite(row[field]):
                raise ValueError("predictions and actual value must be finite JSON numbers")
        y = average_loss(row["candidate"], row["actual"], self.scale)
        c = average_loss(row["control"], row["actual"], self.scale)
        tick = self.counts[key] + 1
        if self.agreement_recovery:
            spread = average_loss(row["candidate"], row["control"], self.scale)
            r = self.monitor.update(key, y, c, tick=tick, flag=flag, spread=spread)
        elif self.guard_target is None:
            r = self.monitor.update(key, y, c, tick=tick, flag=flag)
        else:
            guard = signed_loss(row["candidate"], row[self.guard_target], self.scale)
            r = self.monitor.update(key, y, c, tick=tick, flag=flag, guard=guard)
        self.counts[key] += 1
        self.count += 1
        self.last = received
        self.releases += int(r.alert)
        self.recoveries += int(r.recovered)
        self.flag_count += len(r.flags)
        output = _json(
            {
                **asdict(r),
                "id": row["id"],
                "observed_at": row["observed_at"],
                "received_at": row["received_at"],
                "delay_seconds": (received - actual).total_seconds(),
                "loss": y,
                "control_loss": c,
            }
        )
        self.digest = _digest(self.digest + _json(row) + output)
        return actual.isoformat(), output

    def summary(self):
        return {
            "events": self.count,
            "counts": self.counts,
            "releases": self.releases,
            "flags": self.flag_count,
            "recoveries": self.recoveries,
            "duplicates": self.duplicates,
            "complete": self.monitor.complete,
        }


def open_state(db, stream, new, readonly):
    db.execute("PRAGMA trusted_schema=OFF")
    if not readonly:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA locking_mode=EXCLUSIVE")
    db.execute("BEGIN" if readonly else "BEGIN EXCLUSIVE")
    if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
        raise ValueError("expected local SQLite DELETE journal")
    if new:
        db.execute(f"PRAGMA application_id={APP_ID}")
        db.execute(
            "CREATE TABLE metadata (id INTEGER PRIMARY KEY CHECK(id=1), plan TEXT, n INTEGER, digest TEXT) STRICT"
        )
        db.execute(
            "CREATE TABLE ledger (seq INTEGER PRIMARY KEY, uid TEXT UNIQUE, address TEXT, observed TEXT, raw TEXT, result TEXT, UNIQUE(address,observed)) STRICT"
        )
        db.execute("INSERT INTO metadata VALUES (1,?,?,?)", (stream.start, 0, stream.digest))
    else:
        if db.execute("PRAGMA application_id").fetchone() != (APP_ID,) or db.execute(
            "PRAGMA integrity_check"
        ).fetchall() != [("ok",)]:
            raise ValueError("invalid recurrent stream database")
        if db.execute("SELECT plan FROM metadata").fetchall() != [(stream.start,)]:
            raise ValueError("plan or implementation changed")
        for seq, uid, key, obs, raw, output in db.execute(
            "SELECT seq,uid,address,observed,raw,result FROM ledger ORDER BY seq"
        ):
            row = read_json(raw)
            if (
                seq != stream.count + 1
                or (uid, key) != (row["id"], row["address"])
                or stream.apply(row) != (obs, output)
            ):
                raise ValueError(f"replay mismatch, row {seq}")
        if db.execute("SELECT n,digest FROM metadata").fetchall() != [(stream.count, stream.digest)]:
            raise ValueError("journal is incomplete or changed")
    if not readonly:
        db.execute("COMMIT")


def accept(db, stream, row):
    raw = _json(row)
    uid = row["id"]
    if not isinstance(uid, str):
        raise TypeError("id must be a string")
    prior = db.execute("SELECT raw,result FROM ledger WHERE uid=?", (uid,)).fetchone()
    if prior is not None:
        if prior[0] != raw:
            raise ValueError(f"conflicting id {uid!r}")
        stream.duplicates += 1
        return _json(
            {**json.loads(prior[1]), "alert": False, "recovered": False, "status": "duplicate", "duplicate": True}
        )
    obs = _timestamp(row, "observed_at", "event").utc.isoformat()
    if db.execute("SELECT 1 FROM ledger WHERE address=? AND observed=?", (row["address"], obs)).fetchone():
        raise ValueError("observation already has a different id")
    obs, output = stream.apply(row)
    db.execute("BEGIN IMMEDIATE")
    db.execute("INSERT INTO ledger VALUES (?,?,?,?,?,?)", (stream.count, uid, row["address"], obs, raw, output))
    db.execute("UPDATE metadata SET n=?,digest=? WHERE id=1", (stream.count, stream.digest))
    db.execute("COMMIT")
    return output


def initialize_state(file, stream):
    if file.exists():
        return
    with TemporaryDirectory(prefix=".fleetcal-watch-", dir=file.parent) as directory:
        pending = Path(directory) / "state.sqlite"
        with closing(sqlite3.connect(pending, timeout=0, isolation_level=None)) as db:
            open_state(db, stream, new=True, readonly=False)
        # Publish only a committed database, and let SQLite arbitrate subsequent writers.
        try:
            file.hardlink_to(pending)
        except FileExistsError:
            pass


def emit(result):
    try:
        print(result, flush=True)
    except OSError:
        # Discard any buffered stdout bytes when Python flushes again on exit.
        with open(os.devnull, "wb") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
        raise


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("plan", type=Path)
    cli.add_argument("events", nargs="?", help="JSONL file, or - for stdin")
    cli.add_argument("--state", required=True, type=Path)
    cli.add_argument("--summary", action="store_true", help="emit one JSON aggregate over the entire journal")
    cli.add_argument("--dump", action="store_true", help="read original decisions from a stopped writer")
    args = cli.parse_args(argv)
    if args.dump == (args.events is not None):
        cli.error("specify either events or --dump")
    number = 0
    try:
        stream = Stream(args.plan)
        with ExitStack() as stack:
            if not args.dump:
                source = sys.stdin.buffer if args.events == "-" else stack.enter_context(Path(args.events).open("rb"))
            file = args.state.resolve()
            if not args.dump:
                initialize_state(file, stream)
            mode = "ro" if args.dump else "rw"
            db = stack.enter_context(
                closing(sqlite3.connect(f"{file.as_uri()}?mode={mode}", uri=True, timeout=0, isolation_level=None))
            )
            open_state(db, stream, new=False, readonly=args.dump)
            if args.dump:
                if not args.summary:
                    for (result,) in db.execute("SELECT result FROM ledger ORDER BY seq"):
                        emit(result)
            else:
                for number, raw in enumerate(source, 1):
                    result = accept(db, stream, read_json(raw.decode("utf-8-sig" if number == 1 else "utf-8")))
                    if not args.summary:
                        emit(result)
            if args.summary:
                emit(_json(stream.summary()))
    except (OSError, ValueError, TypeError, ArithmeticError, KeyError, RecursionError, sqlite3.Error) as exc:
        cli.exit(2, _json({"line": number, "error": str(exc)}) + "\n")


if __name__ == "__main__":
    main()
