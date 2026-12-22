"""Verify the frozen E245 journals and reconstruct their decisions. No raw-data access."""

import gzip
import json
from datetime import datetime, timedelta
from fractions import Fraction as F
from hashlib import sha256
from math import factorial

from prefix_bounds import QUOTA, TARGET
from prefix_record import CODE, HERE, check, pinned, stop

SOURCE = HERE.parent / "E245-mae-factor"
MANIFEST = "a7efce651805d368e2a9d1e82841f95023c544dd981cc09abcd856382705f601"
PROTOCOL_245 = "c99af53e99d550625f47042d993f83ba7b814fdcc59ca594e137b06c49179054"
DAYS = [f"{year}-{month}-15" for year in range(2022, 2026) for month in ("04", "11")]
H, C, T = 720, 145, 336
DETECTORS = ("adwin", "ddm", "ph", "cusum", "zmax")
RULES = ("E242", "cheap", "full")
MODES = ("standalone", "flags")
UNIT = F(1, 10**24)
COEFF = [factorial(48) // factorial(i) for i in range(49)]


def inputs():
    """Check all pins, then decode only the eight primary days."""
    pins = {}

    def fetch(name, expected):
        path = SOURCE / name
        raw = pinned(path, expected)
        pins[path.relative_to(CODE).as_posix()] = expected
        return raw

    m = json.loads(fetch("results/manifest.json", MANIFEST))
    check(m["protocol"] == PROTOCOL_245, "E245 protocol")
    fetch("results/protocol.md", PROTOCOL_245)
    outputs = m["outputs_relative_to_experiment"]
    index = json.loads(fetch("results/new.json", outputs["results/new.json"]))
    check(index["prefix_per_branch"] == H * len(DAYS), "E245 prefix count")
    journals = index["journals"]
    check(sorted(journals) == [d + ".json.gz" for d in DAYS], "E245 primary dates")
    documents = {}
    for d in DAYS:
        name = f"results/{d}.json.gz"
        check(journals[d + ".json.gz"] == outputs[name], "E245 index/manifest")
        documents[d] = fetch(name, outputs[name])
    episodes = json.loads(fetch("results/episodes.json", outputs["results/episodes.json"]))["groups"]["new"]
    summary = json.loads(fetch("report/summary.json", outputs["report/summary.json"]))
    check((summary["H"], summary["quota"], summary["primary"]) == (H, str(QUOTA), "full_flags"), "E245 plan")
    check([x["day"] for x in episodes] == DAYS, "E245 episode order")
    return pins, documents, episodes, summary["groups"]["new"]


def dt(s):
    stamp = datetime.fromisoformat(s)
    check(stamp.utcoffset() == timedelta(0), "expected UTC")
    return stamp


def geometry(day, rows):
    check(len(rows) == H, "E245 needs full primary coverage")
    base = dt(day + "T00:00Z") - timedelta(hours=int(day[5:7] == "04"))
    reveal = None
    for i, row in enumerate(rows, 1):
        civil = base.date() + timedelta(days=int(day[5:7] == "04") + (i - 1) // 48 - 3)
        start = base + timedelta(minutes=30 * (i - C))
        end = start + timedelta(minutes=30)
        check((row["tick"], dt(row["start"]), dt(row["end"])) == (i, start, end), "calendar")
        check(not row["errors"] and row["date"] == str(civil) and row["period"] == (i - 1) % 48 + 1, "civil day")
        pub = dt(row["Y"]["published"])
        reveal = pub if reveal is None else max(reveal + timedelta(seconds=1), pub)
        y = int(row["Y"]["mw"])
        check(pub >= end and reveal == dt(row["reveal"]) and y > 0, "disclosure")
        cuts = {
            "F": dt(str(civil - timedelta(days=1)) + "T13:00Z"),
            "N": start - timedelta(minutes=30),
            "B": start - timedelta(minutes=90),
        }
        for key, cut in cuts.items():
            f = row[key]
            check(dt(f["published"]) <= cut == dt(row["cuts"][key]) < start, "forecast time")
            check(int(50 * abs(int(f["mw"]) - y) > y) == f["bit"], "miss indicator")
    return base


def square(s, v):
    """E242 or cheap squared p, evaluated via integer Horner at S²/(2*(45+V))."""
    if s <= 0:
        return F(1)
    w = 45 + v
    a, b = (s * s / (2 * w)).as_integer_ratio()
    polynomial = power = 1
    for c in reversed(COEFF[:-1]):
        power *= b
        polynomial = a * polynomial + c * power
    exp48 = F(polynomial, COEFF[0] * power)
    return min(F(1), w / (45 * (2 * exp48 - 1) ** 2))


def fingerprint(square):
    digest = sha256()
    for part in square.as_integer_ratio():
        data = part.to_bytes((part.bit_length() + 7) // 8)
        digest.update(len(data).to_bytes(4))
        digest.update(data)
    return digest.hexdigest()


def crossing(e, s, v, r):
    # Reconstruct the E245 tests from exact squares and the frozen directed
    # mixture bounds. Displayed p is checked afterwards, never used to decide.
    old, cheap = square(s, v), square(s, (2 * v + r) / 3)
    for name, value in (("E242", old), ("cheap", cheap)):
        check(e["squared_sha256"][name] == fingerprint(value), "squared-p fingerprint")
        p = F(e["p"][name])
        check(UNIT <= p <= 1 and (p - UNIT) ** 2 < value <= p**2, "p rounding")
    lo, hi = map(F, e["E"])
    cheap_hit = cheap <= QUOTA**2
    check(0 <= lo <= hi and not e["unresolved"] and (cheap_hit or lo >= TARGET or hi < TARGET), "E enclosure")
    hit = {"E242": old <= QUOTA**2, "cheap": cheap_hit, "full": cheap_hit or lo >= TARGET}
    check(hit == e["crossing"] and hit["E242"] <= hit["cheap"] <= hit["full"], "threshold")
    check(not hit["full"] or hi >= TARGET, "full consistency")
    p = F(e["p"]["full"])
    check(
        UNIT <= p <= 1 and (p - UNIT) * lo < 1 and (p - UNIT) ** 2 < cheap and (p * lo >= 1 or p**2 >= cheap),
        "full display",
    )
    return hit


def path_check(arm, rows, path, stats, base):
    events = path["events"]
    pairs = []
    nonzero = total = v = r = 0
    u = None
    for tick, (row, e) in enumerate(zip(rows, events, strict=True), 1):
        if tick % 48 == 0:
            stop()
        name = "F" if arm == "switched" and tick >= C else "N"
        a, b, y = (int(row[key]["mw"]) for key in (name, "B", "Y"))
        la, lb, d = abs(a - y), abs(b - y), abs(a - b)
        z = la - lb
        pairs.append((z, d))
        total += z
        nonzero += int(d > 0)
        v += d * d
        r += z * z
        u = u or d or None
        check((tick, nonzero, str(u) if u else None) == (e["tick"], e["nonzero"], e["u"]), "tick or scale")
        check(tuple(int(e[k]) for k in ("loss_A", "loss_B", "Z", "g", "sum_Z")) == (la, lb, z, d, total), "losses")
        scale = u or 1
        exact = F(total, scale), F(v, scale**2), F(r, scale**2)
        check(tuple(F(e[k]) for k in "SVR") == exact, "scaled sums")
        check([f for f in DETECTORS if f in e["flags"]] == e["flags"], "detectors")
        crossing(e, *exact)
    check(sum(bool(e["flags"]) for e in events[C - 1 : T]) == stats["window_flags"], "OR count")
    checks = {}
    for rule in RULES:
        ref = stats["rules"][rule]
        checks[rule] = {}
        for mode in MODES:
            ticks = [e["tick"] for e in events if e["crossing"][rule] and (mode == "standalone" or e["flags"])]
            window = [t for t in ticks if C <= t <= T]
            suffix = mode == "flags"
            check(len(window) == ref["window_flagged" if suffix else "window_crossings"], "window count")
            check(next(iter(window), None) == ref["first_window_flagged" if suffix else "first_window"], "window tick")
            first = next(iter(ticks), None)
            clock = ref[mode]
            check(first == path["first"][rule][mode] == clock["tick"], "first tick")
            if first:
                row, event = rows[first - 1], events[first - 1]
                check(clock["flags"] == event["flags"] and clock["p_upper"] == event["p"][rule], "first flags/p")
                for key in ("start", "end", "reveal"):
                    check(clock[key] == row[key], "first calendar")
                check(clock["published"] == row["Y"]["published"], "first publication")
                for field in ("reveal", "published"):
                    delay = (dt(clock[field]) - base) / timedelta(seconds=1)
                    check(delay == clock["reveal_s" if field == "reveal" else "publication_s"], "first lag")
            checks[rule][mode] = {"first": first, "window": len(window), "all": len(ticks)}
    return pairs, checks


def audit(day, archive, reference):
    trace = json.loads(gzip.decompress(archive))
    rows, paths = trace["rows"], trace["paths"]
    check(
        trace["day"] == day and trace["coverage"] == reference["coverage"] and trace["coverage"]["prefix"] == H,
        "episode",
    )
    base = geometry(day, rows)
    check(paths["current"]["events"][: C - 1] == paths["switched"]["events"][: C - 1], "prior mismatch")
    audits, pairs = {}, {}
    for arm in ("current", "switched"):
        pairs[arm], audits[arm] = path_check(arm, rows, paths[arm], reference["arms"][arm], base)
    totals = {k: sum(abs(int(r[k]["mw"]) - int(r["Y"]["mw"])) for r in rows[C - 1 : T]) for k in ("N", "F", "B")}
    check({k: str(v) for k, v in totals.items()} == reference["losses"]["sum_mw"], "growth totals")
    growth = totals["F"] > max(totals["N"], totals["B"])
    check(growth == reference["growth"] and reference["available"], "growth")
    return trace, base, pairs["switched"], audits, totals, growth
