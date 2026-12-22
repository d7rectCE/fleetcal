"""Independent exact check of E242. No experiment or fleetcal imports.

Contains BMRS data © Elexon Limited copyright and database right 2026.
"""

import gzip
import hashlib
import json
from collections import Counter
from datetime import datetime
from fractions import Fraction as F
from math import factorial
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O")

here = Path(__file__).resolve().parent
raw = here / "results"
old = here.parent / "E241-forecast-gap/results"


def read(p):
    return json.loads(p.read_bytes())


def log_bounds(n, d):
    # log(n/d) = 2 atanh((n-d)/(n+d)), n>=d. Bound the positive remainder.
    z = F(n - d, n + d)
    head = 2 * sum(z**i / i for i in range(1, 81, 2))
    return head, head + 2 * z**81 / (81 * (1 - z * z))


lo, hi = log_bounds(2, 1)
a, b = log_bounds(128, 125)
lower, upper = 11 * lo - b, 11 * hi - a
assert lower < upper and upper - lower < F(1, 10**38)

fac = factorial(48)
coefs = [fac // factorial(i) for i in range(48, -1, -1)]


def squared(s, v, u):
    # Unscaled MW coordinates. Return the numerator and denominator of p squared.
    if s <= 0:
        return 1, 1
    r = 45 * u * u
    n = s * s
    d = 2 * (r + v)
    val = 0
    power = 1
    for c in coefs:
        val = val * n + c * power
        power *= d
    den = fac * d**48
    left = (v + r) * den * den
    right = r * (2 * val - den) ** 2
    if left >= right:
        return 1, 1
    return left, right


def series(rows, scores, logged, arm, desc, stats):
    s = v = u = 0
    first = {}
    window = []
    for t, (r, prev, z) in enumerate(zip(rows, scores, logged, strict=True), 1):
        f = "F" if arm == "switched" and t >= 145 else "N"
        x, y, c = (int(r[k]["mw"]) for k in (f, "Y", "B"))
        g = abs(x - c)
        diff = abs(x - y) - abs(c - y)
        u = u or g
        s += diff
        v += g * g
        assert t == prev["tick"] == z["tick"]
        assert r["start"] == z["start"] and r["Y"]["published"] == z["published"] and r["reveal"] == z["reveal"]
        assert tuple(map(int, (z["g"], z["Z"], z["sum_Z"], z["sum_g2"]))) == (g, diff, s, v)
        assert prev["flags"] == z["flags"]
        exponent = F(s * s, 2 * v) if s > 0 else F()
        assert F(z["exponent"]) == exponent and (exponent < lower or exponent > upper)
        ok = exponent > upper
        assert z["possible"] == ok
        n, d = squared(s, v, u)
        cross = n * 2000**2 <= d
        assert cross == z["crossing"] and (not cross or ok)
        val = F(z["p_upper"]) * 10**24
        assert val.denominator == 1
        j = int(val)
        assert (j - 1) ** 2 * d < n * 10**48 <= j * j * d and 0 < j <= 10**24
        allowed = ["standalone"] + (["flags"] if prev["flags"] else [])
        issue = []
        if cross:
            for gate in allowed:
                if gate not in first:
                    first[gate] = t
                    issue.append(gate)
        assert sorted(issue) == sorted(z["issued"])
        if 145 <= t <= 336:
            window.append((t, exponent, ok, cross, allowed))
        if t in (144, 336):
            assert z["p_upper"] == desc[f"p_{t}"]
        stats["events"] += 1
    assert u == int(desc["u"]) and F(desc["window_min_p_diagnostic"]) == min(F(z["p_upper"]) for z in logged[144:336])
    ceiling = {}
    for gate, meta in desc["modes"].items():
        pts = [pt for pt in window if gate in pt[-1]]
        choices = [t for t, _, ok, _, _ in pts if ok]
        ceiling[gate] = bool(choices)
        assert F(meta["largest_exponent"]) == max(p[1] for p in pts)
        assert meta["possible_ticks"] == len(choices) and meta["crossings"] == sum(p[3] for p in pts)
        assert first.get(gate) == meta["first"]["tick"]
        if gate == "flags" and arm == "switched" and rows[144]["date"] == "2023-02-15":
            print("February 2023 OR", choices)
    return first, ceiling


def main():
    stats = Counter()
    man = read(raw / "manifest.json")
    report = read(here / "report/summary.json")
    for folder, pins in (
        (here, man["outputs_sha256"]),
        (here.parents[1], man["inputs"]["pilot_files"]),
        (here.parents[1], man["inputs"]["sha256_relative_to_code"]),
    ):
        for path, h in pins.items():
            assert hashlib.sha256((folder / path).read_bytes()).hexdigest() == h, path
            stats["pins"] += 1
    for e in report["episodes"]:
        day = e["day"]
        data = json.loads(gzip.decompress((old / f"{day}.json.gz").read_bytes()))
        length = data["coverage"]["prefix"]
        rows = data["rows"][:length]
        assert length == e["prefix"] >= 336
        events = json.loads(gzip.decompress((raw / f"{day}.json.gz").read_bytes()))["events"]
        mae = {
            key: F(sum(abs(int(r[key]["mw"]) - int(r["Y"]["mw"])) for r in rows[144:336]), 192)
            for key in ("N", "F", "B")
        }
        assert mae == {k: F(v) for k, v in e["MAE"].items()}
        assert mae["F"] > max(mae["N"], mae["B"])
        out = {}
        for arm in ("current", "switched"):
            out[arm] = series(rows, data["runs"]["new_B"][arm]["events"], events[arm], arm, e["arms"][arm], stats)
        for mode, meta in e["modes"].items():
            potential = out["switched"][1][mode]
            t = out["switched"][0].get(mode)
            no_base = out["current"][0].get(mode, 721) > 336
            success = bool(t and 145 <= t <= 336 and no_base)
            assert potential == meta["upper"] and success == meta["success"]
            stats[mode + "_upper"] += potential
            stats[mode + "_passed"] += success
            if success:
                h = (
                    datetime.fromisoformat(rows[t - 1]["reveal"]) - datetime.fromisoformat(e["anchor"])
                ).total_seconds() / 3600
                print(day, mode, t, h)
    for mode in ("standalone", "flags"):
        assert stats[mode + "_upper"] == report["totals"][mode]["upper"]
        assert stats[mode + "_passed"] == report["totals"][mode]["success"]
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
