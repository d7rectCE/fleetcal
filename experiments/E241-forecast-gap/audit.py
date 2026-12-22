"""Independent E241 audit against both BMRS caches. Run from code.

Contains BMRS data © Elexon Limited copyright and database right 2026.
"""

import gzip
import hashlib
import json
import math
import runpy
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

import numpy as np

if not __debug__:
    raise RuntimeError("Run without -O")

here = Path(__file__).resolve().parent
raw = here / "results"
work = here.parents[2]
prior = here.parent / "E240-elexon-schedule/audit.py"
assert (
    hashlib.sha256(prior.read_bytes()).hexdigest() == "b15aa85e71bf37070909b673a8ed0c96a622366b1ebbf4ebfc9059699306b38d"
)
gates = runpy.run_path(str(prior))["gates"]


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stamp(t):
    return t.isoformat().replace("+00:00", "Z") if t else None


def publications(day, requests, cache):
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


def rebuild(date, rows, by, old, stats):
    offset = timedelta(hours=int(date.month in (6, 8)))
    step = timedelta(minutes=30)
    first = date - offset - 144 * step
    prev = first
    length = 720
    assert len(rows) == 720
    for i, r in enumerate(rows):
        t = first + i * step
        local = t + offset
        period = 1 + i % 48
        far = local.replace(hour=13, minute=0) - timedelta(days=1)
        assert [r[k] for k in ("tick", "start", "end", "period", "date")] == [
            i + 1,
            stamp(t),
            stamp(t + step),
            period,
            str(local.date()),
        ]
        values = {}
        versions = {"N": t - step, "F": far, "Y": t + step}
        if not old:
            versions["B"] = t - 3 * step
        for key, cut in versions.items():
            fact = key == "Y"
            pool = by["INDO" if fact else "NDF", t]
            if fact:
                assert not any(x[0] < cut for x in pool) and not r["early_INDO"]
            keep = [x for x in pool if (x[0] >= cut if fact else x[0] <= cut)]
            if not keep:
                assert (key == "Y" and stamp(t) == "2023-12-29T03:30:00Z") or (
                    key == "F" and date.date().isoformat() == "2022-02-15"
                )
                assert r["errors"] and r["reveal"] is None
                length = min(length, i)
                stats["missing_" + key] += 1
                continue
            pub = (min if fact else max)(x[0] for x in keep)
            ((_, value, settle, number),) = [x for x in keep if x[0] == pub]
            assert value > 0 and settle == str(local.date()) and number == period
            assert stamp(pub) == r[key]["published"] and value == F(r[key]["mw"])
            values[key] = value
            stats["values"] += 1
            if fact and i < length:
                prev = max(prev + timedelta(seconds=1), pub)
                stats["held"] += prev > pub
                assert r["reveal"] == stamp(prev)
        if i >= length:
            assert r["reveal"] is None
        if i < length:
            for k, v in values.items():
                if k != "Y":
                    assert int(50 * abs(v - values["Y"]) > values["Y"]) == r[k]["bit"]
    return length


def evidence(series):
    rates = [F(x) for x in ("0.25", "0.5", "0.75", "0.99")]
    capital = [F(j, 10) for j in range(1, 5)]
    for x in series:
        capital = [a + u * x * a for a, u in zip(capital, rates, strict=True)]
        yield min(F(1), 1 / sum(capital))


def check_run(rows, arm, ref, run, summary, stats):
    active = [r["F" if arm == "switched" and r["tick"] >= 145 else "N"] for r in rows]
    flags = gates(np.array([r["bit"] for r in active], dtype=np.int64))
    flags["flags"] = flags.pop("or")
    scores = {"gap": [], "binary": []}
    losses = []
    for i, (r, a, log) in enumerate(zip(rows, active, run["events"], strict=True), 1):
        xa, xb, y = F(a["mw"]), F(r[ref]["mw"]), F(r["Y"]["mw"])
        d = max(-1, min(1, F(xa + xb - 2 * y, xa - xb))) if xa != xb else 0
        z = d * abs(xa - xb)
        b = a["bit"] - r[ref]["bit"]
        assert F(log["Z"]) == z and F(log["D"]) == d and log["D_bin"] == b
        assert log["tick"] == i and set(log["flags"]) == {
            k for k, m in flags.items() if k not in ("standalone", "flags") and i in m
        }
        losses.append((abs(xa - y), abs(xb - y), d, z, b))
        scores["gap"].append(d)
        scores["binary"].append(b)
        stats["ticks"] += 1
    for k, i, j in [("pre", 0, 144), ("post", 144, 336), ("late", 336, 720), ("all", 0, 720)]:
        w = summary["windows"][k]
        group = losses[i:j]
        assert len(group) == w["n"]
        for field, column in zip(
            ("MAE_A", "MAE_control", "mean_D", "mean_Z", "mean_binary"), zip(*group, strict=True), strict=True
        ):
            assert math.isclose(w[field], float(F(sum(column), len(column))), rel_tol=1e-12, abs_tol=1e-15)
    for name, series in scores.items():
        crossings = set()
        for i, (p, item) in enumerate(zip(evidence(series), run["events"], strict=True), 1):
            assert p == F(item["p_" + name])
            stats["tails"] += 1
            if p <= F(1, 2000):
                crossings.add(i)
        for k, ticks in flags.items():
            assert run["first"][name][k] == min(crossings & ticks, default=None)
            stats["decisions"] += 1


def main():
    stats = Counter()
    man = read(raw / "manifest.json")
    source = man["inputs"]
    report = read(here / "report/summary.json")
    for folder, pins in [
        (here, man["outputs_sha256"]),
        (work, source["old_sha256_relative_to_workspace"]),
        (here.parents[1], source["sha256_relative_to_code"]),
        (here.parents[1], source["pilot_inputs"]["sha256"]),
    ]:
        for path, h in pins.items():
            assert sha((folder / path).read_bytes()) == h, path
            stats["pins"] += 1
    for old in (False, True):
        cache = work / "tmp" / ("elexon-forecast" if old else "elexon-gap")
        assert sha((cache / "index.json").read_bytes()) == (
            "f2927cad0dc834a5f2c04ba621f198ff17391e7c5a89492addeb6718b25d1136" if old else source["cache_index"]
        )
        items = read(cache / "index.json")["items"]
        assert len(items) == len({i["file"] for i in items}) == (512 if old else 272)
        stats["requests"] += len(items)
        dates = []
        for year in range(2022, 2026):
            end = datetime(year, 8, 31, tzinfo=UTC)
            dates.extend(
                (end - timedelta(days=end.weekday()), datetime(year, 12, 25, tzinfo=UTC))
                if old
                else (datetime(year, m, 15, tzinfo=UTC) for m in (2, 6))
            )
        for index, date in enumerate(dates):
            day = date.date().isoformat()
            journal = json.loads(gzip.decompress((raw / f"{day}.json.gz").read_bytes()))
            rows = journal["rows"]
            by = publications(day, [i for i in items if i["episode"] == day], cache)
            n = rebuild(date, rows, by, old, stats)
            assert n == journal["coverage"]["prefix"] >= 336
            for key, arms in journal["runs"].items():
                e = report["groups"][key]["episodes"][index]
                assert day == e["day"]
                for name, run in arms.items():
                    check_run(rows[:n], name, key[-1], run, e["arms"][name], stats)
                post = [a["windows"]["post"] for a in (e["arms"]["current"], e["arms"]["switched"])]
                direction = post[1]["MAE_A"] > max(post[0]["MAE_A"], post[1]["MAE_control"]) and post[1]["mean_D"] > 0
                assert e["conditions"]["direction"] == direction
                for score in ("gap", "binary"):
                    for mode in ("flags", "standalone"):
                        t = arms["switched"]["first"][score][mode]
                        base = arms["current"]["first"][score][mode]
                        passed = direction and t is not None and 145 <= t <= 336 and (base is None or base > 336)
                        assert e["scores"][score][mode]["success"] == passed
                        stats[key + "_" + score + "_" + mode] += int(passed)
                if key == "new_B":
                    t = arms["switched"]["first"]["gap"]["flags"]
                    print(day, n, t, post[1]["mean_D"], post[1]["mean_Z"], flush=True)
    assert report["primary"]["success"] == stats["new_B_gap_flags"]
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
