"""Immutable input pins and idempotent output comparisons for E246."""

import json
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
NIGHT = CODE / "docs/research/markov-selective/night"
DEADLINE = datetime(2026, 12, 17, 8, tzinfo=timezone(timedelta(hours=5)))
PROTOCOL = "124f1567e09fc344ca2deff6666bdd3b7bd3f16009633657943e79ad8baf342d"
THEORY = "7a35ada6011f203eec2c808be12e9bf8973ba3a09e8aab95a9494f92020da456"
RIGHTS = "Contains BMRS data © Elexon Limited copyright and database right 2026."


def check(ok, message):
    if not ok:
        raise ValueError(message)


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise SystemExit("STOP")


def night_guard():
    """Apply the original session's deadline to the initial run, not to future audits."""
    stop()
    now = datetime.now(DEADLINE.tzinfo)
    if now.date() == DEADLINE.date() and now >= DEADLINE:
        raise SystemExit("End of the original session. Use --verify for an offline audit.")


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(name, raw, verify):
    path = HERE / name
    if verify or path.exists():
        check(path.read_bytes() == raw, f"content mismatch: {name}")
    else:
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as file:
            file.write(raw)
    return sha256(raw).hexdigest()


def pinned(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest, f"SHA-256 mismatch: {path.name}")
    return raw


def seal(verify):
    stop()
    pinned(CODE / "docs/research/mae-prefix-limit.md", THEORY)
    protocol = (HERE / "README.md").read_bytes()[:9602]
    check(sha256(protocol).hexdigest() == PROTOCOL, "protocol prefix")
    return save("results/protocol.md", protocol, verify)


if __name__ == "__main__":
    night_guard()
    print(seal(False))
