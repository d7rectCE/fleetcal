import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATIONS = ("KDTW", "KIAD", "KSTL", "KBWI", "KPDX", "KLAS")


def source(file):
    spec = importlib.util.spec_from_file_location("receipt", HERE.parent / "E215-receipt" / file)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


if __name__ == "__main__":
    src = source("fetch.py")
    src.FOLDER = HERE / "input"
    src.PROTO["stations"] = STATIONS
    src.fetch()
    src.fetch(True)
