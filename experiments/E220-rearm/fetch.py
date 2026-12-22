"""Download two fixed fleets using E215's timestamped AWC queries."""

import functools
import importlib.util
import json
import operator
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
    src.PROTO["stations"] = functools.reduce(operator.iadd, COHORTS, [])
    src.fetch()
    src.fetch(True)
