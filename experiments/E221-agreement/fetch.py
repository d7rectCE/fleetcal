"""Acquire the preset station groups, preserving the original AWC timestamps."""

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COHORTS = json.loads((HERE / "protocol.json").read_bytes())["cohorts"]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


if __name__ == "__main__":
    src = load("fetch_awc", "E215-receipt/fetch.py")
    src.FOLDER = HERE / "input"
    src.PROTO["stations"] = [s for group in COHORTS for s in group]
    src.fetch()
    src.fetch(True)
