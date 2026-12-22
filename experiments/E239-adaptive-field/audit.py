"""Independent read-only audit from E233 errors and E238's verified raw flag coordinates."""

import gzip
import hashlib
import json
import math
import runpy
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit
from scipy.special import gammaln

if not __debug__:
    raise RuntimeError("Run without -O")

here = Path(__file__).resolve().parent
raw = here / "results"
old = here.parent / "E238-markov-field" / "results"


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unpack(folder, rec):
    buf = (folder / rec["file"]).read_bytes()
    assert sha(buf) == rec["sha256"]
    src = gzip.decompress(buf)
    assert sha(src) == rec.get("json_sha256", rec.get("raw_sha256"))
    return json.loads(src)


man = read(raw / "manifest.json")
report = read(here / "report/summary.json")
oldman = read(old / "manifest.json")
pins = 0
for folder, group in (
    (here, read(here / "report/sha256.json")),
    (Path("."), man["inputs"]["sha256"]),
    (Path("."), man["original"]["sha256"]),
):
    for name, h in group.items():
        assert sha((folder / name).read_bytes()) == h, name
        pins += 1
for key in ("pilot", "continuous"):
    assert sha((raw / (key + ".json")).read_bytes()) == man[key + "_sha256"]
    pins += 1
print("pins", pins, flush=True)
N = 1441
a = gammaln(0.5 + np.arange(N)) - gammaln(0.5)
matrix = (a[:, None] + a[None, :]) - gammaln(1 + np.arange(N)[:, None] + np.arange(N)[None, :])
lookup = np.array([i * math.log(i) if i else 0 for i in range(N)])


@njit
def path_log_p(bits, j, b):
    # For every t enumerate all splits, integrate both parts from scratch.
    h = len(bits) - 720
    result = np.zeros(h)
    pref = np.zeros((len(bits), 4), np.int64)
    for k in range(1, len(bits)):
        for i in range(4):
            pref[k, i] = pref[k - 1, i]
        pref[k, 2 * bits[k - 1] + bits[k]] += 1
    for t in range(1, h + 1):
        u, v, w, z = pref[719 + t]
        d = b[u] + b[v] + b[w] + b[z] - b[u + v] - b[w + z]
        x = 0.0
        for i in range(719, 719 + t):
            p, q, r, s = pref[i]
            x += math.exp(j[p, q] + j[r, s] + j[u - p, v - q] + j[w - r, z - s] - d)
        x += (h - t) * math.exp(j[u, v] + j[w, z] - d)
        result[t - 1] = math.log(x / h)
    return result


@lru_cache(maxsize=250000)
def row(u, v):
    return (
        math.factorial(2 * u) * math.factorial(2 * v) // (math.factorial(u) * math.factorial(v) * math.factorial(u + v))
    )


def kt(n):
    return row(n[0], n[1]) * row(n[2], n[3])


def ways(first, n):
    if min(n) < 0 or first + n[1] - n[2] not in (0, 1):
        return 0
    k = 1
    for count, runs in ((n[0], n[2] + 1 - first), (n[3], n[1] + first)):
        if runs == 0:
            if count:
                return 0
        else:
            k *= math.comb(count + runs - 1, count)
    return k


def ranks(bits, c):
    first = int(bits[0])
    last = int(bits[-1])
    edges = bits[:-1] * 2 + bits[1:]
    pre = 718 + c
    length = len(edges) - pre
    n = np.bincount(edges, minlength=4).tolist()
    score = math.prod(kt(np.bincount(y, minlength=4).tolist()) for y in (edges[:pre], edges[pre:]))
    upper = total = 0
    for flips in range(min(n[1] + n[2], length) + 1):
        mid = last ^ (flips % 2)
        inc = (flips + last - mid) // 2
        for ones in range(max(0, length - flips - n[0]), min(n[3], length - flips) + 1):
            post = (length - flips - ones, inc, flips - inc, ones)
            before = tuple(u - v for u, v in zip(n, post, strict=True))
            m = ways(first, before) * ways(mid, post)
            if not m:
                continue
            total += m
            if kt(before) * kt(post) >= score:
                upper += m
    assert total == ways(first, n)
    orig = F(upper, total)
    inside = (n[1] + n[2]) <= 6
    pure = bool(np.all(bits[: pre + 1] == first) and np.all(bits[pre + 1 :] != first))
    gamma = F(1, pre + 2 * math.isqrt(pre * (pre - 1) // 2))
    fixed = gamma if pure else gamma + (1 - gamma) * orig if inside else orig
    return orig, fixed, inside, pure


def audit_block(x, block, previous):
    log = path_log_p(x, matrix, lookup)
    assert np.isfinite(log).all()
    error = max(abs(np.log(np.array(block["p_now"], float)) + np.maximum(log, 0)))
    gap = min(abs(log - math.log(2000)))
    assert error < 1e-8 and gap > 1e-8
    cross = set((np.flatnonzero(log >= math.log(2000)) + 1).tolist())
    assert sorted(cross) == block["crossings"]
    assert [r[:3] for r in previous["flags"]] == [r[:3] for r in block["flags"]]
    flag = defaultdict(set)
    for tick, point, names, p in block["flags"]:
        assert point == block["start"] + tick - 1 and p == block["p_now"][tick - 1]
        for name in ["or", *names]:
            flag[name].add(tick)
    flag["standalone"] = set(range(1, len(x) - 719))
    return cross, flag, error, gap


def paired(old, new):
    return ("neither", "gained", "lost", "both")[2 * bool(old) + bool(new)]


worst = 0.0
closest = 1.0
results = defaultdict(Counter)
loader = runpy.run_path(str(here.parent / "E233-block-labels/run.py"))
for j, (name, bits, marks, times) in enumerate((*loader["insects"]({}), *loader["uci"]({}))):
    meta = man["files"][j]
    assert name == meta["name"] and sha(bits.tobytes()) == meta["loss_sha256"]
    log = unpack(raw, read(raw / "continuous.json")["logs"][j])
    previous = unpack(old, read(old / "continuous.json")[j])
    wins = unpack(raw, man["windows"][j])
    earlier = unpack(old, oldman["windows"][j])
    ss = report["by_file"][name]
    issues = defaultdict(set)
    joint = defaultdict(set)
    available = defaultdict(set)
    thresholds = set()
    counts = results[meta["source"]]
    rules = list(ss["alerts"])
    for k, (b, past) in enumerate(zip(log, previous, strict=True), 1):
        idx = 720 * k
        assert idx == b["start"]
        cross, flags, err, margin = audit_block(bits[idx - 720 : idx + 720], b, past)
        worst = max(worst, err)
        closest = min(closest, margin)
        thresholds.update(idx + t - 1 for t in cross)
        for key in rules:
            common = cross & flags[key]
            joint[key].update(idx + t - 1 for t in common)
            available[key].update(idx + t - 1 for t in flags[key])
            assert min(common, default=None) == b["alerts"][key]
            if common:
                issues[key].add(idx + min(common) - 1)
    assert len(thresholds) == ss["threshold"]["standalone"]["count"]
    for key in rules:
        assert len(issues[key]) == ss["alerts"][key]["count"]
    counts["OR_issues"] += len(issues["or"])
    counts["blocks"] += len(log)
    plan_hits = Counter()
    live_hits = Counter()
    for a0, w, prev in zip(marks, wins, earlier, strict=True):
        assert a0 == w["index"] and w["stop_exclusive"] == a0 + 192
        sel = set(range(a0, a0 + 192))
        x = bits[a0 - 864 : a0 + 192]
        dif = 864 * int(x[864:].sum()) - 192 * int(x[:864].sum())
        direction = (
            "rise_030" if 10 * dif >= 3 * 864 * 192 else "rise_small" if dif > 0 else "fall" if dif < 0 else "equal"
        )
        assert direction == w["direction"]
        counts["windows"] += 1
        counts["already_crossing"] += int(a0 - 1 in thresholds and a0 % 720 != 0)
        counts["cross"] += int(bool(sel & thresholds))
        for key in rules:
            hit = sel & issues[key]
            eligible = sel & joint[key]
            status = (
                "no_crossing"
                if not sel & thresholds
                else "no_flag"
                if not sel & available[key]
                else "different_tick"
                if not eligible
                else "spent"
                if not hit
                else "hit"
            )
            assert status == w["explanation"][key]["reason"]
            assert w["pairs"]["continuous_E238"][key] == paired(prev["alerts"][key], hit)
            assert bool(hit) == bool(w["alerts"][key])
            if hit:
                live_hits[key] += 1
                assert w["alerts"][key]["lag"] == min(hit) - a0
                if times is not None:
                    assert w["alerts"][key]["seconds"] == times[min(hit)] - times[a0]
            if key == "or":
                counts[status] += 1
                if hit:
                    counts["live_" + direction] += 1
        pl = w["planned"]
        _, signs, err, margin = audit_block(x, pl, prev["planned"])
        worst = max(worst, err)
        closest = min(closest, margin)
        for c in (144, 145, 146):
            detail = pl["cuts"][str(c)]
            orig, fixed, inside, pure = ranks(x, c)
            assert (orig, fixed, inside, pure) == (F(detail["r"]), F(detail["p_fixed"]), detail["B"], detail["D_star"])
            for key in rules:
                gate = max(signs[key], default=0) >= c
                r = gate and orig <= F(1, 2000)
                hit = gate and fixed <= F(1, 2000)
                assert detail["alerts"][key] == (336 if hit else None)
                assert detail["raw_alerts"][key] == (336 if r else None)
                plan_hits[c, key] += int(hit)
                if c == 145:
                    assert w["pairs"]["planned_E238"][key] == paired(prev["planned"]["alerts"][key], hit)
                if key == "or":
                    counts[str(c)] += int(hit)
                    if c == 145:
                        counts["B"] += inside
                        counts["D"] += pure
                        counts["raw_rank"] += r
                        counts["lost"] += int(r and not hit)
                        if hit:
                            counts["plan_" + direction] += 1
    for key in rules:
        assert live_hits[key] == ss["alerts"][key]["hits"]
        for c in (144, 145, 146):
            assert plan_hits[c, key] == ss["planned"][str(c)]["rules"][key]["hits"]
    print(name, len(log), len(marks), live_hits["or"], flush=True)
print("max error", worst, "min gap", closest)
print(json.dumps(results, indent=2))
