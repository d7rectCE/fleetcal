"""E239. Pair outcomes and label directions only after the blind log is sealed."""

from collections import Counter

from adaptive_replay import CUTS, RULES, H, check, compare_flags, retrospective, stop
from losses import before_after
from windows import SOURCES, coverage, describe, hit, signals

REASONS = ("unavailable", "no_crossing", "no_flag", "different_tick", "spent", "hit")
DIRECTIONS = ("rise_030", "rise_small", "fall", "equal")


def direction(profile):
    change = profile["after"]["errors"] * 864 - profile["before"]["errors"] * 192
    if change == 0:
        return "equal"
    if change < 0:
        return "fall"
    return "rise_030" if 10 * change >= 3 * 864 * 192 else "rise_small"


def paired(old, new):
    return ("both" if new else "lost") if old else ("gained" if new else "neither")


def explain(row, idx, blocks):
    """Classify in the prescribed order, including each earlier occupied slot."""
    out = {}
    for rule in RULES:
        seats = []
        joint = []
        releases = []
        for start in sorted({i // H * H for i in idx}):
            block = blocks[start // H - 1]
            tick = block["alerts"][rule]
            release = None if tick is None else start + tick - 1
            crossed = {start + t - 1 for t in block["crossings"] if start + t - 1 in idx}
            if rule != "standalone":
                crossed.intersection_update(i for _, i, names, _ in block["flags"] if rule == "or" or rule in names)
            joint.extend(sorted(crossed))
            seats.append(
                {"start": start, "release": release, "spent_at_entry": release is not None and release < row["index"]}
            )
            if crossed:
                check(release is not None and release <= min(crossed), "missed opportunity before a release")
            if release in idx:
                check(release == min(crossed), "first issue within window")
                releases.append(release)
        issued = row["alerts"][rule]
        check(
            (not issued and not releases)
            or (issued and issued["count"] == len(releases) and issued["index"] == releases[0]),
            "window count",
        )
        if not idx:
            reason = "unavailable"
        elif not row["threshold"]["standalone"]:
            reason = "no_crossing"
        elif rule != "standalone" and not row["raw"][rule]:
            reason = "no_flag"
        elif not joint:
            reason = "different_tick"
        elif not issued:
            reason = "spent"
        else:
            reason = "hit"
        out[rule] = {"reason": reason, "joint": joint, "slots": seats, "issues": releases}
    return out


def join(record, blocks, old):
    bits, marks, times = record
    signals_by_group = signals(blocks)
    results = []
    check(len(marks) == len(old), "marker count")
    for j, a in enumerate(marks):
        stop()
        past = old[j]
        row, idx = coverage(a, marks[j + 1] if j + 1 < len(marks) else len(bits), len(bits))
        check(all(row[k] == past[k] for k in row), "E238 window geometry")
        check(not row["planned_exclusions"] and past["planned"] is not None, "expected all archived plans")
        for group, entries in signals_by_group.items():
            row[group] = {name: hit(vals, a, row["stop_exclusive"], times) for name, vals in entries.items()}
        check(row["raw"] == past["raw"] and row["raw_first"] == past["raw_first"], "E238 flag coverage")
        row["explanation"] = explain(row, idx, blocks)
        profile = before_after(bits, a)
        check(profile == past["profile"], "anchored error fractions")
        row["profile"] = profile
        row["direction"] = direction(profile)
        pl = retrospective(
            bits[a - 864 : a - 144], bits[a - 144 : a + 192], a - 144, audit=("standalone", "or") if j == 0 else ()
        )
        compare_flags(pl, past["planned"])
        pl["deadline_index"] = a + 191
        pl["measurement_seconds"] = None if times is None else float(times[a + 191] - times[a])
        row["planned"] = pl
        row["pairs"] = {
            "continuous_E238": {k: paired(past["alerts"][k], row["alerts"][k]) for k in RULES},
            "planned_E238": {k: paired(past["planned"]["alerts"][k], pl["cuts"]["145"]["alerts"][k]) for k in RULES},
            "relative_to_145": {
                c: {k: paired(pl["cuts"]["145"]["alerts"][k], values["alerts"][k]) for k in RULES}
                for c, values in pl["cuts"].items()
            },
        }
        results.append(row)
    return results


def tally(values, labels):
    totals = Counter(values)
    check(set(totals) <= set(labels), "unexpected category")
    return {n: totals[n] for n in labels}


def pairs(values):
    return tally(values, ("both", "gained", "lost", "neither"))


def by_sign(rows):
    ans = tally((r["direction"] for r in rows), DIRECTIONS)
    ans["rise_total"] = ans["rise_small"] + ans["rise_030"]
    return ans


def basic(markers, group, name, n):
    matches = [r[group][name] for r in markers if r[group][name]]
    used = sum(v["count"] for v in matches)
    check(n >= used, "unmatched load")
    return {
        "count": n,
        "hits": len(matches),
        "outside": n - used,
        "duplicates": used - len(matches),
        "lag": describe([v["lag"] for v in matches]),
        "measurement_seconds": describe([v["seconds"] for v in matches if v["seconds"] is not None]),
    }


def summary_group(files):
    rows = [r for blocks, data in files for r in data]
    streams = [signals(blocks) for blocks, data in files]
    out = {
        "files": len(files),
        "blocks": sum(len(b) for b, r in files),
        "markers": len(rows),
        "coverage": tally((r["coverage"] for r in rows), ("full", "partial", "none")),
        "eligible_ticks": sum(r["eligible_ticks"] for r in rows),
        "directions": by_sign(rows),
        "planned": {},
    }
    for group in ("raw", "raw_first", "threshold", "alerts"):
        out[group] = {}
        for name in streams[0][group]:
            n = sum(len(s[group][name]) for s in streams)
            entry = basic(rows, group, name, n)
            if group == "alerts":
                met = [r for r in rows if r["alerts"][name]]
                issues = [r for r in met for _ in r["explanation"][name]["issues"]]
                entry.update(
                    {
                        "by_hit": by_sign(met),
                        "by_issue": {**by_sign(issues), "outside": entry["outside"]},
                        "causes": tally((r["explanation"][name]["reason"] for r in rows), REASONS),
                        "joint_windows": sum(bool(r["explanation"][name]["joint"]) for r in rows),
                        "joint_ticks": sum(len(r["explanation"][name]["joint"]) for r in rows),
                        "pairs_E238": pairs(r["pairs"]["continuous_E238"][name] for r in rows),
                    }
                )
                check(
                    entry["causes"]["hit"] == entry["hits"] and len(issues) + entry["outside"] == n, "loss accounting"
                )
            out[group][name] = entry
    for key in map(str, CUTS):
        values = [r["planned"]["cuts"][key] for r in rows]
        star = sum(v["D_star"] for v in values)
        part = {
            "D_star": star,
            "D_by_sign": by_sign([r for r, v in zip(rows, values, strict=True) if v["D_star"]]),
            "outside_D": len(rows) - star,
            "B": sum(v["B"] for v in values),
            "rules": {},
        }
        for name in RULES:
            hit_rows = [r for r, v in zip(rows, values, strict=True) if v["alerts"][name]]
            paid = sum(bool(v["raw_alerts"][name]) and not v["alerts"][name] for v in values)
            pure = sum(v["D_star"] and bool(v["alerts"][name]) for v in values)
            raw = sum(bool(v["raw_alerts"][name]) for v in values)
            check(len(hit_rows) == raw + pure - paid, "reserve accounting")
            entry = {
                "hits": len(hit_rows),
                "by_hit": by_sign(hit_rows),
                "on_D": pure,
                "outside_D": len(hit_rows) - pure,
                "raw_rank_hits": raw,
                "lost_to_fee": paid,
                "relative_to_145": pairs(r["pairs"]["relative_to_145"][key][name] for r in rows),
            }
            if key == "145":
                entry["pairs_E238"] = pairs(r["pairs"]["planned_E238"][name] for r in rows)
            part["rules"][name] = entry
        out["planned"][key] = part
    out["primary_pass"] = len(rows) >= 5 and 2 * out["alerts"]["or"]["hits"] >= len(rows)
    return out


def summarize(meta, logs, joined):
    total = {}
    files = {}
    for source in SOURCES:
        ix = [i for i, v in enumerate(meta) if v["source"] == source]
        total[source] = summary_group([(logs[i], joined[i]) for i in ix])
        for i in ix:
            files[meta[i]["name"]] = summary_group([(logs[i], joined[i])])
    for name, b, n in zip(SOURCES, (387, 1062), (10, 244), strict=True):
        check((total[name]["blocks"], total[name]["markers"]) == (b, n), "complete archive")
    uci = total["UCI gas"]["planned"]["145"]
    check((uci["D_star"], uci["D_by_sign"]["rise_total"], uci["D_by_sign"]["fall"]) == (136, 72, 64), "E238 pure steps")
    return {
        "by_source": total,
        "by_file": files,
        "primary_pass": all(r["primary_pass"] for r in total.values()),
        "quota": "1/2000",
        "event_order": ["local_tick", "index", "names", "p_now_ceiling_15"],
        "directions": list(DIRECTIONS),
        "causes": list(REASONS),
    }
