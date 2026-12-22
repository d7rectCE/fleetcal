"""Verify E247 proof objects without invoking the proposal code, a solver or a grid."""

import json
from hashlib import sha256

from certificate import SCALES, UNIT, negative, positive
from record import CODE, HERE, RIGHTS, guard, pinned, require, seal
from sources import APRIL, load


def validate(study, proof, units):
    require(units == proof["units"] and units in SCALES, "wrong interpretation of lambda")
    paths, targets = study.curves(units)
    if proof["kind"] == "separation":
        return {"verdict": "no", "separation": negative(targets, proof)}
    if proof["kind"] == "common":
        checks = positive(paths, targets, proof["atoms"])
        for d, entry in checks.items():
            entry["success"] = entry["both_conditions"] and study.growth[d]
            for arm in ("current", "switched"):
                t = entry[arm]["first"]
                entry[arm]["clock"] = study.clocks[d].get(t)
                entry[arm]["flags"] = study.gates[d][arm].get(t)
        require([d for d, s in checks.items() if s["success"]] == list(APRIL), "wrong success set")
        return {"verdict": "yes", "first_decisions": checks}
    require(proof["kind"] == "unknown", "unknown certificate format")
    return {"verdict": "undecided"}


def validate_all(study, items):
    require(set(items) == set(SCALES), "missing units")
    return {
        "rights": RIGHTS,
        "unit": UNIT,
        "columns": ["tick", "lower_units", "upper_units"],
        "checks": {s: validate(study, items[s], s) for s in SCALES},
    }


def standalone():
    guard()
    seal(True)
    manifest = json.loads((HERE / "results/manifest.json").read_bytes())
    for name in ("sources.py", "validate.py", "record.py", "certificate.py"):
        path = HERE / name
        pinned(path, manifest["inputs_relative_to_code"][path.relative_to(CODE).as_posix()])
    study = load()
    for name, pin in study.pins.items():
        require(manifest["inputs_relative_to_code"][name] == pin, name)

    def read(name):
        return json.loads(pinned(HERE / name, manifest["outputs_relative_to_experiment"][name]))

    items = read("results/certificates.json")
    actual = validate_all(study, items)
    require(actual == read("results/validation.json"), "stored decision mismatch")
    print(
        json.dumps(
            {
                "sha256": sha256((HERE / "results/certificates.json").read_bytes()).hexdigest(),
                "verified": {s: v["verdict"] for s, v in actual["checks"].items()},
            }
        )
    )


if __name__ == "__main__":
    standalone()
