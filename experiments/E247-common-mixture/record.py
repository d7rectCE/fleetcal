"""E247 local files, immutable protocol, resource and time guards."""

import json
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
NIGHT = CODE / "docs/research/markov-selective/night"
DEADLINE = datetime(2026, 12, 17, 8, tzinfo=timezone(timedelta(hours=5)))
PROTOCOL = "0db043518e8a066b4510431d9d57def81c371707800ad03b7974b7c8633f27be"
MATH = {
    "docs/research/mae-common-mixture.md": "68ce8bbaa051da04759379bb15c218a7b1819606343b667d11710c7619923dc8",
    "docs/research/mae-prefix-limit.md": "7a35ada6011f203eec2c808be12e9bf8973ba3a09e8aab95a9494f92020da456",
}
RIGHTS = "Contains BMRS data © Elexon Limited copyright and database right 2026."


def require(ok, label):
    if not ok:
        raise ValueError(label)


def guard(start=None):
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise SystemExit("STOP")
    now = datetime.now(DEADLINE.tzinfo)
    if now.date() == DEADLINE.date() and now >= DEADLINE and not (HERE / "results/manifest.json").exists():
        raise SystemExit("End of the night session")
    if start is not None and perf_counter() - start >= 900:
        raise TimeoutError("15 min search budget")


def pinned(file, expected):
    raw = file.read_bytes()
    require(sha256(raw).hexdigest() == expected, f"pin mismatch: {file.name}")
    return raw


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def save(name, raw, verify):
    path = HERE / name
    if verify or path.exists():
        require(path.read_bytes() == raw, f"output mismatch: {name}")
    else:
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as file:
            file.write(raw)
    return sha256(raw).hexdigest()


def seal(verify):
    guard()
    for path, digest in MATH.items():
        pinned(CODE / path, digest)
    block = (HERE / "README.md").read_bytes()[:8712]
    require(sha256(block).hexdigest() == PROTOCOL, "protocol prefix")
    return save("results/protocol.md", block, verify)


if __name__ == "__main__":
    print(seal(False))
