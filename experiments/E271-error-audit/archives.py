"""Frozen source-specific replay. No fitting on test labels."""

import hashlib
import json
import runpy
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
DATA = EXP.parents[1] / "tmp"
GAS = EXP / "E229H-uci-transfer"
INSECTS = EXP / "E229E-output-replay"
SIEMENS = EXP / "E207-siemens-paired"
E233 = EXP / "E233-block-labels/results/summary.json"
MARKERS = GAS / "results/markers.json"
E223 = EXP / "E223-transfer/protocol.json"
E232 = EXP / "E232-block-field/results/summary.json"
INPUTS = [
    E233,
    MARKERS,
    E223,
    E232,
    GAS / "sensor.py",
    GAS / "results/status.json",
    INSECTS / "replay.py",
    INSECTS / "results/status.json",
    SIEMENS / "reproduce.py",
    EXP / "E232-block-field/run.py",
    EXP.parent / "fleetcal/native.py",
]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def insects():
    model = runpy.run_path(str(INSECTS / "replay.py"))
    fingerprint = read(INSECTS / "results/status.json")["input"]
    for name, expect in read(E233)["INSECTS"].items():
        file = DATA / "drift-insects" / (name + ".csv")
        assert sha(file) == fingerprint[file.name]
        matrix = np.loadtxt(file, delimiter=",")
        bits = model["mistakes"](matrix)
        assert hashlib.sha256(bits.tobytes()).hexdigest() == expect["loss_sha256"]
        marks = [i - 2048 for i in read(E223)["anchors"][name]]
        assert len(marks) == expect["markers"]
        yield {
            "name": name,
            "source": "insects",
            "bits": bits,
            "y": matrix[2048:, -1].astype(int),
            "marks": marks,
            "info": {"sha256": fingerprint[file.name], "training": 2048},
        }


def gas():
    model = runpy.run_path(str(GAS / "sensor.py"))
    info = read(GAS / "results/status.json")["input"]
    file = DATA / "uci-322/uci-322.zip"
    assert sha(file) == info["archive"]
    with ZipFile(file) as archive:
        for name, spec in info["streams"].items():
            with archive.open(spec["member"]) as f:
                train, test, raw, clock = model["read"](f)
            bits = model["classify"](train, test)
            assert hashlib.sha256(bits.tobytes()).hexdigest() == read(E233)["UCI gas"][name]["loss_sha256"]
            primary, any_change, _ = model["anchors"](train, test, raw)
            expected = read(MARKERS)[name]
            assert primary.tolist() == [m["index"] for m in expected["primary"]]
            assert any_change.tolist() == [m["index"] for m in expected["any_setpoint"]]
            assert set(primary) <= set(any_change)
            yield {
                "name": name,
                "source": "gas",
                "bits": bits,
                "y": (test[:, 2] > 0).astype(int),
                "marks": any_change.tolist(),
                "primary": primary.tolist(),
                "info": {"sha256": info["archive"], "clock": clock, "training": 2048},
            }


def siemens():
    loader = runpy.run_path(str(EXP / "E232-block-field/run.py"))
    m = loader["load_module"]("e271_aoi", SIEMENS / "reproduce.py")
    groups = m.load(m.DEFAULT_ARCHIVE)
    old = {r["address"]: r for r in read(E232)["records"] if r["source"] == "Siemens AOI"}
    for addr in m.ADDRESSES:
        model = m.fit(groups["train"][addr], len(m.FEATURES))
        for role in ("reference", "test"):
            sample = groups[role][addr]
            bits, info = loader["siemens_bits"](m, model, sample)
            pred = m.predict(model, sample)
            starts = np.r_[0, pred.sizes.cumsum()[:-1]]
            first = ((pred.probability[starts] >= 0.5) != pred.labels[starts]).astype(np.uint8)
            assert sum(bits) == old[addr]["reference_errors" if role == "reference" else "original_errors"]
            clock = np.array([v.timestamp for v in sample])
            assert len(clock) == 720 and np.all(clock[1:] > clock[:-1])
            info.update(sha256=m.ARCHIVE_SHA, multiple=int((pred.sizes > 1).sum()))
            yield {
                "source": "siemens",
                "name": addr + "-" + role,
                "role": role,
                "bits": np.array(bits, np.uint8),
                "marks": [],
                "time": clock,
                "info": info,
                "first": first,
            }
