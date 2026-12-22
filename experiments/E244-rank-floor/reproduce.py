"""E244, deterministic and offline. Freeze and validate the protocol before any field input."""

import argparse
import hashlib
import json
import sys
import tempfile
import time
from pathlib import Path

from pilot import pilot
from rank_floor import check

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
NIGHT = CODE / "docs/research/markov-selective/night"
DESIGN = NIGHT.parent / "rank-floor.md"
PLAN = "695cff0aff4f498c584af8b6309808abef778d94a5357513aebb040a681a90b7"
THEORY = "35e3709ad98582271d60fce780fd2d83773029c50cd7fe89584c88f5e61c485e"


def sha(content):
    return hashlib.sha256(content).hexdigest()


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise SystemExit("STOP")


def save(path, value):
    data = (
        value
        if isinstance(value, bytes)
        else (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    )
    if path.exists():
        check(path.read_bytes() == data, f"existing file differs: {path.name}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)
    return sha(data)


def run(root, only):
    stop()
    check(sys.version_info[:3] == (3, 12, 10), "Python version")
    check(sha(DESIGN.read_bytes()) == THEORY, "design hash")
    card = (HERE / "README.md").read_bytes()
    snap = HERE / "results/protocol.md"
    protocol = snap.read_bytes() if snap.exists() else card
    check(sha(protocol) == PLAN and card.startswith(protocol), "protocol hash")
    out = {"results/protocol.md": save(root / "results/protocol.md", protocol)}
    start = time.perf_counter()
    evidence = pilot(stop)
    out["results/pilot.json"] = save(root / "results/pilot.json", evidence)
    print("pilot passed", evidence["exhaustive"], f"{time.perf_counter() - start:.2f} s", flush=True)
    if only:
        return
    stop()
    from limits import calculate

    results, summary, report, inputs = calculate(HERE.parent / "E243-reference-audit", stop)
    for name, value in [
        ("results/masses.json", results),
        ("report/summary.json", summary),
        ("report/REPORT.md", report.encode()),
    ]:
        out[name] = save(root / name, value)
    for path in [
        DESIGN,
        *(HERE / name for name in ("pilot.py", "rank_floor.py", "limits.py", "test_floor.py", "reproduce.py")),
    ]:
        inputs[path.relative_to(CODE).as_posix()] = sha(path.read_bytes())
    check(all(sha((CODE / path).read_bytes()) == sig for path, sig in inputs.items()), "input drift during calculation")
    save(
        root / "results/manifest.json",
        {
            "inputs_relative_to_code": inputs,
            "outputs_relative_to_experiment": out,
            "python": "3.12.10",
            "protocol": PLAN,
            "algorithm": "inclusive weighted ranks, deterministic exact arithmetic",
        },
    )
    check(sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) < 25_000_000, "disk limit")
    print(json.dumps(summary["switched"], ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--pilot", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    start = time.perf_counter()
    if args.verify:
        with tempfile.TemporaryDirectory(prefix="E244-verify-") as directory:
            root = Path(directory)
            run(root, False)
            for path in root.rglob("*"):
                if path.is_file():
                    rel = path.relative_to(root)
                    check((HERE / rel).read_bytes() == path.read_bytes(), f"verification mismatch: {rel}")
        print("verified all artifacts")
    else:
        run(HERE, args.pilot)
    print(f"elapsed {time.perf_counter() - start:.2f} s")


if __name__ == "__main__":
    main()
