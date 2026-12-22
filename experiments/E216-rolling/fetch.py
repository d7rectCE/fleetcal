"""Acquire six additional stations before validation, keeping the E215 dates."""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATIONS = ("KBOS", "KPHL", "KMSP", "KIAH", "KSFO", "KPHX")


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj


if __name__ == "__main__":
    src = module("original_fetch", "E215-receipt/fetch.py")
    src.FOLDER = HERE / "input"
    src.PROTO["stations"] = STATIONS
    src.fetch()
    src.fetch(True)
