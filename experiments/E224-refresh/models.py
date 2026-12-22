"""Shadow-only replacement. The adaptive predictor never sees the next outcome."""

import ast
import csv
import io
import warnings
import zipfile

import numpy as np
from numba import njit
from scipy.spatial import cKDTree


def public_records(file):
    csv.field_size_limit(32000000)
    with zipfile.ZipFile(file) as z, z.open("has2023_master.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
            if row["split"] != "public":
                continue
            marks = ast.literal_eval(row["change_points"])
            names = ast.literal_eval(row["activities"])
            assert len(names) == len(marks) + 1
            fields = [a + "-" + kind for kind in ("acc", "gyro") for a in "xyz"]
            arrays = [np.fromstring(row[k].strip()[1:-1], dtype=float, sep=",") for k in fields]
            n = max(map(len, arrays))
            if not all(len(a) in (0, n) for a in arrays) or n <= max(marks, default=0):
                raise ValueError(f"Unaligned HAS series {row['ts_id']}")
            values = np.column_stack([a if len(a) else np.full(n, np.nan) for a in arrays])
            yield (
                "has-" + row["ts_id"],
                values,
                [(t, "activity_transition") for t in marks],
                {"fields": fields, "activities": names, "group": row["group"]},
            )


@njit
def next_loss(zs, fixed, rolling):
    f = a = 0.0
    count = 0
    for j in range(len(zs)):
        z = zs[j]
        if z < 0:
            continue
        count += 1
        for b in range(4):
            label = 1.0 if z == b else 0.0
            f += (fixed[j, b] - label) ** 2
            a += (rolling[j, b] - label) ** 2
            rolling[j, b] += (label - rolling[j, b]) / 24
    return min(1.0, f / (2 * count)), min(1.0, a / (2 * count))


class Marginal:
    def __init__(self, x, block):
        n = len(x) // block
        x = np.where(np.isfinite(x), x, np.nan)
        if block > 1:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="All-NaN slice encountered", category=RuntimeWarning)
                x = np.nanmedian(x[: n * block].reshape(n, block, -1), axis=1)
        w = max(8, min(256, n // 10))
        if w >= n:
            raise ValueError("too short to forecast")
        cols = np.flatnonzero(np.isfinite(x[:w]).sum(axis=0) >= max(4, (w + 1) // 2))
        symbols = np.full((n, len(cols)), -1, np.int8)
        self.initial = np.empty((len(cols), 4))
        for j, c in enumerate(cols):
            raw = x[:, c]
            valid = np.isfinite(raw)
            ref = np.sort(raw[:w][valid[:w]])
            v = raw[valid]
            symbols[valid, j] = np.minimum(
                3, 2 * (ref.searchsorted(v, "left") + ref.searchsorted(v, "right")) // len(ref)
            )
            prefix = symbols[:w, j]
            self.initial[j] = np.bincount(prefix[prefix >= 0], minlength=4) / len(ref)
        valid = (symbols[w:] >= 0).any(axis=1)
        self.rows = symbols[w:][valid]
        self.horizon = n - w
        self.clock = ((np.arange(w, n) + 1) * block - 1)[valid]

    def stream(self):
        fixed = self.initial.copy()
        control = fixed.copy()
        for row in self.rows:
            promote = yield next_loss(row, fixed, control)
            if promote:
                fixed[:] = control


class Supervised:
    def __init__(self, data):
        train = data[:2048, :-1]
        sd = train.std(axis=0)
        self.x = (data[:, :-1] - train.mean(axis=0)) / np.where(sd > 0, sd, 1)
        classes = np.array([2, 3, 4, 5, 11, 12])
        y = classes.searchsorted(data[:, -1])
        assert np.array_equal(classes[y], data[:, -1])
        self.labels = np.eye(len(classes))[y]
        self.horizon = len(data) - 2048
        self.clock = np.arange(2048, len(data))

    def stream(self):
        frozen = 0
        for start in range(2048, len(self.x), 128):
            current = self.x[start : start + 128]
            recent = start - 2048
            batches = []
            for offset in (frozen, recent):
                tree = cKDTree(self.x[offset : offset + 2048])
                _, neighbors = tree.query(current, k=5, workers=1)
                pred = self.labels[neighbors + offset].mean(axis=1)
                batches.append(0.5 * np.square(pred - self.labels[start : start + len(current)]).sum(axis=1))
            for i, control in enumerate(batches[1]):
                promote = yield float(batches[int(frozen == recent)][i]), float(control)
                if promote:
                    frozen = recent
