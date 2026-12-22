"""Small deterministic E175 validation independent of bank fitting and the simulation."""

import math

import numpy as np
from engine import HORIZON, _scan, bank, batch_banks, first
from river import drift

from fleetcal.confirmation import FleetConfirmation


def _direct(path):
    """River internals, all complete windows and all possible post-flag starts."""
    scores = np.full((HORIZON, 5), -np.inf)
    ph = drift.PageHinkley(mode="up", delta=0.01, threshold=8)
    flags = []
    bits = path.tolist()
    ratios = [math.log(0.25 / 0.15) if y else math.log(0.75 / 0.85) for y in bits]
    sums = np.cumsum([0.0] + ratios)
    for t, bit in enumerate(bits, 1):
        ph.update(bit)
        if ph.drift_detected:
            scores[t - 1, 0] = ph._sum_increase - ph._min_increase
        if t >= 64:
            scores[t - 1, 1] = sum(bits[t - 64 : t])
        scores[t - 1, 2] = sums[t] - min(sums[: t + 1])
        for j, s in enumerate(flags, 1):
            m = sum(bits[s:t])
            for i, r in enumerate((0.4, 0.25), 3):
                score = (
                    m * math.log(r / 0.15)
                    + (t - s - m) * math.log((1 - r) / 0.85)
                    - 0.3 * (r - 0.15) / (0.15 * 0.85)
                    - math.log(j * (j + 1))
                )
                scores[t - 1, i] = max(score, scores[t - 1, i])
        if ph.drift_detected:
            flags.append(t)
    return scores


def _expected(scores, u, thresholds):
    out = np.zeros(7, np.int16)
    for col, series in enumerate(scores.T):
        cut = tuple(thresholds[col])
        for t, value in enumerate(series, 1):
            if np.isfinite(value) and (value, u) > cut:
                out[col] = t
                break
        if not np.isfinite(series).any() and (-np.inf, u) > cut:
            out[col] = HORIZON
    for col in (3, 4):
        hit = np.flatnonzero(scores[:, col] >= math.log(2000))
        out[col + 2] = hit[0] + 1 if len(hit) else 0
    return out


def _reference_time(path, flags, r):
    # A single address with alpha=0.0005 uses exactly the local threshold 2000.
    state = FleetConfirmation(1, alpha=0.0005, mode="first", alternatives=(r,))
    for y, flag in zip(path, flags, strict=True):
        batch = state.update([y], [flag])
        if batch.rows[0].alert:
            return batch.time
    return 0


def smoke():
    """Check all scores and times, strict ties, empty histories and one last-tick flag."""
    bits = np.zeros((6, HORIZON), np.uint8)
    bits[1, 144:168] = 1
    bits[2] = np.tile(np.repeat([0, 1], [110, 70]), 4)
    bits[3, 144::3] = 1
    bits[4, -9:] = 1
    bits[5] = np.tile([1, 0, 0, 0, 0, 0], 120)
    u = np.array([0.75, 0.25, 0.4, 0.33, 0.15, 0.95], np.float64)
    reference = []
    actual = []
    for path, tie in zip(bits, u, strict=True):
        direct = _direct(path)
        exact = np.empty_like(direct)
        peaks = _scan(path, tie, None, None, exact)
        # Exact pre-reset internal PH values on flags, -inf elsewhere.
        np.testing.assert_array_equal(exact[:, :2], direct[:, :2])
        np.testing.assert_allclose(exact[:, 2:], direct[:, 2:], rtol=1e-12, atol=1e-10)
        np.testing.assert_array_equal(peaks, exact.max(axis=0))
        reference.append(direct)
        actual.append(exact)
    assert np.isfinite(reference[2][:, 0]).sum() >= 3
    np.testing.assert_array_equal(np.flatnonzero(np.isfinite(reference[4][:, 0])), [719])
    assert np.isneginf(reference[4][:, 3:]).all()
    # Independent first times by inspection of all numerical scores, safely
    # away from round-off ties, plus a separate test of exact floating ties.
    cuts = np.tile(np.array([[8.1, 0.5], [21, 0.5], [2.7, 0.5], [4.3, 0.5], [3.1, 0.5]]), (len(bits), 1, 1))
    output = first(bits, u, cuts)
    assert output.dtype == np.int16 and output.shape == (len(bits), 7)
    for i, series in enumerate(reference):
        np.testing.assert_array_equal(output[i], _expected(series, u[i], cuts[i]))
        for col, r in enumerate((0.4, 0.25), 5):
            assert output[i, col] == _reference_time(bits[i], np.isfinite(series[:, 0]), r)
    assert output[2, 5] and output[2, 6]
    # Empty banks give an atom at -inf. The U tie-break must be postponed
    # to the end of a path that never produced a score, even for post-flag Z.
    inactive = bank(bits[:1], u[:1])
    assert inactive.shape == (5, 2) and inactive.dtype == np.float64
    np.testing.assert_array_equal(inactive[:, 1], np.repeat(u[0], 5))
    high = np.full(len(bits), 0.99)
    vacancy = first(bits, high, np.tile(inactive, (len(bits), 1, 1)))
    np.testing.assert_array_equal(vacancy[0, :5], [720, 64, 1, 720, 720])
    np.testing.assert_array_equal(vacancy[4, [0, 3, 4]], [720, 720, 720])
    assert vacancy[1, 3] == vacancy[1, 4] == vacancy[1, 0] + 1
    # Same score and U cannot win. Slightly increasing U crosses exactly at
    # the first occurrence of that score, or at the very end for an empty path.
    tied = np.stack([bank(bits[i : i + 1], u[i : i + 1]) for i in range(len(bits))])
    equality = first(bits, u, tied)
    assert not equality[:, :5].any()
    larger = np.nextafter(u, 1.0)
    above = first(bits, larger, tied)
    for i, scores in enumerate(actual):
        np.testing.assert_array_equal(above[i], _expected(scores, larger[i], tied[i]))
        np.testing.assert_array_equal(tied[i, :, 0], scores.max(axis=0))
    # Compare all bank selections to Python tuple order, including duplicates.
    ids = np.array([[0, 0, 5], [1, 2, 3], [2, 2, 4]])
    uniforms = np.array([[0.55, 0.8, 0.1], [0.2, 0.4, 0.7], [0.1, 0.8, 0.6]])
    banks = batch_banks(bits[ids], uniforms)
    assert banks.shape == (3, 5, 2) and banks.dtype == np.float64
    for block, paths in enumerate(ids):
        expected = [
            max((actual[path][:, j].max(), uniforms[block, i]) for i, path in enumerate(paths)) for j in range(5)
        ]
        np.testing.assert_array_equal(banks[block], expected)
        np.testing.assert_array_equal(bank(bits[paths], uniforms[block]), expected)
    print(
        "E175 smoke OK: 6 complete paths, River PH8, window, CUSUM, all flag starts, class decisions and lexical ties",
        flush=True,
    )


if __name__ == "__main__":
    smoke()
