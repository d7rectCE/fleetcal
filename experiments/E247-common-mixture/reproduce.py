"""Reproduce E247 from sealed E245 and E246 results, with no network or new measurements."""

import argparse
import json
from hashlib import sha256
from time import perf_counter

from record import CODE, HERE, RIGHTS, encode, guard, pinned, require, save, seal
from reporting import render, summarize
from search import propose
from sources import load
from trial import pilot
from validate import validate_all

MODULES = (
    "certificate",
    "partition",
    "record",
    "reporting",
    "reproduce",
    "search",
    "sources",
    "test_common",
    "trial",
    "validate",
)


def reproduce(verify=False, only_pilot=False):
    started = perf_counter()
    guard()
    outputs = {"results/protocol.md": seal(verify), "results/pilot.json": pilot(verify)}
    if only_pilot:
        return outputs
    study = load()
    pins = dict(study.pins)
    for module in MODULES:
        path = HERE / (module + ".py")
        pins[path.relative_to(CODE).as_posix()] = sha256(path.read_bytes()).hexdigest()
    begin = perf_counter()
    proofs = propose(study, begin)
    searched = perf_counter() - begin
    guard()
    serialized = encode(proofs)
    # No arrays, proposals or timing data are passed to the proof checker.
    decoded = json.loads(serialized)
    checked = validate_all(study, decoded)
    report = summarize(study, decoded, checked)
    for path, pin in pins.items():
        pinned(CODE / path, pin)
    guard()
    products = {
        "results/certificates.json": serialized,
        "results/validation.json": encode(checked),
        "report/summary.json": encode(report),
        "report/REPORT.md": render(report).encode(),
    }
    for name, raw in products.items():
        outputs[name] = save(name, raw, verify)
    manifest = {"rights": RIGHTS, "inputs_relative_to_code": pins, "outputs_relative_to_experiment": outputs}
    digest = save("results/manifest.json", encode(manifest), verify)
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    require(size <= 30_000_000, "storage limit")
    return {
        "verify": verify,
        "results": {s: item["verdict"] for s, item in report["questions"].items()},
        "certificates": outputs["results/certificates.json"],
        "manifest": digest,
        "seconds": round(perf_counter() - started, 4),
        "search_seconds": round(searched, 4),
        "bytes": size,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="Recompute and compare all products without writing")
    mode.add_argument("--pilot", action="store_true", help="Verify only the three technical groups")
    args = cli.parse_args()
    print(json.dumps(reproduce(args.verify, args.pilot)))
