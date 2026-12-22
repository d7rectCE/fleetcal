"""Chronological classification inputs for E271. All data access is local and explicit."""

import csv
import hashlib
import io
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.spatial.distance import cdist

DATA = Path(__file__).resolve().parents[3] / "tmp"
OCCUPANCY = DATA / "e271/occupancy-detection-uci-357.zip"
SECOM = DATA / "production-holdout/secom-uci-179.zip"
OCCUPANCY_SHA = "4ae3f46aa98eedff564a9f6924d1635173e2fd2c816004342a9be93076d3a81a"
SECOM_SHA = "eea568baf3c2229096d7d294cf0b096b5502bd96d92c0b80a65b84714059be8e"
ROOM_FEATURES = ["Temperature", "Humidity", "Light", "CO2", "HumidityRatio"]


def _read(path, expected, names):
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}: {digest}")
    with ZipFile(io.BytesIO(content)) as archive:
        files = {name: archive.read(name) for name in names}
    return files, {
        "archive": path.relative_to(DATA.parent).as_posix(),
        "sha256": digest,
        "member_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in files.items()},
    }


def _room_rows(raw):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    # The source header lacks the initial row ID field present in each data row.
    if next(reader) != ["date", *ROOM_FEATURES, "Occupancy"]:
        raise ValueError("Unexpected Occupancy header")
    rows = list(reader)
    if any(len(row) != 8 or row[-1] not in ("0", "1") for row in rows):
        raise ValueError("Invalid Occupancy record")
    times = np.array([row[1] for row in rows], dtype="datetime64[s]")
    x = np.asarray([row[2:-1] for row in rows], dtype=float)
    y = np.asarray([int(row[-1]) for row in rows], dtype=np.uint8)
    if not np.isfinite(x).all() or not np.all(np.diff(times) > np.timedelta64(0, "s")):
        raise ValueError("Invalid Occupancy chronology or measurements")
    return times, x, y


def _occupancy():
    files, info = _read(OCCUPANCY, OCCUPANCY_SHA, ("datatraining.txt", "datatest2.txt"))
    train = _room_rows(files["datatraining.txt"])
    test = _room_rows(files["datatest2.txt"])
    if len(train[0]) != 8143 or len(test[0]) != 9752:
        raise ValueError("Unexpected Occupancy split")
    if train[0][-1].astype("datetime64[m]") >= test[0][0].astype("datetime64[m]"):
        raise ValueError("Overlapping train and test minutes")
    info.update(
        doi="10.24432/C5X01N",
        split="datatraining.txt then datatest2.txt, earlier datatest.txt omitted",
        features=ROOM_FEATURES.copy(),
        positive_class="occupied",
        mark_definition="first observation of a changed occupancy class within datatest2.txt",
    )
    return train, test, info


def _secom():
    files, info = _read(SECOM, SECOM_SHA, ("secom.data", "secom_labels.data"))
    x = np.loadtxt(io.BytesIO(files["secom.data"]))
    labels = list(csv.reader(io.StringIO(files["secom_labels.data"].decode("ascii")), delimiter=" "))
    # The UCI description says 591 features. The distributed matrix has 590 columns.
    if x.shape != (1567, 590) or len(labels) != len(x) or np.isinf(x).any():
        raise ValueError("Invalid SECOM matrix or label count")
    if any(len(row) != 2 or row[0] not in ("-1", "1") for row in labels):
        raise ValueError("Invalid SECOM label")
    times = np.array([datetime.strptime(row[1], "%d/%m/%Y %H:%M:%S") for row in labels], dtype="datetime64[s]")
    y = np.asarray([row[0] == "1" for row in labels], dtype=np.uint8)
    order = np.argsort(times, kind="stable")
    sorted_times = times[order]
    cut = 2 * len(order) // 5
    end = int(np.searchsorted(sorted_times, sorted_times[cut - 1], side="right"))
    train = order[:end]
    # Equal test times retain the first row in the original file, irrespective of label.
    test = order[end:][np.r_[True, sorted_times[end + 1 :] != sorted_times[end:-1]]]
    info.update(
        doi="10.24432/C54305",
        split="stable time sort, floor(2*n/5) extended through ties, first original row per test time",
        positive_class="fail (+1), pass (-1) encoded as 0",
        raw_rows=len(order),
        unique_times=len(np.unique(times)),
        raw_time_reversals=int(np.sum(times[1:] < times[:-1])),
        initial_cut=cut,
        train_ties_added=end - cut,
        test_ties_omitted=len(order) - end - len(test),
        mark_definition="none, individual pass/fail outcomes do not label a change in regime",
    )
    return (times[train], x[train], y[train]), (times[test], x[test], y[test]), info


def _predict(train, y, test):
    observed = ~np.isnan(train).all(axis=0)
    medians = np.nanmedian(train[:, observed], axis=0)
    a = np.where(np.isnan(train[:, observed]), medians, train[:, observed])
    b = np.where(np.isnan(test[:, observed]), medians, test[:, observed])
    variable = np.ptp(a, axis=0) > 0
    a, b = a[:, variable], b[:, variable]
    if not a.shape[1] or len(a) < 5:
        raise ValueError("Insufficient training data for 5-NN")
    mean, sd = a.mean(axis=0), a.std(axis=0)
    a, b = (a - mean) / sd, (b - mean) / sd
    pred = np.empty(len(b), dtype=np.uint8)
    ties = 0
    for start in range(0, len(b), 128):
        distances = cdist(b[start : start + 128], a, metric="sqeuclidean")
        # Stable order picks earlier training rows at an exact distance tie.
        nearest = np.argsort(distances, axis=1, kind="stable")[:, :6]
        if len(a) > 5:
            edge = np.take_along_axis(distances, nearest[:, 4:6], axis=1)
            ties += int(np.sum(edge[:, 0] == edge[:, 1]))
        pred[start : start + len(nearest)] = y[nearest[:, :5]].sum(axis=1) >= 3
    return pred, {
        "model": "frozen Euclidean 5-NN, stable training order for ties, majority vote",
        "preprocessing": "training medians, then training mean and population SD",
        "features_raw": train.shape[1],
        "all_missing_train_dropped": int((~observed).sum()),
        "constant_train_dropped": int((~variable).sum()),
        "features_used": a.shape[1],
        "tied_fifth_and_sixth": ties,
    }


def _describe(times, x, y):
    seconds = np.diff(times).astype("timedelta64[s]").astype(np.int64)
    return {
        "rows": len(y),
        "first": str(times[0]),
        "last": str(times[-1]),
        "gap_seconds_min_median_max": np.quantile(seconds, [0, 0.5, 1]).tolist(),
        "missing_values": int(np.isnan(x).sum()),
        "positive_fraction": float(y.mean()),
        "class_counts": np.bincount(y, minlength=2).tolist(),
        "class_transitions": int(np.sum(y[1:] != y[:-1])),
    }


def _record(source, name, train, test, info):
    t, x, y = test
    if np.isnat(t).any() or np.isnat(train[0]).any() or train[0][-1] >= t[0] or np.any(t[1:] <= t[:-1]):
        raise ValueError(f"Invalid timestamps for {source}")
    pred, model = _predict(train[1], train[2], x)
    bits = (pred != y).astype(np.uint8)
    marks = (np.flatnonzero(y[1:] != y[:-1]) + 1).tolist() if source == "occupancy" else []
    info.update(
        train=_describe(*train),
        test=_describe(*test),
        classifier=model,
        predicted_positive_fraction=float(pred.mean()),
        constant_prediction=bool(np.all(pred == pred[0])),
        confusion_matrix=np.bincount(2 * y + pred, minlength=4).reshape(2, 2).tolist(),
        confusion_axes="rows true, columns predicted, both ordered 0 then 1",
        loss_sha256=hashlib.sha256(bits.tobytes()).hexdigest(),
        mark_count=len(marks),
    )
    return {"source": source, "name": name, "bits": bits, "marks": marks, "y": y, "info": info}


def load():
    """Return two independent archive records without writing any files."""
    return [
        _record("occupancy", "datatest2.txt", *_occupancy()),
        _record("secom", "secom.data", *_secom()),
    ]
