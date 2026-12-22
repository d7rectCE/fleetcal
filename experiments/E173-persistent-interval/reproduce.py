"""Reproduce E173 from the frozen E170 and E171 archives, without editing their files."""

import argparse
import csv
import hashlib
import io
import json
import platform
import sys
from pathlib import Path

import numpy as np
import river
from river import drift

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from checks import direct, smoke, verify_row
from persistent import PersistentStepUp
from reporting import plot, summarize

import fleetcal.confirmation as implementation

E170 = HERE.parent / "E170-monitor-transfer"
E171 = HERE.parent / "E171-bike-width"
STATUS = {
    E170: "6ad0fefd7f09642e76c095236b6ca9aff103c8baaafe8579afe5f9f4361e6d3a",
    E171: "d7af14c018b9f6ccee639f49841a5268a5639d799661e2271cee7760ab6d7aa8",
}
PROTOCOL = "3e8e4c62b8558dfde11aafa9a7381363e24f94dbbe2c6bd8976c3aff1ed928da"
FIELDS = ["time", "address", "flag_time", "j", "epoch", "flag_p", "p", "score"]
LEDGER = [(field, "i4" if i < 5 else "f8") for i, field in enumerate(FIELDS)]
LENGTHS = (1, 64, 128)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def read_inputs():
    hashes = {}

    def checked(path, expected):
        value = path.read_bytes()
        if digest(value) != expected:
            raise ValueError(f"SHA-256 mismatch: {path}")
        hashes[path.relative_to(CODE).as_posix()] = expected
        return value

    metadata = {}
    monitor = Path(implementation.__file__).resolve()
    for folder, expected in STATUS.items():
        status = json.loads(checked(folder / "results/status.json", expected))
        if status["state"] != "complete":
            raise ValueError("Incomplete source")
        checked(monitor, status["source"]["fleetcal/confirmation.py"] if folder == E170 else status["monitor"])
        for name, sha in (status["outputs"] if folder == E170 else status["hashes"]).items():
            path = folder / name.replace(chr(92), "/")
            if path.name == "metadata.json":
                metadata = json.loads(checked(path, sha))
            elif path.suffix == ".npz" or path.name == "summary.csv":
                checked(path, sha)
    if river.__version__ != "0.26.1":
        raise RuntimeError("Reproduce with river 0.26.1 from the project lockfile")
    protocol = (HERE / "README.md").read_bytes().split(b"\n## ", 2)
    if digest(b"\n## ".join(protocol[:2]).replace(b"\r\n", b"\n")) != PROTOCOL:
        raise ValueError("Changed E173 protocol")
    return metadata, hashes


def native(bits):
    flags = np.zeros_like(bits)
    for i, series in enumerate(bits.T):
        ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        for t, y in enumerate(series):
            ph.update(int(y))
            flags[t, i] = ph.drift_detected
    mean = np.zeros_like(bits)
    mean[63:] = np.lib.stride_tricks.sliding_window_view(bits, 64, axis=0).sum(axis=-1) >= 20
    return flags, mean


def sources(meta):
    with np.load(E171 / "results/paths.npz") as bike:
        for panel in ("Kelmarsh", "Penmanshiel", "Bike", "Calendar"):
            site = "Bike" if panel == "Calendar" else panel
            base = meta[site]
            with np.load(E170 / f"results/{site}_times.npz") as grid:
                times = grid["times"]
            assert len(times) == base["observations"] and np.all(np.diff(times) > np.timedelta64(0, "s"))
            keys = [("A", 0)]
            for start in (513, 129, 897) if site == "Bike" else (513,):
                keys.extend([("B", start), ("C", start)])
            if panel == "Calendar":
                keys.append(("B", 321))
            for case, start in keys:
                e170 = e171 = None
                if site == "Bike":
                    method = "calendar" if panel == "Calendar" else "raw"
                    band, errors = bike[method + "_band"], bike["errors"]
                    bits = (errors > band).astype(np.uint8)
                    if start:
                        for b in range(base["blocks"]):
                            sl = (
                                slice(b * 1536 + start - 1, b * 1536 + start - 1 + 640),
                                slice(1 if case == "B" else 2),
                            )
                            bits[sl] = errors[sl] > (0.6 if start == 321 else 0.5) * band[sl]
                    flags, mean = native(bits)
                    if start != 321:
                        prefix = f"{method}_{case}" + (f"_{start}" if start else "")
                        for field, value in (("bits", bits), ("PH", flags), ("mean", mean)):
                            np.testing.assert_array_equal(value, bike[f"{prefix}_{field}"])
                        e171 = bike[prefix + "_issued"]
                if panel != "Calendar" and start in (0, 513):
                    with np.load(E170 / f"results/{site}_{case}.npz") as prior:
                        if site != "Bike":
                            bits = prior["bits"]
                            flags, mean = native(bits)
                        for field, value in (("bits", bits), ("PH", flags), ("mean", mean)):
                            np.testing.assert_array_equal(value, prior[field])
                        e170 = prior["PH_stepup"]
                assert bits.shape == (len(times), len(base["names"]))
                yield panel, case, start, times, base["names"], bits, flags, mean, e170, e171


def replay(bits, flags, length):
    monitor = PersistentStepUp(bits.shape[1], min_length=length)
    oracle = direct(bits, flags, length)
    ledger = []
    matrix = np.zeros_like(bits, dtype=np.int32)
    for y, f, check in zip(bits.tolist(), flags.tolist(), oracle, strict=True):
        batch = monitor.update(y, f)
        verify_row(batch, check)
        for r in batch.rows:
            if r.alert:
                assert r.time - r.flag_time >= length
                ledger.append((r.time, r.address, r.flag_time, r.flag_number, r.epoch, r.flag_p, r.p, r.score))
                matrix[r.time - 1, r.address] = r.flag_time
    assert len(ledger) == monitor.cumulative_alerts == np.count_nonzero(matrix)
    return np.asarray(ledger, dtype=LEDGER), matrix


def table(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def check_summaries(rows):
    def records(folder):
        return list(csv.DictReader((folder / "report/summary.csv").read_text("utf8").splitlines()))

    e170, e171 = records(E170), records(E171)
    for r in rows:
        if r["minimum"] != 1:
            continue
        if r["panel"] != "Calendar" and r["start"] == 513:
            old = next(x for x in e170 if (x["site"], x["case"], x["method"]) == (r["panel"], r["case"], "PH_stepup"))
            for key, source in (
                ("hit", "delay_576"),
                ("hit192", "delay_192"),
                ("base", "base_delay_576"),
                ("gain", "added_delay_576"),
                ("lost", "lost_delay_576"),
                ("fresh", "fresh_576"),
                ("raw", "raw_576"),
                ("wait", "capped_576"),
                ("targets", "targets"),
                ("repeats", "repeats"),
            ):
                assert r[key] == float(old[source]), (r, key, old)
        if r["panel"] in ("Bike", "Calendar") and r["start"] != 321:
            method = "calendar" if r["panel"] == "Calendar" else "raw"
            old = next(x for x in e171 if (x["method"], x["case"], int(x["start"])) == (method, r["case"], r["start"]))
            for key in old.keys() - {"method", "case"}:
                assert r[key] == float(old[key]), (r, key, old)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--verify", action="store_true")
    options = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    smoke()
    meta, inputs = read_inputs()
    raw, summary, episodes, loads, checks = {}, [], [], [], []
    base = {}
    audited = 0
    for panel, case, start, times, names, bits, flags, mean, e170, e171 in sources(meta):
        key = f"{panel}_{case}_{start}"
        if options.smoke and panel != "Bike":
            continue
        if start == 321:
            raw.update(extra_bits=bits, extra_PH=flags, extra_mean=mean)
        for length in LENGTHS:
            ledger, matrix = replay(bits, flags, length)
            audited += int(bits.size)
            if length == 1:
                if e170 is not None:
                    np.testing.assert_array_equal(ledger, e170)
                if e171 is not None:
                    np.testing.assert_array_equal(matrix, e171)
                checks.append(
                    {
                        "panel": panel,
                        "case": case,
                        "start": start,
                        "n": len(times),
                        "k": len(names),
                        "E170": int(e170 is not None),
                        "E171": int(e171 is not None),
                        "alerts": len(ledger),
                    }
                )
                if options.smoke:
                    print("Bike A, identical E170 ledger and E171 matrix", flush=True)
                    return
            raw[f"{key}_{length}"] = ledger
            if case == "A":
                base[panel, length] = matrix
            record, detail, work = summarize(
                panel, case, start, length, times, names, matrix, base[panel, length], flags, mean
            )
            loads.append(work)
            if record:
                summary.append(record)
                episodes.extend(detail)
        print(key, flush=True)
    check_summaries(summary)
    assert sum(r["E170"] for r in checks) == 9 and sum(r["E171"] for r in checks) == 14 and len(checks) == 21
    selected = [
        r for r in summary if r["minimum"] == 128 and r["case"] == "B" and r["start"] == 513 and r["panel"] != "Bike"
    ]
    caps = {"Kelmarsh": 27, "Penmanshiel": 20, "Calendar": 2}
    assert {r["panel"] for r in selected} == caps.keys()
    primary = {
        r["panel"]: r["hit"] * 5 >= 4 * r["targets"] and r["gain"] > r["lost"] and r["alarmsA"] <= caps[r["panel"]]
        for r in selected
    }
    extra = next(r for r in summary if r["minimum"] == 128 and r["start"] == 321)
    assert extra["targets"] == 5
    buf = io.BytesIO()
    np.savez_compressed(buf, **raw)
    artifacts = {
        "results/ledgers.npz": buf.getvalue(),
        "report/summary.csv": table(summary),
        "report/episodes.csv": table(episodes),
        "report/workload.csv": table(loads),
        "report/checks.csv": table(checks),
        "report/intervals.png": plot(summary),
    }
    status = {
        "state": "complete",
        "inputs": inputs,
        "protocol": PROTOCOL,
        "code": {p.name: digest(p.read_bytes()) for p in sorted(HERE.glob("*.py"))},
        "outputs": {k: digest(v) for k, v in artifacts.items()},
        "primary": primary,
        "all_pass": all(primary.values()),
        "extra": extra["hit"] >= 4 and extra["gain"] > extra["lost"],
        "direct_address_ticks": audited,
        "paths": len(checks),
        "summaries": len(summary),
        "episodes": len(episodes),
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "river": river.__version__},
    }
    artifacts["results/status.json"] = json.dumps(status, indent=2, sort_keys=True).encode() + b"\n"
    for item, data in artifacts.items():
        path = HERE / item
        if path.exists() or options.verify:
            if path.read_bytes() != data:
                raise RuntimeError(f"Non-identical replay {item}")
        else:
            path.parent.mkdir(exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
    print(primary, status["extra"], audited, flush=True)


if __name__ == "__main__":
    run()
