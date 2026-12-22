"""E240. Immutable half-hour grids and causal, exact BMRS publication joins."""

import hashlib
import json
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
CACHE = CODE.parent / "tmp/elexon-forecast"
RAW = HERE / "results"
NIGHT = CODE / "docs/research/markov-selective/night"
PROTOCOL = "065bd14f153e78f789891acf20d98d2f4b8913884cde6870be1f278c41efc6ea"
RIGHTS = "Contains BMRS data © Elexon Limited copyright and database right 2026."
HALF = timedelta(minutes=30)
DAY = timedelta(days=1)
CALENDAR = tuple(date(y, m, d) for y, summer in enumerate((29, 28, 26, 25), 2022) for m, d in ((8, summer), (12, 25)))
H = 720
C = 145
T = 336
A = 864
END = 1056
N = 1440


def check(ok, why):
    if not ok:
        raise ValueError(why)


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP requested")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def save(path, data, verify=False):
    if verify or path.exists():
        check(path.read_bytes() == data, f"signature mismatch {path.name}")
    else:
        with path.open("xb") as f:
            f.write(data)
    return sha(path)


def iso(t):
    return t.isoformat().replace("+00:00", "Z")


def utc(text):
    t = datetime.fromisoformat(text)
    check(t.utcoffset() is not None, "naive timestamp")
    return t.astimezone(UTC)


def offset(day):
    check(day in CALENDAR, "not a registered episode")
    return timedelta(hours=int(day.month == 8))


def first(day):
    return datetime.combine(day, time(), tzinfo=UTC) - offset(day) - 18 * DAY


def requests_for(day):
    start = first(day)
    last = (start + (N - 1) * HALF).date()
    for dataset, left, right in (("NDF", start.date() - 2 * DAY, last), ("INDO", start.date(), last + DAY)):
        for i in range((right - left).days + 1):
            d = left + i * DAY
            url = (
                f"https://data.elexon.co.uk/bmrs/api/v1/datasets/{dataset}?"
                f"publishDateTimeFrom={d}T00:00Z&publishDateTimeTo={d + DAY}T00:00Z&format=json"
            )
            yield {"episode": str(day), "dataset": dataset, "date": str(d), "url": url}


def geometry(start, shift):
    local = start + shift
    # The registered periods have constant offset and 48 civil half-hours per day.
    return (
        local.date().isoformat(),
        1 + 2 * local.hour + local.minute // 30,
        start - HALF,
        datetime.combine(local.date() - DAY, time(13), tzinfo=UTC),
    )


def number(value):
    if type(value) is int or (type(value) is Decimal and value.is_finite()):
        return F(value)
    return None


def collect(day, records):
    """Deduplicate by normalized publication key, preserving conflicts at a chosen instant."""
    begin = first(day)
    src = {k: defaultdict(lambda: defaultdict(set)) for k in ("NDF", "INDO")}
    stats = Counter()
    for r in records:
        ds = r["dataset"]
        check(ds in src, "unknown dataset")
        if ds == "NDF" and r.get("boundary") != "N":
            stats["excluded_boundary"] += 1
            continue
        t = utc(r["startTime"])
        if t < begin or t >= begin + N * HALF:
            continue
        check((t - begin) % HALF == timedelta(0), "off-grid startTime")
        p = utc(r["publishTime"])
        period = r.get("settlementPeriod")
        value = (number(r.get("demand")), r.get("settlementDate"), period if type(period) is int else None)
        group = src[ds][t][p]
        stats[ds + "_rows"] += 1
        if value in group:
            stats[ds + "_duplicates"] += 1
        group.add(value)
    for ds, times in src.items():
        stats[ds + "_ambiguous_keys"] = sum(len(v) > 1 for stamps in times.values() for v in stamps.values())
    return src, dict(stats)


def select(stamps, cut, day, period, kind):
    actual = kind == "actual"
    if actual:
        t = min((s for s in stamps if s >= cut), default=None)
    else:
        t = max((s for s in stamps if s <= cut), default=None)
    if t is None:
        return {"error": kind + ("_only_early" if actual and stamps else "_missing")}
    candidates = stamps[t]
    chosen = {"published": iso(t)}
    if len(candidates) > 1:
        chosen["error"] = kind + "_ambiguous"
    else:
        v, d, k = next(iter(candidates))
        if (d, k) != (day, period):
            chosen["error"] = kind + "_settlement"
        elif v is None or (actual and v <= 0):
            chosen["error"] = kind + "_invalid_demand"
        else:
            chosen["mw"] = str(v)
    return chosen


def miss(forecast, actual):
    return int(50 * abs(forecast - actual) > actual)


def describe(values):
    return {"n": len(values), "min": min(values), "median": median(values), "max": max(values)} if values else None


def join(day, records):
    src, stats = collect(day, records)
    rows = []
    reasons = Counter()
    prefix = 0
    ready = None
    delays = []
    waits = []
    before_end = 0
    early_intervals = 0
    valid = 0
    for i in range(N):
        t = first(day) + i * HALF
        local, period, now_cut, far_cut = geometry(t, offset(day))
        actual = src["INDO"][t]
        forecasts = src["NDF"][t]
        early = sorted(p for p in actual if p < t + HALF)
        before_end += len(early)
        early_intervals += bool(early)
        row = {
            "i": i,
            "start": iso(t),
            "end": iso(t + HALF),
            "settlement_date": local,
            "period": period,
            "now_cut": iso(now_cut),
            "far_cut": iso(far_cut),
            "now": select(forecasts, now_cut, local, period, "now"),
            "far": select(forecasts, far_cut, local, period, "far"),
            "actual": select(actual, t + HALF, local, period, "actual"),
            "early_INDO": [iso(p) for p in early],
            "available": None,
        }
        row["errors"] = [row[k]["error"] for k in ("now", "far", "actual") if "error" in row[k]]
        reasons.update(row["errors"])
        if "error" not in row["actual"]:
            delay = (utc(row["actual"]["published"]) - t - HALF).total_seconds()
            delays.append(delay)
            row["delay_s"] = delay
        if not row["errors"]:
            valid += 1
            actual_value = F(row["actual"]["mw"])
            now = F(row["now"]["mw"])
            far = F(row["far"]["mw"])
            check(
                utc(row["now"]["published"]) <= now_cut < t and utc(row["far"]["published"]) <= far_cut < t, "lookahead"
            )
            row["current"] = miss(now, actual_value)
            row["switched"] = miss(now if i < A else far, actual_value)
            if i == prefix:
                prefix += 1
                published = utc(row["actual"]["published"])
                ready = published if ready is None else max(ready, published)
                row["available"] = iso(ready)
                waits.append((ready - published).total_seconds())
        rows.append(row)
    ticks = max(0, prefix - H)
    coverage = {
        "day": str(day),
        "offset_hours": offset(day).total_seconds() / 3600,
        "grid_start": rows[0]["start"],
        "end_exclusive": rows[-1]["end"],
        "anchor": rows[A]["start"],
        "valid_total": valid,
        "prefix": prefix,
        "gap": None if prefix == N else {k: rows[prefix][k] for k in ("i", "start", "errors")},
        "through_T": min(T, ticks),
        "through_H": ticks,
        "available_T": rows[END - 1]["available"],
        "available_H": rows[-1]["available"],
        "available_control_start": rows[H]["available"],
        "errors": dict(reasons),
        "raw": stats,
        "early_INDO_instants": before_end,
        "early_INDO_intervals": early_intervals,
        "actual_delay_s": describe(delays),
        "blocked_by_previous": sum(v > 0 for v in waits),
        "buffer_wait_s": describe(waits),
    }
    return rows, coverage
