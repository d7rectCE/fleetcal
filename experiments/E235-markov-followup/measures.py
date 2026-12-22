"""E235. Each indicator has the entire seed/law cell as denominator."""

import numpy as np
from delayed import H, e
from scipy.stats import beta

ALPHA = 0.05 / 80
ENDS = (336, 720)


def cp(x, n):
    return [
        float(beta.ppf(ALPHA, x, n - x + 1)) if x else 0.0,
        float(beta.isf(ALPHA, x + 1, n - x)) if x < n else 1.0,
    ]


def distribution(a):
    values, counts = np.unique(a, return_counts=True)
    return {str(int(v)): int(c) for v, c in zip(values, counts, strict=True)}


def n_true(a):
    return int(np.count_nonzero(a))


def per_row(events, n):
    return np.bincount(events["row"].astype(int), minlength=n)


def first_for(events, n):
    result = np.full(n, 721)
    np.minimum.at(result, events["row"], events["t"] + events["h"])
    return result


def availability(t, rows, n, start, end):
    flags = (t >= start) & (t <= end)
    nf = np.bincount(rows[flags], minlength=n)
    counts, closed = {}, {}
    for h in H:
        match = flags & (t <= end - h)
        f = np.bincount(rows[match], minlength=n)
        counts[str(h)] = n_true(f)
        closed[str(h)] = int(f.sum())
    return {
        "flag_paths": n_true(nf),
        "flags": int(nf.sum()),
        "flags_per_path": distribution(nf),
        "paths_with_window": counts,
        "windows": closed,
        "no_flag": n - n_true(nf),
        "flagged_but_no_window": n_true(nf) - counts["96"],
        "flags_without_any_window": int(nf.sum()) - closed["96"],
        "missing_windows": 3 * int(nf.sum()) - sum(closed.values()),
    }


def change(events, n, first, available, end):
    t = events["t"]
    when = t + events["h"]
    in_time = (when >= 145) & (when <= end)
    good = events[in_time & (t >= 145)]
    early = events[in_time & (t < 145)]
    good_n = per_row(good, n)
    early_n = per_row(early, n)
    first_good = first_for(good, n)
    first_mask = np.diff(events["row"], prepend=-1) != 0
    timely_first = first_mask & in_time
    success = good_n > 0
    x = n_true(success)
    both = n_true(success & (early_n > 0))
    old_origin_only = n_true((early_n > 0) & ~success)
    any_n = good_n + early_n
    delay = first_good[success] - 144
    penalty = end - 144 + 1
    e.check(n_true(any_n) == x + old_origin_only, "origin split")
    e.check(n_true(timely_first) == n_true((first >= 145) & (first <= end)), "single review")
    e.check(x <= available["paths_with_window"]["96"], "no eligible window")
    e.check(n_true(first_good <= end) == x, "timely first")
    return {
        "deadline": end,
        "eligible": available,
        "closed_no_success": available["paths_with_window"]["96"] - x,
        "successes": x,
        "rate": x / n,
        "cp": cp(x, n),
        "any_origin_paths": n_true(any_n),
        "old_flag_paths": n_true(early_n),
        "old_flag_only_paths": old_origin_only,
        "both_origins_paths": both,
        "old_flag_releases": len(early),
        "qualifying_releases": len(good),
        "qualifying_releases_by_h": distribution(good["h"]),
        "qualifying_count_distribution": distribution(good_n),
        "any_origin_count_distribution": distribution(any_n),
        "qualifying_extra": len(good) - x,
        "any_origin_extra": int(any_n.sum()) - n_true(any_n),
        "single_review_any": n_true(timely_first),
        "single_review_qualifying": n_true(timely_first & (t >= 145)),
        "single_review_any_rate": n_true(timely_first) / n,
        "single_review_qualifying_rate": n_true(timely_first & (t >= 145)) / n,
        "first_qualifying_tick": distribution(first_good[success]),
        "mean_delay": float(delay.mean()) if x else None,
        "delay_penalty": penalty,
        "mean_penalized": (int(delay.sum()) + penalty * (n - x)) / n,
    }


def metrics(data, law):
    n = len(data["bits"])
    offsets = data["offsets"]
    ticks = data["tick"]
    releases = data["releases"]
    flag_counts = np.diff(offsets).reshape(n, 5)
    position = np.repeat(np.arange(5 * n, dtype=np.int32), flag_counts.ravel().astype(int))
    answer = {}
    for d, name in enumerate(e.DETECTORS):
        events = releases[releases["source"] == d]
        total, first = data["total"][:, d], data["first"][:, d]
        e.check(np.array_equal(per_row(events, n), total), "totals")
        e.check(np.array_equal(first_for(events, n), np.where(first > 0, first, 721)), "first decisions")
        chosen = position % 5 == d
        rows, t = position[chosen] // 5, ticks[chosen]
        looks = availability(t, rows, n, 1, 720)
        row = {
            "full_period": looks,
            "releases": len(events),
            "paths": n_true(total),
            "extra": len(events) - n_true(total),
            "counts": distribution(total),
            "first_tick": distribution(first),
            "release_h": distribution(events["h"]),
            "release_k": distribution(events["k"]),
            "flags_with_multiple_passing_looks": n_true(np.isin(data["passed"][chosen], [3, 5, 6, 7])),
        }
        if law == "D":
            row.update(
                early_releases=n_true(events["t"] + events["h"] < 145),
                early_release_paths=n_true((first > 0) & (first < 145)),
                prechange_flags=n_true(t < 145),
                prechange_flag_paths=len(np.unique(rows[t < 145])),
                deadlines=[change(events, n, first, availability(t, rows, n, 145, end), end) for end in ENDS],
            )
        else:
            lo, hi = cp(row["paths"], n)
            row.update(
                any_rate=row["paths"] / n,
                any_cp=[lo, hi],
                mean_N=len(events) / n,
                fleet_estimate=100 * len(events) / n,
                mixed_EV=[100 * lo, 100 * (hi + 1 / 4000)],
            )
        answer[name] = row
    return answer


def verdicts(cells):
    result = {}
    for name in e.DETECTORS:
        changed = [c["policies"][name]["deadlines"] for c in cells if c["law"] == "D"]
        null = [c["policies"][name]["mixed_EV"] for c in cells if c["law"] != "D"]
        e.check(len(null) == 4 and len(changed) == 2, "wrong family size")
        level = (
            "supported"
            if all(hi <= 0.05 for lo, hi in null)
            else ("investigate" if any(lo > 0.05 for lo, hi in null) else "unresolved")
        )
        decision = []
        for j in range(2):
            bounds = [windows[j]["cp"] for windows in changed]
            decision.append(
                "confirmed"
                if all(lo >= 0.8 for lo, hi in bounds)
                else "refuted"
                if all(hi < 0.8 for lo, hi in bounds)
                else "unresolved"
            )
        result[name] = {
            "level": level,
            "primary": decision[0],
            "secondary": decision[1],
            "accepted": level == "supported" and decision[0] == "confirmed",
        }
    return result
