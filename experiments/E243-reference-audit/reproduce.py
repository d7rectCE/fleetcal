"""E243. Freeze and validate the protocol first, then rebuild all decisions offline."""

import argparse
import json
import sys
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
sys.path.insert(0, str(HERE))

from e243_exact import P, Q, central, check, evaluate, exhaustive, number, sequential, sha
from e243_replay import branch, stop

from tools.build_robust_cli import demo

PROTOCOL = "32dad13b046eef8b1f950e181d757f0b923c1eca506f864d0e807c82010aa33d"


def save(path, data):
    if not isinstance(data, bytes):
        data = (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if path.exists():
        check(path.read_bytes() == data, f"existing file differs: {path.name}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)


def freeze(root):
    path = HERE / "results/protocol.md"
    readme = (HERE / "README.md").read_bytes()
    snapshot = path.read_bytes() if path.exists() else readme
    check(sha(snapshot) == PROTOCOL and readme.startswith(snapshot), "original README block changed")
    save(root / "results/protocol.md", snapshot)


def pilot():
    stop()
    check(sys.version_info[:3] == (3, 12, 10) and version("river") == "0.26.1", "runtime")
    cases = {}
    for name, bits in [("constant", [0] * 1056), ("alternating", [0, 1] * 528), ("two_runs", [0] * 528 + [1] * 528)]:
        cases[name] = {}
        for alt in (False, True):
            x = bits if alt else bits[:720]
            _, _, weights, d, w, raw, corrected = evaluate(x, alt)
            check(weights == sequential(x, alt), "KT identity")
            if alt:
                check(d == central(x, P, Q), "D for switch")
            cases[name]["switch" if alt else "reference"] = {
                "D": number(d),
                "W": number(w),
                "p0": number(raw),
                "p": number(corrected),
            }
    finite = exhaustive()
    stop()
    technical, rows = demo()
    streams = {}
    for n, (name, ref) in enumerate(technical["references"].items()):
        path = [r for r in rows if r["address"] == name]
        evidence, _ = branch(ref, [r["error"] for r in path], [r["fact_id"] for r in path], cli=n == 0)
        check(evidence["at_T"]["would_alert"] == (n == 0) and evidence["closed"], "technical pair")
        streams[name] = {
            "cli": n == 0,
            "originals": evidence["received"],
            "retry": evidence["duplicate_T"]["duplicate"],
            "candidate": evidence["at_T"]["would_alert"],
            "dump_sha256": evidence["dump_sha256"],
        }
    return {"protocol": PROTOCOL, "passed": True, "checks": finite, "cases": cases, "sqlite_T": streams}


def run(root, only):
    freeze(root)
    stamp = time.perf_counter()
    evidence = pilot()
    save(root / "results/pilot.json", evidence)
    print(
        f"pilot passed, {evidence['checks']['words']} words, 3 fixtures, CLI and restart, {time.perf_counter() - stamp:.2f} s",
        flush=True,
    )
    if only:
        return
    stop()
    from e243_data import calculate

    calculate(root, save)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    stop()
    started = time.perf_counter()
    if args.verify:
        with tempfile.TemporaryDirectory(prefix="E243-verify-") as tmp:
            root = Path(tmp)
            run(root, False)
            for path in root.rglob("*"):
                if path.is_file():
                    name = path.relative_to(root)
                    check((HERE / name).read_bytes() == path.read_bytes(), f"verification mismatch: {name}")
        print("verified all regenerated artifacts")
    else:
        run(HERE, args.pilot)
    print(f"elapsed {time.perf_counter() - started:.2f} s")


if __name__ == "__main__":
    main()
