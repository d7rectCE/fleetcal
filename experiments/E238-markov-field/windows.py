"""Join labels only after continuous results have been committed for all files."""

from bisect import bisect_left
from collections import Counter
from statistics import median

from field_monitor import FILTERS, RULES, H, W, check, evaluate, matches, stop
from losses import STEPS, before_after, diagnostics

SOURCES = ("INSECTS", "UCI gas")
CAUSES = ("unavailable", "below_G", "G_to_A", "A_to_F", "F_to_M", "no_flag", "different_tick", "spent", "hit")
EXCLUSIONS = ("short_past", "short_future", "next_marker")


def coverage(a, following, n):
    end = min(a + W, following, n)
    lo = max(H, a)
    hi = min(n // H * H, end)
    count = max(0, hi - lo)
    state = "none" if not count else "full" if count == end - a else "partial"
    reasons = [
        name
        for name, test in zip(EXCLUSIONS, (a < 864, a + W > n, following < n and following < a + W), strict=True)
        if test
    ]
    return {
        "index": a,
        "stop_exclusive": end,
        "eligible_ticks": count,
        "coverage": state,
        "planned_exclusions": reasons,
    }, range(lo, hi)


def signals(blocks):
    raw = {n: [] for n in FILTERS}
    first = {n: [] for n in FILTERS}
    issued = {n: [] for n in RULES}
    cross = []
    for block in blocks:
        b = block["start"]
        cross.extend(b + t - 1 for t in block["crossings"])
        for t, i, names, _ in block["flags"]:
            check(i == b + t - 1, "event coordinate")
            for n in ("or", *names):
                raw[n].append(i)
        for group, key in ((first, "raw_first"), (issued, "alerts")):
            for n, t in block[key].items():
                if t is not None:
                    group[n].append(b + t - 1)
    return {"raw": raw, "raw_first": first, "alerts": issued, "threshold": {"standalone": cross}}


def hit(values, a, end, times):
    left = bisect_left(values, a)
    right = bisect_left(values, end, lo=left)
    if left == right:
        return None
    i = values[left]
    return {
        "index": i,
        "lag": i - a,
        "seconds": None if times is None else float(times[i] - times[a]),
        "count": right - left,
    }


def cause(first_fail, has_flag, pair, issued):
    if first_fail:
        return first_fail
    if not has_flag:
        return "no_flag"
    if not pair:
        return "different_tick"
    return "hit" if issued else "spent"


def explain(row, indices, blocks):
    """Separate an available slot, a synchronous gate and an actual first issue."""
    maxima = row["likelihood"]["max"]
    first_fail = (
        "unavailable"
        if not indices
        else next((CAUSES[j + 1] for j, n in enumerate(STEPS) if not maxima[n]["crossed"]), None)
    )
    crossed = set()
    flags = {}
    slots = {n: [] for n in RULES}
    for b in sorted({i // H * H for i in indices}):
        block = blocks[b // H - 1]
        flags.update({i: names for _, i, names, _ in block["flags"] if i in indices})
        crossed.update(b + t - 1 for t in block["crossings"] if b + t - 1 in indices)
        for n, t in block["alerts"].items():
            slots[n].append(
                {
                    "start": b,
                    "release": None if t is None else b + t - 1,
                    "free_at_entry": t is None or b + t - 1 >= max(b, row["index"]),
                }
            )
    check(bool(crossed) == bool(row["threshold"]["standalone"]), "threshold intersection")
    if indices:
        check(bool(crossed) == maxima["M"]["crossed"], "threshold maximum")
    rules = {}
    for n in RULES:
        has = bool(row["raw"][n]) if n != "standalone" else bool(indices)
        pair = sorted(i for i in crossed if matches(n, flags.get(i, ())))
        issued = row["alerts"][n]
        paid = [i for i in pair if any(v["start"] == i // H * H and v["release"] == i for v in slots[n])]
        check(len(paid) == (issued["count"] if issued else 0) and (not paid or paid[0] == issued["index"]), "slot")
        check(
            all(
                any(r["start"] == i // H * H and r["release"] is not None and r["release"] <= i for r in slots[n])
                for i in pair
            ),
            "unspent synchronous opportunity",
        )
        rules[n] = {
            "has_flag": has if n != "standalone" else None,
            "first_coincidence": pair[0] if pair else None,
            "coincidences": len(pair),
            "slots": slots[n],
            "cause": cause(first_fail, has, pair, issued),
        }
    return rules


def join(bits, marks, times, blocks, old_markers):
    stream = signals(blocks)
    out = []
    planned_audited = False
    for j, a in enumerate(marks):
        stop()
        following = marks[j + 1] if j + 1 < len(marks) else len(bits)
        row, indices = coverage(a, following, len(bits))
        old = old_markers[j]
        check(all(row[k] == old[k] for k in ("index", "stop_exclusive", "eligible_ticks")), "E233 marker geometry")
        for group, policies in stream.items():
            row[group] = {name: hit(ticks, a, row["stop_exclusive"], times) for name, ticks in policies.items()}
        for group in ("raw", "raw_first"):
            for name in ("adwin", "ddm", "ph"):
                v = row[group][name]
                expected = old["signals"][f"{group}.{name}"]
                check(
                    (v is None) == (expected is None)
                    and (not v or (v["lag"] == expected["lag"] and v["seconds"] == expected.get("seconds"))),
                    "E233 lag",
                )
        row["likelihood"] = diagnostics(bits, blocks, indices)
        row["explanation"] = explain(row, indices, blocks)
        row["planned"] = None
        row["profile"] = None
        if not row["planned_exclusions"]:
            row["profile"] = before_after(bits, a)
            row["planned"] = evaluate(
                bits[a - 864 : a - 144],
                bits[a - 144 : a + 192],
                a - 144,
                planned=True,
                audit_rules=() if planned_audited else ("or",),
            )
            row["planned"]["deadline_index"] = a + 191
            row["planned"]["measurement_seconds"] = None if times is None else float(times[a + 191] - times[a])
            planned_audited = True
        out.append(row)
    check(len(marks) == len(old_markers), "E233 labels")
    return out


def describe(values):
    return {"n": len(values), "min": min(values), "median": median(values), "max": max(values)} if values else None


def summarize(files):
    windows = [v for blocks, rows in files for v in rows]
    loads = [signals(blocks) for blocks, rows in files]
    plans = [v["planned"] for v in windows if v["planned"] is not None]
    summary = {
        "files": len(files),
        "blocks": sum(len(b) for b, r in files),
        "markers": len(windows),
        "availability": {s: sum(v["coverage"] == s for v in windows) for s in ("full", "partial", "none")},
        "available_ticks": sum(v["eligible_ticks"] for v in windows),
        "window_ticks": sum(v["stop_exclusive"] - v["index"] for v in windows),
        "observable_192": sum(v["eligible_ticks"] == 192 for v in windows),
        "threshold_fallbacks": sum(v["likelihood"]["threshold_fallbacks"] for v in windows),
        "max_log_p_error": max((v["likelihood"]["max_log_p_error"] for v in windows), default=0),
        "stage_hits": {
            n: sum(bool(v["eligible_ticks"]) and v["likelihood"]["max"][n]["crossed"] for v in windows) for n in STEPS
        },
        "planned": {
            "eligible": len(plans),
            "reasons": {k: sum(k in v["planned_exclusions"] for v in windows) for k in EXCLUSIONS},
            "alerts": {n: sum(p["alerts"][n] is not None for p in plans) for n in RULES},
            "plus_030": sum(v["profile"]["plus_030"] for v in windows if v["profile"]),
        },
    }
    for group in ("alerts", "raw", "raw_first", "threshold"):
        summary[group] = {}
        for n in loads[0][group]:
            total = sum(len(v[group][n]) for v in loads)
            found = [v[group][n] for v in windows if v[group][n]]
            matched = sum(v["count"] for v in found)
            row = {
                "count": total,
                "hits": len(found),
                "outside": total - matched,
                "duplicates_in_windows": matched - len(found),
                "lag": describe([v["lag"] for v in found]),
                "measurement_seconds": describe([v["seconds"] for v in found if v["seconds"] is not None]),
            }
            if group == "alerts":
                reasons = Counter(v["explanation"][n]["cause"] for v in windows)
                check(len(found) == reasons["hit"] and total >= matched, "load accounting")
                row["causes"] = {c: reasons[c] for c in CAUSES}
                row["synchronous_windows"] = sum(v["explanation"][n]["coincidences"] > 0 for v in windows)
            summary[group][n] = row
    summary["criterion"] = {
        n: len(windows) >= 5 and 2 * summary["alerts"][n]["hits"] >= len(windows) for n in ("or", "standalone")
    }
    return summary
