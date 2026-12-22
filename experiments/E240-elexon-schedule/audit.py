"""Independent E240 audit from the cached BMRS replies. Run from code.

Contains BMRS data © Elexon Limited copyright and database right 2026.
"""

import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from numba import njit
from river import drift

if not __debug__:
    raise RuntimeError("Run without -O")

here = Path(__file__).resolve().parent
raw = here / "results"
cache = here.parents[2] / "tmp/elexon-forecast"


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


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


def probabilities(bits):
    # Rebuild the integrated split likelihoods by enumeration of all starts.
    counts = [(0, 0, 0, 0)]
    for left, right in pairwise(bits):
        new = list(counts[-1])
        new[int(2 * left + right)] += 1
        counts.append(tuple(new))
    kts = [kt(n) for n in counts]
    for j in range(720, len(bits)):
        t = j - 719
        total = counts[j]
        mixture = (720 - t) * kts[j]
        for i in range(719, j):
            a, b, c, d = counts[i]
            mixture += kts[i] * row(total[0] - a, total[1] - b) * row(total[2] - c, total[3] - d)
        ml = F(math.prod(u**u for u in total), math.prod(r**r for r in (sum(total[:2]), sum(total[2:]))))
        yield min(F(1), ml * F(720 * 4**j, mixture))


def stamp(t):
    return t.isoformat().replace("+00:00", "Z") if t else None


def publications(day, requests):
    by = defaultdict(set)
    assert len({q["file"] for q in requests}) == len(requests)
    for rec in requests:
        assert rec["episode"] == day and rec["status"] == 200
        packed = (cache / rec["file"]).read_bytes()
        contents = gzip.decompress(packed)
        assert sha(packed) == rec["gz_sha256"] and sha(contents) == rec["sha256"]
        records = json.loads(contents, parse_float=Decimal)["data"]
        assert len(records) == rec["rows"]
        for obs in records:
            kind = obs["dataset"]
            assert kind == rec["dataset"]
            if kind == "NDF" and obs["boundary"] != "N":
                continue
            by[kind, datetime.fromisoformat(obs["startTime"])].add(
                (
                    datetime.fromisoformat(obs["publishTime"]),
                    F(obs["demand"]),
                    obs["settlementDate"],
                    obs["settlementPeriod"],
                )
            )
    return by


def rebuild(date, rows, by, stats):
    offset = timedelta(hours=int(date.month == 8))
    step = timedelta(minutes=30)
    first = date - offset - 864 * step
    ready = first
    losses = {}
    assert len(rows) == 1440
    for i, r in enumerate(rows):
        t = first + i * step
        local = t + offset
        period = 1 + i % 48
        far = local.replace(hour=13, minute=0) - timedelta(days=1)
        assert [r[k] for k in ("i", "start", "end", "now_cut", "far_cut", "period", "settlement_date")] == [
            i,
            stamp(t),
            stamp(t + step),
            stamp(t - step),
            stamp(far),
            period,
            str(local.date()),
        ]
        values = {}
        for key, cut in (("now", t - step), ("far", far), ("actual", t + step)):
            fact = key == "actual"
            records = by["INDO" if fact else "NDF", t]
            if fact:
                assert not any(x[0] < cut for x in records) and not r["early_INDO"]
            keep = [x for x in records if (x[0] >= cut if fact else x[0] <= cut)]
            if not keep:
                assert fact and stamp(t) == "2023-12-29T03:30:00Z"
                assert r["errors"] == ["actual_missing"] and r["available"] is None
                ready = None
                stats["missing"] += 1
                break
            pub = (min if fact else max)(x[0] for x in keep)
            ((_, value, settle, number),) = [x for x in keep if x[0] == pub]
            assert value > 0 and settle == str(local.date()) and number == period
            assert stamp(pub) == r[key]["published"] and value == F(r[key]["mw"])
            values[key] = value
            if fact:
                ready = max(ready, pub) if ready else None
                assert r["delay_s"] == (pub - cut).total_seconds()
                stats["blocked"] += int(bool(ready and ready > pub))
            stats["vintages"] += 1
        else:
            assert r["available"] == stamp(ready) and not r["errors"]
            stats["complete"] += 1
            stats["prefix"] += int(ready is not None)
            y = values["actual"]
            for name, key in (("current", "now"), ("switched", "far" if i >= 864 else "now")):
                loss = abs(y - values[key])
                assert r[name] == int(50 * loss > y)
                losses[i, name] = (loss, loss / y, r[name])
    return losses


def verify_day(date, requests, stats):
    day = str(date.date())
    assert requests == read(raw / f"inputs-{day}.json")["requests"]
    obj = json.loads(gzip.decompress((raw / f"{day}.json.gz").read_bytes()))
    result = obj["result"]
    rows = obj["rows"]
    losses = rebuild(date, rows, publications(day, requests), stats)
    for group, i, j in [("early", 0, 864), ("post", 864, 1056), ("late", 1056, 1440), ("full", 0, 1440)]:
        q = result["quality"][group]
        ix = [k for k in range(i, j) if (k, "current") in losses]
        assert q["valid"] == len(ix) and q["different_bits"] == sum(
            rows[k]["current"] != rows[k]["switched"] for k in ix
        )
        for name in ("current", "switched"):
            mae, mape, errors = [sum(col) for col in zip(*(losses[k, name] for k in ix), strict=True)]
            assert q[name]["errors"] == errors
            for key, score in (("MAE_MW", mae), ("MAPE", mape), ("rate", F(errors))):
                assert math.isclose(q[name][key], float(score / len(ix)), rel_tol=1e-12)
    chunk = result["quality"]["post"]
    flags_success = {}
    for name in ("current", "switched"):
        a = result["arms"][name]
        length = next((k for k, r in enumerate(rows) if r["available"] is None), len(rows))
        assert a["received"] == length - 720 >= 336
        bits = np.array([r[name] for r in rows[:length]], dtype=np.int64)
        flags = gates(bits[720:])
        for key, ticks in a["raw_ticks"].items():
            assert sorted(flags[key]) == ticks
        for tick, names in a["flags"]:
            assert set(names) == {k for k in flags if k not in ("standalone", "or") and tick in flags[k]}
        assert [z[0] for z in a["flags"]] == sorted(flags["or"])
        stats["flag_ticks"] += len(flags["or"])
        _, fixed, _, pure = ranks(bits[:1056], 145)
        assert fixed == F(a["planned"]["p_fixed"]) and pure == a["D_star"]
        stats["fixed"] += 1
        crossed = set()
        for t, (p, saved) in enumerate(zip(probabilities(bits), a["p_now"], strict=True), 1):
            assert p == F(saved), (day, name, t)
            stats["now"] += 1
            if p <= F(1, 2000):
                crossed.add(t)
        assert sorted(crossed) == a["crossings"]
        for key, ticks in flags.items():
            gate = any(145 <= u <= 336 for u in ticks)
            tick = 336 if gate and fixed <= F(1, 2000) else None
            if key == "or":
                flags_success[name] = tick is not None
                stats["gate"] += gate
            for mode, target in (("planned", tick), ("continuous", min(ticks & crossed, default=None))):
                dec = a[mode]["decisions"][key]
                assert dec["tick"] == target and dec["timely"] == (target is not None and 145 <= target <= 336)
                assert dec["available"] == (rows[719 + target]["available"] if target else None)
                stats["decisions"] += 1
                if target:
                    stats[mode + "_" + key] += 1
    more = chunk["switched"]["errors"] > chunk["current"]["errors"]
    success = more and flags_success["switched"] and not flags_success["current"]
    assert result["primary"] == dict(
        flags_success, no_current=not flags_success["current"], more_misses=more, success=success
    )
    stats["successes"] += success
    stats["more_misses"] += more
    stats["more_MAE"] += int(chunk["switched"]["MAE_MW"] > chunk["current"]["MAE_MW"])
    print(day, flags_success, success, flush=True)


def main():
    stats = Counter()
    man = read(raw / "manifest.json")
    for folder, pins in [(here, man["outputs_sha256"]), (here.parents[1], man["inputs"]["sha256_relative_to_code"])]:
        for path, h in pins.items():
            assert sha((folder / path).read_bytes()) == h, path
            stats["pins"] += 1
    assert sha((cache / "index.json").read_bytes()) == man["inputs"]["cache_index"]
    index = read(cache / "index.json")["items"]
    assert len(index) == 512 and len({r["file"] for r in index}) == 512
    for year in range(2022, 2026):
        end = datetime(year, 8, 31, tzinfo=UTC)
        for date in (end - timedelta(days=end.weekday()), datetime(year, 12, 25, tzinfo=UTC)):
            verify_day(date, [r for r in index if r["episode"] == str(date.date())], stats)
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
