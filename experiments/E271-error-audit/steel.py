"""Chronological DAEWOO load classification with separate calendar annotations."""

import csv
import io
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist

URL = "https://archive.ics.uci.edu/static/public/851/steel+industry+energy+consumption.zip"
ARCHIVE = Path(__file__).resolve().parents[3] / "tmp/e271/steel-industry-uci-851.zip"
SHA256 = "d82d28b33780ff1582507fcf08ae764ff648af459d58234370c551e62aadeaef"
FEATURES = (
    "Usage_kWh",
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
)
CLASSES = ("Light_Load", "Maximum_Load", "Medium_Load")
STEP = timedelta(minutes=15)
START = datetime(2018, 1, 1)
SPLIT = datetime(2018, 4, 1)
END = datetime(2019, 1, 1)


def _read():
    archive = ARCHIVE.read_bytes()
    if sha256(archive).hexdigest() != SHA256:
        raise ValueError("Unexpected UCI 851 archive checksum")
    with ZipFile(io.BytesIO(archive)) as z:
        data = z.read("Steel_industry_data.csv")
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    times, x, y, weekend = [], [], [], []
    for i, row in enumerate(rows, 1):
        raw = datetime.strptime(row["date"], "%d/%m/%Y %H:%M")
        # Each daily block ends with 00:00 printed with the date of the preceding 23:45.
        end = raw + timedelta(days=1) if raw.hour == raw.minute == 0 else raw
        if end != START + i * STEP:
            raise ValueError(f"UCI 851 time grid broken at row {i}")
        day = end - STEP
        if row["WeekStatus"] != ("Weekend" if day.weekday() >= 5 else "Weekday"):
            raise ValueError(f"WeekStatus disagrees with interval start at row {i}")
        times.append(end)
        x.append([float(row[key]) for key in FEATURES])
        y.append(CLASSES.index(row["Load_Type"]))
        weekend.append(row["WeekStatus"] == "Weekend")
    if not times or times[-1] != END or not np.isfinite(x).all():
        raise ValueError("Missing or non-finite UCI 851 observations")
    return times, np.asarray(x), np.asarray(y, dtype=np.uint8), np.asarray(weekend), sha256(data).hexdigest()


def _predict(train, labels, test):
    mean, scale = train.mean(axis=0), train.std(axis=0)
    if (scale == 0).any():
        raise ValueError("Constant training feature")
    train, test = (train - mean) / scale, (test - mean) / scale
    distances, neighbors = cKDTree(train).query(test, k=6, workers=1)
    # Resolve a tie across the fifth-neighbor boundary by earliest training row.
    for i in np.flatnonzero(distances[:, 4] == distances[:, 5]):
        d2 = cdist(test[i : i + 1], train, metric="sqeuclidean")[0]
        neighbors[i, :5] = np.argsort(d2, kind="stable")[:5]
    votes = labels[neighbors[:, :5]]
    counts = np.stack([(votes == code).sum(axis=1) for code in range(len(CLASSES))], axis=1)
    # The first maximum is the alphabetical winner.
    return counts.argmax(axis=1)


def load():
    times, features, labels, weekend, csv_sha = _read()
    split = times.index(SPLIT)
    stop = times.index(END)
    train_y, y = labels[1:split], labels[split:stop]
    prediction = _predict(features[: split - 1], train_y, features[split - 1 : stop - 1])
    bits = (prediction != y).astype(np.uint8)
    regime = weekend[split:stop]
    marks = (np.flatnonzero(regime[1:] != regime[:-1]) + 1).tolist()
    confusion = np.zeros((len(CLASSES), len(CLASSES)), dtype=int)
    np.add.at(confusion, (y, prediction), 1)

    def interval(first, last, actual):
        return {
            "first": times[first].isoformat(),
            "last": times[last].isoformat(),
            "n": len(actual),
            "class_counts": np.bincount(actual, minlength=len(CLASSES)).tolist(),
        }

    info = {
        "url": URL,
        "archive": ARCHIVE.name,
        "sha256": SHA256,
        "csv_sha256": csv_sha,
        "step_minutes": 15,
        "time": "end of interval, trailing 00:00 interpreted as 24:00",
        "marks": "WeekStatus changes at 00:15, using the original day of interval start",
        "features": list(FEATURES),
        "lag": 1,
        "target": "Load_Type",
        "classes": list(CLASSES),
        "train": interval(1, split - 1, train_y),
        "test": interval(split, stop - 1, y),
        "confusion_matrix": confusion.tolist(),
        "confusion_axes": ["actual", "predicted"],
    }
    return [{"source": "steel", "name": "DAEWOO", "bits": bits, "marks": marks, "y": y, "info": info}]
