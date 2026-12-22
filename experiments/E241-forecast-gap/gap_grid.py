"""Fixed E241 civil calendar, three as-of versions, one common ordered prefix."""

import sys
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, time, timedelta
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OLD = HERE.parent / "E240-elexon-schedule"
sys.path[:0] = [str(HERE), str(CODE), str(OLD), str(HERE.parent / "E234-flag-ceiling")]
import engine
from schedule import DAY, HALF, NIGHT, check, geometry, iso, miss, number, select, utc

RAW = HERE / "results"
DETECTORS, reference = engine.DETECTORS, engine.reference
CACHE = CODE.parent / "tmp/elexon-gap"
PROTOCOL = "c8c3340bb05516a2e2f1ac0c56547f0e563f7287d2864392a98fc1a59585b2bb"
DAYS = tuple(date(year, month, 15) for year in range(2022, 2026) for month in (2, 6))
H, C, T = 720, 145, 336
SEC = timedelta(seconds=1)


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP")


def anchor(day):
    check(day in DAYS, "unregistered day")
    return datetime.combine(day, time(), tzinfo=UTC) - timedelta(hours=int(day.month == 6))


def requests():
    for day in DAYS:
        left = (anchor(day) - 3 * DAY).date()
        right = (anchor(day) + 12 * DAY - HALF).date()
        for ds, first, last in (("NDF", left - 2 * DAY, right), ("INDO", left, right + DAY)):
            for offset in range((last - first).days + 1):
                d = first + offset * DAY
                url = (
                    f"https://data.elexon.co.uk/bmrs/api/v1/datasets/{ds}?publishDateTimeFrom={d}T00:00Z"
                    f"&publishDateTimeTo={d + DAY}T00:00Z&format=json"
                )
                yield {"episode": str(day), "dataset": ds, "date": str(d), "url": url}


def prepare(day, records):
    start = anchor(day) - 3 * DAY
    table = defaultdict(lambda: defaultdict(set))
    stats = Counter()
    for r in records:
        ds = r["dataset"]
        check(ds in ("NDF", "INDO"), "dataset")
        if ds == "NDF" and r.get("boundary") != "N":
            continue
        t = utc(r["startTime"])
        if not start <= t < start + H * HALF:
            continue
        check(not (t - start) % HALF, "off grid")
        p = utc(r["publishTime"])
        group = table[ds, t][p]
        k = r.get("settlementPeriod")
        entry = (number(r.get("demand")), r.get("settlementDate"), k if type(k) is int else None)
        stats[ds + "_rows"] += 1
        stats[ds + "_duplicates"] += entry in group
        group.add(entry)
    stats["ambiguous"] = sum(len(g) > 1 for entries in table.values() for g in entries.values())
    result = []
    for i in range(H):
        t = start + i * HALF
        local, period, now, far = geometry(t, timedelta(hours=int(day.month == 6)))
        forecasts, actual = table["NDF", t], table["INDO", t]
        row = {
            "tick": i + 1,
            "start": iso(t),
            "end": iso(t + HALF),
            "date": local,
            "period": period,
            "early_INDO": sorted(iso(s) for s in actual if s < t + HALF),
        }
        limits = {"N": now, "B": t - 3 * HALF, "F": far}
        for name, cut in limits.items():
            row[name] = select(forecasts, cut, local, period, name)
            if "published" in row[name]:
                check(utc(row[name]["published"]) <= cut < t, "lookahead")
        row["Y"] = select(actual, t + HALF, local, period, "actual")
        row["errors"] = [row[k]["error"] for k in ("N", "B", "F", "Y") if "error" in row[k]]
        result.append(row)
    return result, dict(stats)


def serialize(rows, a, stats):
    """The release clock is hypothetical, the original publication clock stays unchanged."""
    check(len(rows) == H and utc(rows[C - 1]["start"]) == a, "geometry")
    prev = None
    prefix = 0
    delayed = []
    errors = Counter()
    for t, r in enumerate(rows, 1):
        check(r["tick"] == t and utc(r["start"]) == a + (t - C) * HALF, "tick grid")
        errors.update(r["errors"])
        r["reveal"] = None
        if r["errors"] or t != prefix + 1:
            continue
        pub = utc(r["Y"]["published"])
        check(pub >= utc(r["end"]) and F(r["Y"]["mw"]) > 0, "invalid INDO")
        for key in ("N", "F", *(("B",) if "B" in r else ())):
            check(utc(r[key]["published"]) < utc(r["start"]), "forecast not published")
            r[key]["bit"] = miss(F(r[key]["mw"]), F(r["Y"]["mw"]))
        prev = pub if prev is None else max(pub, prev + SEC)
        r["reveal"] = iso(prev)
        if prev > pub:
            delayed.append((prev - pub).total_seconds())
        prefix = t
    return {
        "anchor": iso(a),
        "prefix": prefix,
        "through_T": min(prefix, T),
        "valid": sum(not r["errors"] for r in rows),
        "first_gap": None if prefix == H else {k: rows[prefix][k] for k in ("tick", "start", "errors")},
        "errors": dict(errors),
        "early_INDO": sum(len(r["early_INDO"]) for r in rows),
        "delayed": len(delayed),
        "max_extra_s": max(delayed, default=0),
        "publication_T": rows[T - 1]["Y"]["published"] if prefix >= T else None,
        "reveal_T": rows[T - 1]["reveal"],
        "raw": stats,
    }


def grid(day, records):
    rows, stats = prepare(day, records)
    return rows, serialize(rows, anchor(day), stats)
