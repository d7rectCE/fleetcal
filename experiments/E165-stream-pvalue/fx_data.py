"""Подготовка синхронных часовых наблюдений по пяти локальным рядам E165."""

import csv
import hashlib
import io
from pathlib import Path

import numpy as np

PAIRS = ("AUDUSD", "EURUSD", "GBPUSD", "NZDUSD", "USDCAD")
HEADER = ["<DATE>", "<TIME>", "<OPEN>", "<HIGH>", "<LOW>", "<CLOSE>", "<TICKVOL>", "<VOL>", "<SPREAD>"]
HISTORY = 256
RANK = 231


def _read(raw: bytes, filename: str) -> tuple[np.ndarray, np.ndarray]:
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t")
    if next(reader, None) != HEADER:
        raise ValueError(f"{filename}: unexpected H1 header")
    stamps, closes = [], []
    for row in reader:
        if len(row) != len(HEADER) or len(row[1]) != 8:
            raise ValueError(f"{filename}:{reader.line_num}: unexpected H1 row")
        stamps.append(row[0].replace(".", "-") + "T" + row[1])
        closes.append(float(row[5]))
    times = np.asarray(stamps, dtype="datetime64[s]")
    close = np.asarray(closes, dtype=np.float64)
    if not len(times) or np.any(np.isnat(times)) or np.any(times[1:] <= times[:-1]):
        raise ValueError(f"{filename}: missing, duplicate or unordered times")
    if np.any(times != times.astype("datetime64[h]")) or not np.all(np.isfinite(close) & (close > 0)):
        raise ValueError(f"{filename}: invalid hour or close")
    return times, close


def load_fx(folder: Path) -> tuple[np.ndarray, np.ndarray, list[str], dict]:
    """Return original end timestamps and |Δ log Close| on shared one-hour transitions."""
    data = []
    files = {}
    for pair in PAIRS:
        filename = f"{pair}rfd_H1_1.csv"
        raw = (folder / filename).read_bytes()
        times, close = _read(raw, filename)
        keep = (times >= np.datetime64("2011-01-01")) & (times < np.datetime64("2026-01-01"))
        files[filename] = {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "rows": len(times),
            "rows_2011_2025": int(keep.sum()),
        }
        data.append((times[keep], close[keep]))

    common = data[0][0]
    for times, _ in data[1:]:
        common = np.intersect1d(common, times, assume_unique=True)
    hourly = np.diff(common) == np.timedelta64(1, "h")
    if not np.any(hourly):
        raise ValueError("No common one-hour transitions")
    prices = np.column_stack([close[np.searchsorted(times, common)] for times, close in data])
    changes = np.abs(np.diff(np.log(prices), axis=0))[hourly]
    ends = common[1:][hourly]
    meta = {
        "files": files,
        "common_rows": len(common),
        "excluded_gap_transitions": int((~hourly).sum()),
        "hourly_transitions": len(ends),
        "first_end": str(ends[0]),
        "last_end": str(ends[-1]),
    }
    return ends, changes, list(PAIRS), meta


def misses(changes: np.ndarray) -> np.ndarray:
    """Strict exceedance of the 231st smallest of the previous 256 retained changes."""
    x = np.asarray(changes, dtype=np.float64)
    if x.ndim != 2 or not np.all(np.isfinite(x)) or np.any(x < 0):
        raise ValueError("Expected finite nonnegative changes in a time-by-series matrix")
    out = np.empty((max(len(x) - HISTORY, 0), x.shape[1]), dtype=np.uint8)
    if not len(out):
        return out
    past = np.lib.stride_tricks.sliding_window_view(x[:-1], HISTORY, axis=0)
    current = x[HISTORY:, :, None]
    # Count strictly smaller values to preserve ties and avoid sorting every window.
    for start in range(0, len(out), 4096):
        block = slice(start, start + 4096)
        out[block] = np.count_nonzero(past[block] < current[block], axis=-1) >= RANK
    return out


if __name__ == "__main__":
    history = np.tile(np.arange(256)[:, None], (1, 5))
    sample = np.vstack((history, [230, 231, 229, 230.5, 0], [231, 231, 500, 0, 0]))
    expected = [sample[t] > np.sort(sample[t - 256 : t], axis=0)[230] for t in (256, 257)]
    np.testing.assert_array_equal(misses(sample), expected)
    np.testing.assert_array_equal(misses(sample[:-1]), [[0, 1, 0, 1, 0]])
    assert misses(history).shape == (0, 5)
