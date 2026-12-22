"""E248 civil calendar, public query plan and causal as-of join."""

import sys
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, time, timedelta
from fractions import Fraction as F
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
ROOT = CODE.parent
RAW = HERE / "results"
REPORT = HERE / "report"
CACHE = ROOT / "tmp/elexon-mae-forward"
GAP = HERE.parent / "E241-forecast-gap"
CERT = HERE.parent / "E247-common-mixture"
PREV = HERE.parent / "E245-mae-factor"
sys.path[:0] = [str(CODE), str(GAP), str(CERT)]
from gap_grid import DAY, HALF, NIGHT, geometry, number, select, serialize
from schedule import check, iso, read, sha, utc

PROTOCOL = "041bc466dda8a69e660b7ce2144fc68718639c7deb8ea058781cb24e6ff3660d"
LONDON = ZoneInfo("Europe/London")
DAYS = tuple(date(2026, m, 15) for m in range(2, 10))
H, C, T = 720, 145, 336
INDEXES = {
    "tmp/elexon-mae-factor/index.json": ("cbea66d93262dddd80bfdfad9d2e2fc27e9b500ef37d0fea44c5a512a6a7704d", 272),
    "tmp/elexon-forecast/index.json": ("f2927cad0dc834a5f2c04ba621f198ff17391e7c5a89492addeb6718b25d1136", 512),
    "tmp/elexon-gap/index.json": ("8974c0b4b8478379a1d5a09ae63fb7337e7653ecd66279c9eea7c7eb09498abc", 272),
}


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP")


def deadline():
    stop()
    if datetime.now(UTC) >= datetime(2026, 12, 17, 3, tzinfo=UTC):
        raise InterruptedError("end of acquisition window")


def anchor(day):
    check(day in DAYS, "unregistered date")
    london = datetime.combine(day, time(), tzinfo=LONDON)
    check(london.utcoffset() == timedelta(hours=int(day.month >= 4)), "offset")
    return london.astimezone(UTC)


def requests():
    for day in DAYS:
        left, right = (anchor(day) - 3 * DAY).date(), (anchor(day) + 12 * DAY - HALF).date()
        for ds, start, end in (("NDF", left - 2 * DAY, right), ("INDO", left, right + DAY)):
            for i in range((end - start).days + 1):
                d = start + i * DAY
                url = (
                    f"https://data.elexon.co.uk/bmrs/api/v1/datasets/{ds}?publishDateTimeFrom={d}T00:00Z"
                    f"&publishDateTimeTo={d + DAY}T00:00Z&format=json"
                )
                yield {"episode": str(day), "dataset": ds, "date": str(d), "url": url}


def plan():
    seen = set()
    for path, (pin, count) in INDEXES.items():
        check(sha(ROOT / path) == pin, "old index digest")
        rows = read(ROOT / path)["items"]
        check(len(rows) == count, "old index count")
        seen.update((r["dataset"], r["date"]) for r in rows)
    todo = list(requests())
    keys = {(r["dataset"], r["date"]) for r in todo}
    check(len(seen) == 1056 and len(keys) == len(todo) == 276 and not keys & seen, "calendar overlaps")
    check(Counter(x["episode"] for x in todo) == {str(d): 33 if d.month < 4 else 35 for d in DAYS}, "query counts")
    for day in DAYS:
        for i in range(1, H + 1):
            schedule(day, i)
    return {
        "zone": "Europe/London",
        "slots_checked": len(DAYS) * H,
        "anchors": {str(d): iso(anchor(d)) for d in DAYS},
        "protocol": PROTOCOL,
        "previous": INDEXES,
        "old_keys": len(seen),
        "overlap": 0,
        "requests": todo,
    }


def schedule(day, i):
    """UTC construction checked independently from the civil slot number."""
    t = anchor(day) + (i - C) * HALF
    local, period, now, far = geometry(t, timedelta(hours=int(day.month >= 4)))
    k, slot = divmod(i - 1, 48)
    civil = day + (k - 3) * DAY
    start = datetime.combine(civil, time(), tzinfo=UTC) + slot * HALF
    if day.month >= 4:
        start -= timedelta(hours=1)
    wall = t.astimezone(LONDON)
    check(
        (wall.date(), wall.hour * 2 + wall.minute // 30, wall.utcoffset())
        == (civil, slot, timedelta(hours=int(day.month >= 4))),
        "Europe/London",
    )
    cuts = {"N": now, "B": t - 3 * HALF, "F": far}
    check((t, local, period) == (start, str(civil), slot + 1), "civil time")
    check(
        cuts
        == {
            "N": start - timedelta(minutes=30),
            "B": start - timedelta(minutes=90),
            "F": datetime.fromisoformat(f"{civil - DAY}T13:00Z"),
        },
        "cutoffs",
    )
    return t, local, period, cuts


def grid(day, records):
    check(day in DAYS, "new grid only")
    start = anchor(day) - 3 * DAY
    table = defaultdict(lambda: defaultdict(set))
    stats = Counter()
    for record in records:
        ds = record["dataset"]
        check(ds in ("NDF", "INDO"), "unknown dataset")
        if ds == "NDF" and record.get("boundary") != "N":
            continue
        t = utc(record["startTime"])
        if not start <= t < start + H * HALF:
            continue
        check(not (t - start) % HALF, "off grid")
        p = utc(record["publishTime"])
        group = table[ds, t][p]
        k = record.get("settlementPeriod")
        entry = (number(record.get("demand")), record.get("settlementDate"), k if type(k) is int else None)
        stats[ds + "_rows"] += 1
        stats[ds + "_duplicates"] += entry in group
        group.add(entry)
    stats["ambiguous"] = sum(len(g) > 1 for entries in table.values() for g in entries.values())
    rows = []
    for i in range(1, H + 1):
        t, local, period, cuts = schedule(day, i)
        forecasts, actual = table["NDF", t], table["INDO", t]
        row = {
            "tick": i,
            "start": iso(t),
            "end": iso(t + HALF),
            "date": local,
            "period": period,
            "early_INDO": sorted(iso(s) for s in actual if s < t + HALF),
            "cuts": {k: iso(v) for k, v in cuts.items()},
        }
        for name, cut in cuts.items():
            row[name] = select(forecasts, cut, local, period, name)
            previous = next((x for x in sorted(forecasts, reverse=True) if x <= cut), None)
            check(row[name].get("published") == (iso(previous) if previous else None), "as-of forecast")
        row["Y"] = select(actual, t + HALF, local, period, "actual")
        first = next((x for x in sorted(actual) if x >= t + HALF), None)
        check(row["Y"].get("published") == (iso(first) if first else None), "first publication")
        row["errors"] = [row[k]["error"] for k in ("N", "B", "F", "Y") if "error" in row[k]]
        rows.append(row)
    return rows, serialize(rows, anchor(day), dict(stats))


def validate(day, rows, cov):
    check(len(rows) == H and utc(cov["anchor"]) == anchor(day), "geometry")
    limit = next((i for i, r in enumerate(rows) if r["errors"]), H)
    check(limit == cov["prefix"] and sum(not r["errors"] for r in rows) == cov["valid"], "coverage")
    prev = None
    for i, r in enumerate(rows, 1):
        t, local, period, cuts = schedule(day, i)
        check(
            (i, iso(t), iso(t + HALF), local, period) == (r["tick"], r["start"], r["end"], r["date"], r["period"]),
            "grid",
        )
        if i > limit:
            check(r["reveal"] is None, "resumed after gap")
            continue
        pub = utc(r["Y"]["published"])
        prev = max(prev + timedelta(seconds=1), pub) if prev else pub
        y = F(r["Y"]["mw"])
        check(utc(r["reveal"]) == prev and pub >= t + HALF and y > 0, "disclosure")
        for key, cut in cuts.items():
            check(utc(r[key]["published"]) <= cut < t, "forecast clock")
            check(int(50 * abs(F(r[key]["mw"]) - y) > y) == r[key]["bit"], "miss bit")
    return rows[:limit]
