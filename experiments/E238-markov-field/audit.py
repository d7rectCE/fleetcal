"""Independent check of E238 against the frozen E233 inputs. Run from code."""

import gzip
import hashlib
import json
import math
import runpy
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit
from river import drift
from scipy.special import xlogy

if not __debug__:
    raise RuntimeError("Run without -O")

here = Path(__file__).resolve().parent
raw = here / "results"


def load(p):
    return json.loads(p.read_bytes())


def sha(b):
    return hashlib.sha256(b).hexdigest()


manifest = load(raw / "manifest.json")
report = load(here / "report/summary.json")
legacy = runpy.run_path(str(here.parent / "E233-block-labels/run.py"))
files = 0
for folder, pins in [
    (here, load(here / "report/sha256.json")),
    (Path("."), manifest["inputs"]["sha256"]),
    (Path("."), manifest["replay"]["sha256"]),
]:
    for name, sig in pins.items():
        assert sha((folder / name).read_bytes()) == sig, name
        files += 1
for key in ["pilot", "continuous"]:
    assert sha((raw / (key + ".json")).read_bytes()) == manifest[key + "_sha256"]
    files += 1


def archive(row):
    encoded = (raw / row["file"]).read_bytes()
    plain = gzip.decompress(encoded)
    assert sha(encoded) == row["sha256"] and sha(plain) == row["raw_sha256"]
    return json.loads(plain)


@njit
def charts(bits):
    # Independent exhaustive enumeration of all allowed suffixes.
    masks = np.zeros((len(bits), 2), np.bool_)
    left = right = 0
    for i in range(len(bits)):
        a = 0
        for j in range(i, min(left, right) - 1, -1):
            a += 20 * int(bits[j]) - 3
            if a <= 0:
                continue
            w = i - j + 1
            if j >= left and 16 * a * a >= 51 * (w + 20) ** 2:
                left = i + 1
                masks[i, 0] = True
            if j >= right and a * a >= 25 * 51 * w:
                right = i + 1
                masks[i, 1] = True
    return masks


def gates(bits):
    names = ["adwin", "ddm", "ph", "cusum", "zmax"]
    models = [drift.ADWIN(), drift.binary.DDM(), drift.PageHinkley(mode="up", threshold=8, delta=0.01)]
    flags = {name: set() for name in names}
    charts_mask = charts(bits.astype(np.int64))
    for t, b in enumerate(bits, 1):
        for name, model in zip(names[:3], models, strict=True):
            model.update(int(b))
            if model.drift_detected:
                flags[name].add(t)
        for k in (0, 1):
            if charts_mask[t - 1, k]:
                flags[names[k + 3]].add(t)
    flags["or"] = set.union(*flags.values())
    flags["standalone"] = set(range(1, len(bits) + 1))
    return flags


P = np.log([0.94, 0.06, 0.34, 0.66])
Q = np.log([0.82, 0.18, 0.22, 0.78])
cut = math.log(2000)


def ml(n):
    xy = n.reshape(-1, 2, 2)
    return xlogy(xy, xy / np.maximum(1, xy.sum(axis=-1, keepdims=True))).sum(axis=(1, 2))


def replay(x, block, planned):
    h = len(x) - 720
    z = x[1:] + 2 * x[:-1]
    tab = (z[:, None] == np.arange(4)).cumsum(axis=0)[718:]
    # Divide all date likelihoods by the full P likelihood.
    ratio = np.r_[0, np.cumsum((Q - P)[z[719:]])]
    den = ml(tab[1:])
    dates = ratio[1:] + np.logaddexp.accumulate(-ratio[:-1])
    logm = (
        (tab[1:] @ P)
        - den
        + np.logaddexp(
            dates, np.log(np.maximum(1, np.arange(h - 1, -1, -1))) * 1.0 + np.where(np.arange(h) == h - 1, -np.inf, 0)
        )
        - np.log(h)
    )
    assert np.max(abs(np.maximum(logm, 0) + np.log(np.array(block["p_now"], float)))) < 1e-8
    mask = gates(x[720:])
    events = [
        [t, block["start"] + t - 1, [k for k in list(mask)[:5] if t in mask[k]], block["p_now"][t - 1]]
        for t in sorted(mask["or"])
    ]
    assert events == block["flags"]
    if planned:
        fixed = rank(x)
        assert Fraction(block["p_fixed"]) == fixed
        decisions = {
            k: 336 if fixed <= Fraction(1, 2000) and max(v, default=0) >= 145 else None for k, v in mask.items()
        }
    else:
        assert np.min(np.abs(logm - cut)) > 1.0e-8
        crossings = set((np.flatnonzero(logm >= cut) + 1).tolist())
        assert sorted(crossings) == block["crossings"]
        decisions = {k: min(v & crossings, default=None) for k, v in mask.items()}
    assert decisions == block["alerts"]
    return tab, den, ratio, logm


@lru_cache(maxsize=40000)
def ways(start, zeros, up, down, ones):
    if min(zeros, up, down, ones) < 0:
        return 0
    if start + up - down not in (0, 1):
        return 0
    value = 1
    for out, loops in [(down + 1 - start, zeros), (up + start, ones)]:
        if out == 0:
            if loops:
                return 0
        else:
            value *= math.comb(out - 1 + loops, loops)
    return value


def tables(last):
    # Enumerate suffixes by number of switches and ones, then sum whole ties.
    rows = []
    for switches in range(193):
        boundary = last ^ (switches % 2)
        up = (switches + last - boundary) // 2
        for loops in range(193 - switches):
            n = (192 - switches - loops, up, switches - up, loops)
            count = ways(boundary, *n)
            if count:
                rows.append((score(n), n, count))
    return sorted(rows, reverse=True)


def score(n):
    return math.prod(
        base ** int(k) for base, k in zip((41 * 17 * 11, 3 * 47 * 17 * 11, 11 * 47 * 11, 13 * 47 * 17), n, strict=True)
    )


groups = [tables(0), tables(1)]


def rank(x):
    first = int(x[0])
    edges = 2 * x[:-1] + x[1:]
    total = np.bincount(edges, minlength=4).tolist()
    s = score(np.bincount(edges[-192:], minlength=4))
    upper = 0
    for key, n, weight in groups[int(x[-1])]:
        if key < s:
            break
        prefix = [i - j for i, j in zip(total, n, strict=True)]
        upper += ways(first, *prefix) * weight
    return Fraction(upper, ways(first, *total))


print("hashes", files, flush=True)
for j, (name, bits, marks, times) in enumerate((*legacy["insects"]({}), *legacy["uci"]({}))):
    spec = manifest["files"][j]
    assert name == spec["name"] and sha(bits.tobytes()) == spec["loss_sha256"]
    assert spec["labels_sha256"] == sha((json.dumps(marks, indent=2) + "\n").encode())
    if times is not None:
        assert spec["times_sha256"] == sha(times.tobytes())
    blocks = archive(load(raw / "continuous.json")[j])
    windows = archive(manifest["windows"][j])
    assert len(blocks) == len(bits) // 720 - 1 and len(windows) == len(marks)
    cache = {}
    issues = []
    raw_or = 0
    for b, block in enumerate(blocks, 1):
        assert block["start"] == b * 720
        cache[b] = replay(bits[(b - 1) * 720 : (b + 1) * 720], block, False)
        raw_or += len(block["flags"])
        if block["alerts"]["or"] is not None:
            issues.append(b * 720 + block["alerts"]["or"] - 1)
    stage = np.zeros(4, dtype=int)
    hits = []
    planned = plus = 0
    causes = Counter()
    for a, row in zip(marks, windows, strict=True):
        assert row["index"] == a and row["stop_exclusive"] == a + 192
        x = bits[a - 864 : a + 192]
        replay(x, row["planned"], True)
        planned += int(row["planned"]["alerts"]["or"] is not None)
        plus += int(10 * (864 * int(sum(x[864:].tolist())) - 192 * int(sum(x[:864].tolist()))) >= 3 * 864 * 192)
        observed = []
        for t, rec in enumerate(row["likelihood"]["ticks"], a):
            assert rec[0] == t
            b, r = divmod(t, 720)
            tab, den, ratio, logm = cache[b]
            starts = tab[: min(r + 2, 720)]
            end = tab[r + 1]
            after = end - starts
            g = ml(starts)
            L = np.array(
                [
                    (g + ml(after)).max() - den[r],
                    (g + after @ Q).max() - den[r],
                    end @ P + ratio[r + 1] - min(ratio[: len(starts)]) - den[r],
                    logm[r],
                ]
            )
            assert max(abs(L - rec[1:5])) < 1e-8 and min(abs(L - cut)) > 1e-8
            assert list(L >= cut) == rec[8:]
            observed.append(L)
        assert len(observed) == 192
        stage += np.max(observed, axis=0) >= cut
        lag = min((i - a for i in issues if a <= i < a + 192), default=None)
        if lag is not None:
            hits.append(lag)
            assert lag == row["alerts"]["or"]["lag"]
            if times is not None:
                assert times[a + lag] - times[a] == row["alerts"]["or"]["seconds"]
        causes[row["explanation"]["or"]["cause"]] += 1
    result = report["by_file"][name]
    assert list(stage) == list(result["stage_hits"].values())
    assert result["planned"]["alerts"]["or"] == planned and result["planned"]["plus_030"] == plus
    assert raw_or == result["raw"]["or"]["count"] and len(hits) == result["alerts"]["or"]["hits"]
    print(name, len(blocks), len(marks), stage, raw_or, len(issues), hits, planned, plus, dict(causes), flush=True)
print("passed")
