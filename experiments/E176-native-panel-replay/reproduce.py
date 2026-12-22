"""Replay E143 flags and E78 live losses. Never read unregistered raw signals."""

import argparse
import hashlib
import io
import json
import platform
import sys
import tomllib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.annotate import validate_log
from fleetcal.panel import PanelCalibration
from fleetcal.quality import LossPathPolicy

E143 = HERE.parent / "E143-zema-native-rank" / "results"
E78 = HERE.parent / "E78-bike-sharing-chronological" / "results"
INPUTS = {
    E143 / "primary-result.json": "af3d7585b57cdf7fa8281d88244c9f25be3d9c64e95b14b34b93848a62101d6f",
    E143 / "role-enumeration.json": "68f3f7f0c67af8372d515886ba96d2de2183a02e0d6db36745f36c12ed7d5583",
    E78 / "paths.npz": "83fec204518aaf48c350bd891341a147fc84fc67eb720813aaaf7e3459dfcdab",
    E78 / "summary.json": "45b55d2254138f8ccdf9519384f5a79d7cf01ed498ffd9b229c4529d0ecd5e15",
}
SENSORS = ("TS1", "TS2")
BIKES = ("casual", "registered")
UNITS = np.array([2.0, 10.0])
DEMO_ROLE = 5


def check(ok, context):
    if not ok:
        raise AssertionError(context)


def digest(path):
    data = path.read_bytes()
    if path.suffix in {".json", ".py"}:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def scores(row):
    return [None if value == -np.inf else float(value) for value in row]


def local_ranks(reference, path):
    return 1 + np.sum(reference[:, None, :] >= path[None, :, :], axis=0)


def replay(names, reference, path, *, basis="empirical", fixed=False):
    """Check all prefixes against direct, unsorted counts on the supplied arrays."""
    m = len(reference)
    d = m + 1
    maxima = reference.max(axis=1)
    position = int(m >= 59) if fixed else d // 20
    cutoff = sorted(maxima, reverse=True)[position - 1] if position else -np.inf
    ready = bool(np.isfinite(cutoff))
    c = PanelCalibration(names, [scores(row) for row in reference], horizon=len(path), basis=basis, fixed_maximum=fixed)
    diag = c.diagnostics()
    status = "ready" if ready else "no_finite_threshold" if position else "insufficient_history"
    check(diag["threshold"] == (float(cutoff) if ready else None) and diag["status"] == status, diag)
    check(diag["ready"] == ready and diag["reference_periods"] == m and diag["local_minimum_periods"] == 39, diag)
    check(diag["minimum_periods"] == (59 if fixed else 19) and diag["rank_floor"] == 1 / d, diag)
    check(diag["proposal_scope"] == "empirical" and not diag["local_p_values"], diag)
    local = local_ranks(reference, path)
    group = 1 + np.sum(maxima[:, None] >= path.max(axis=1)[None, :], axis=0)
    local_first = [next((t for t, r in enumerate(col, 1) if 40 * r <= d), 0) for col in local.T]
    monitor = c.monitor()
    proposals = []
    running = np.minimum.accumulate(local, axis=0)
    best = np.minimum.accumulate(group)
    for t, row in enumerate(path, 1):
        chosen = ()
        crosses = max(row) > max(maxima) if fixed else 20 * group[t - 1] <= d
        if ready and not proposals and crosses:
            j = int(np.argmax(row))
            chosen = (names[j],)
            proposals.append(
                {"tick": t, "address": names[j], "score": float(row[j]), "fleet_tail_at_tick": int(group[t - 1]) / d}
            )
        observed = monitor.observe(scores(row))
        result = monitor.result()
        check(observed == chosen and result["proposals"] == proposals, (m, t, observed, proposals, result))
        check(result["elapsed"] == t and result["closed"] == (t == len(path)), result)
        for actual, r, formal in [
            (result["fleet"], int(best[t - 1]), basis == "exchangeable_panels"),
            *((result["local"][name], int(running[t - 1, j]), False) for j, name in enumerate(names)),
        ]:
            check(actual["rank"] == r and actual["denominator"] == d and actual["tail"] == r / d, (result, r, d))
            check(actual["p_value"] == (r / d if formal else None), result)
    return {
        "m": m,
        "status": status,
        "threshold": diag["threshold"],
        "rank": int(best[-1]),
        "local": running[-1].tolist(),
        "separate_ticks": local_first,
        "first": proposals[0] if proposals else None,
    }


def smoke():
    reference = np.tile([7.0, 8.0], (19, 1))
    path = np.array([[8.0, 7.0], [10.0, 10.0], [7.0, 99.0]])
    row = replay(SENSORS, reference[:18], path)
    check(row["status"] == "insufficient_history" and row["first"] is None, row)
    row = replay(SENSORS, reference, path)
    check(row["first"]["tick"] == 2 and row["first"]["address"] == "TS1", row)
    empty = np.full_like(reference, -np.inf)
    row = replay(SENSORS, empty, np.full((2, 2), -np.inf))
    check(row["rank"] == 20 and row["status"] == "no_finite_threshold", row)
    check(replay(SENSORS, empty, path)["first"] is None, "no finite cutoff")


def zema_paths():
    archived = read(E143 / "primary-result.json")
    check(archived["J"] == 37, "E143 primary role changed")
    paths = np.full((48, 60, 2), -np.inf)
    ids = []
    for j, name in enumerate(SENSORS):
        rows = archived["sensors"][name]["paths"]
        check(len(rows) == 48, name)
        for i, row in enumerate(rows):
            check(
                row["role"] == i and row["complete"] and row["seconds_observed"] == 60 and not row["missing_seconds"],
                row,
            )
            if j == 0:
                ids.append(row["row_id"])
            check(ids[i] == row["row_id"], "E143 unsynchronized")
            for event in row["events"]:
                t = event["second"] - 1
                check(9 <= t < 60 and paths[i, t, j] == -np.inf, event)
                paths[i, t, j] = event["native_score"]
            check(scores(paths[i].max(axis=0))[j] == row["maximum"], row)
    check(len(set(ids)) == 48, "duplicate ZeMA rows")
    return paths, ids


def demo(paths, ids):
    logs = []
    for j, name in enumerate(SENSORS):
        ref, query = [], []
        for i, row in enumerate(ids):
            ticks = []
            for t, value in enumerate(paths[i, :, j], 1):
                tick = {"tick": t, "observed": True, "flag": bool(np.isfinite(value))}
                if tick["flag"]:
                    tick["native_score"] = float(value)
                ticks.append(tick)
            periods = query if i == DEMO_ROLE else ref
            periods.append({"period_id": f"zema-{row}", "normal": True, "ticks": ticks})
        item = {
            "address_id": name,
            "horizon": 60,
            "score_scope": "flags",
            "detector_identity": f"E143-PH-up-{name}",
            "reference_pool": {"cohort_id": "E143-other-47", "periods": ref},
            "query": {"cohort_id": "E143-role-5", "periods": query},
        }
        validate_log(item)
        logs.append(item)
    return {"logs": logs}


def zema(paths, ids):
    archived = read(E143 / "role-enumeration.json")["records"]
    check(len(archived) == 48, "E143 role count")
    rows = []
    for i, old in enumerate(archived):
        row = replay(SENSORS, np.delete(paths.max(axis=1), i, axis=0), paths[i], basis="exchangeable_panels")
        check(i == old["role"] and ids[i] == old["row_id"], old)
        for j, name in enumerate(SENSORS):
            check(row["local"][j] / 48 == old[f"{name}_p"], (row, old))
            check(np.isfinite(paths[i, :, j]).sum() == old[f"{name}_flags"], old)
        check(min(1.0, 2 * min(row["local"]) / 48) == old["p_fleet"], (row, old))
        rows.append(dict(role=i, row_id=ids[i], bonferroni=old["p_fleet"], **row))
    grid = [sum(row["rank"] <= k for row in rows) for k in range(1, 49)]
    check(all(count <= k for k, count in enumerate(grid, 1)) and sum(bool(r["first"]) for r in rows) <= 2, grid)
    return {
        "roles": rows,
        "cumulative_counts": grid,
        "primary": 37,
        "separate": sum(sum(t > 0 for t in r["separate_ticks"]) for r in rows),
        "panel": sum(bool(r["first"]) for r in rows),
        "flags": np.isfinite(paths).sum(axis=(0, 1)).tolist(),
    }


def day_summary(days, method):
    names = ("workday", "weekend", "holiday")
    stats = {
        r: [sum(day["role"] == r for day in days), sum(day["role"] == r and day["covered"] for day in days)]
        for r in names
    }
    totals = {k: [0, 0] for k in ("false", "holiday_alerts", "hits", "targets", "uncovered_alerts")}
    target_days = hit_days = dual = 0
    for day in days:
        if method == "separate":
            alerts = [t > 0 for t in day["separate_ticks"]]
        else:
            alerts = [day["first"] is not None and day["first"]["address"] == name for name in BIKES]
        if day["covered"] and day["role"] == "weekend":
            targets = day["targets"]
            target_days += any(targets)
            dual += all(targets)
            hit_days += any(t and a for t, a in zip(targets, alerts, strict=True))
            for j in range(2):
                totals["targets"][j] += targets[j]
                totals["hits"][j] += targets[j] and alerts[j]
        else:
            key = (
                "uncovered_alerts" if not day["covered"] else "false" if day["role"] == "workday" else "holiday_alerts"
            )
            for j in range(2):
                totals[key][j] += alerts[j]
    return {
        "m": days[0]["m"],
        "method": method,
        "roles": stats,
        "target_days": target_days,
        "dual": dual,
        "hit_days": hit_days,
        "rate": sum(totals["false"]) / stats["workday"][1],
        **totals,
    }


def bike():
    policy = LossPathPolicy(24, range(1, 25), minimum_targets=6)
    old = read(E78 / "summary.json")
    with np.load(E78 / "paths.npz", allow_pickle=False) as doc:
        dates, bank, test, roles, loss, live = (doc[k] for k in ("dates", "bank", "test", "roles", "losses", "live"))
        leave = np.column_stack([doc[f"live_reference_releases_{j}"] for j in range(2)])
    dates = dates.astype("datetime64[D]")
    check(np.array_equal(dates, np.arange("2011-01-01", "2013-01-01", dtype="datetime64[D]")), "E78 day grid")
    valid = np.isfinite(loss).all(axis=2)
    check(np.array_equal(valid, np.isfinite(loss).any(axis=2)), "asynchronous losses")
    counts = valid.sum(axis=1)
    check(
        np.array_equal(
            bank,
            np.flatnonzero(
                (dates >= np.datetime64("2012-01-01"))
                & (dates < np.datetime64("2012-07-01"))
                & (roles == "workday")
                & (counts >= 18)
            ),
        ),
        "E78 bank",
    )
    check(
        np.array_equal(test, np.flatnonzero(dates >= np.datetime64("2012-07-01")))
        and len(bank) == 125
        and len(test) == 184,
        "E78 test",
    )
    raw = np.full_like(loss, -np.inf)
    for i in np.r_[bank, test]:
        for j in range(2):
            stream = (float(v) if np.isfinite(v) else None for v in loss[i, :, j])
            raw[i, :, j] = [-np.inf if x is None else x for x in policy.scores(stream)]
        check(np.array_equal(np.isfinite(raw[i]).all(axis=1), valid[i].cumsum() >= 6), str(dates[i]))
        check(np.array_equal(np.isfinite(raw[i]).any(axis=1), valid[i].cumsum() >= 6), str(dates[i]))
    scaled = raw / UNITS
    maxima = raw.max(axis=1)
    scaled_maxima = scaled.max(axis=1)
    loo = []
    for k, i in enumerate(bank):
        ref = np.delete(bank, k)
        check(
            np.array_equal(local_ranks(maxima[ref], raw[i]), local_ranks(scaled_maxima[ref], scaled[i])), str(dates[i])
        )
        row = replay(BIKES, scaled_maxima[ref], scaled[i])
        check(row["separate_ticks"] == leave[k].tolist(), (i, row, leave[k]))
        loo.append({"date": str(dates[i]), **row})
    paths = {}
    stats = {"3": [], "4": []}
    for m, fixed in ((18, False), (19, False), (39, False), (125, False), (125, True)):
        label = "fixed" if fixed else "panel"
        ref = bank[:m]
        days = []
        for i in test:
            check(
                np.array_equal(local_ranks(maxima[ref], raw[i]), local_ranks(scaled_maxima[ref], scaled[i])),
                str(dates[i]),
            )
            row = replay(BIKES, scaled_maxima[ref], scaled[i], fixed=fixed)
            if m == 125:
                check(row["separate_ticks"] == live[i].tolist(), (i, row, live[i]))
            days.append(dict(date=str(dates[i]), quarter="3" if dates[i] < np.datetime64("2012-10-01") else "4", **row))
        paths[f"{label}-{m}"] = days
    # Only now attach the future coverage mask and the effect labels.
    means = np.divide(
        np.nansum(loss, axis=1), counts[:, None], out=np.full((len(counts), 2), np.nan), where=counts[:, None] > 0
    )
    base = np.median(means[bank], axis=0)
    limit = np.maximum(1.5 * base, base + UNITS)
    check(np.array_equal(limit, old["target"]) and np.array_equal(base, old["reference_median_mae"]), "E78 labels")
    for mode, days in paths.items():
        fixed = mode.startswith("fixed")
        for i, row in zip(test, days, strict=True):
            covered = bool(counts[i] >= 18)
            target = (means[i] >= limit).tolist() if covered and roles[i] == "weekend" else [False, False]
            row.update(covered=covered, role=str(roles[i]), targets=target)
        for q, results in stats.items():
            subset = [d for d in days if d["quarter"] == q]
            for method in ("fixed",) if fixed else ("separate", "panel"):
                data = day_summary(subset, method)
                if data["m"] == 125 and method == "separate":
                    actual = old["quarters"][q]
                    check(data["roles"] == actual["roles"], "E78 coverage")
                    for key in ("false", "holiday_alerts", "hits", "targets"):
                        check(data[key] == [item[key] for item in actual["live"]["models"]], (data, key))
                results.append(data)
    return {"daily": paths, "leave_one_out": loo, "quarters": stats, "effect": limit.tolist(), "scale": UNITS.tolist()}


def plot(quarters):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(10.4, 4.2), layout="constrained")
    axes = fig.subplots(1, 2)
    labels = {"separate": "Два адреса", "panel": "Одна заявка", "fixed": "Максимум"}
    for index, (ax, title) in enumerate(
        zip(axes, ("Предложений за рабочие сутки", "Выходные с найденной целью, %"), strict=True)
    ):
        for q, offset, color in (("3", -0.12, "#005f73"), ("4", 0.12, "#ba4515")):
            table = quarters[q]
            values = [r["rate"] if index == 0 else 100 * r["hit_days"] / r["target_days"] for r in table]
            y = np.arange(len(table)) + offset
            ax.scatter(values, y, label="III кв." if q == "3" else "IV кв.", color=color, s=32, zorder=3)
            if index == 0:
                ax.set_yticks(range(len(table)), [f"{labels[r['method']]} · {r['m']}" for r in table])
            else:
                ax.set_yticks(range(len(table)), [""] * len(table))
        ax.invert_yaxis()
        ax.set_title(title, fontsize=11, loc="left")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", alpha=0.22)
        ax.set_axisbelow(True)
        if index == 0:
            ax.axvline(0.05, color="#5e6367", ls="--", lw=1, label="Ориентир 0,05")
            ax.legend(loc="upper right", fontsize=9)
        else:
            ax.set_xlim(-4, 104)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=165)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for flag in ("smoke", "run", "verify", "demo"):
        group.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        print("E176 smoke passed")
        return
    for path, sha in INPUTS.items():
        if not args.demo or path.parent == E143:
            check(digest(path) == sha, f"input changed: {path.name}")
    paths, ids = zema_paths()
    example = encode(demo(paths, ids))
    if args.demo:
        sys.stdout.buffer.write(example)
        return
    smoke()
    z = zema(paths, ids)
    b = bike()
    summaries = {
        "zema": {k: v for k, v in z.items() if k != "roles"},
        "bike": {k: v for k, v in b.items() if k not in {"daily", "leave_one_out"}},
        "bank_roles": {
            method: sum(
                bool(row["first"]) if method == "panel" else sum(t > 0 for t in row["separate_ticks"])
                for row in b["leave_one_out"]
            )
            for method in ("panel", "separate")
        },
        "queries": len(z["roles"]) + len(b["leave_one_out"]) + sum(map(len, b["daily"].values())),
        "ticks": 60 * len(z["roles"]) + 24 * (len(b["leave_one_out"]) + sum(map(len, b["daily"].values()))),
        "discrepancies": 0,
    }
    artifacts = {
        "results/demo.json": example,
        "results/zema.json": encode(z["roles"]),
        "results/bike.json": encode({"late": b["daily"], "bank": b["leave_one_out"]}),
        "results/summary.json": (json.dumps(summaries, indent=2, allow_nan=False, sort_keys=True) + "\n").encode(),
    }
    status = HERE / "results/status.json"
    if args.run:
        for name, content in artifacts.items():
            path = HERE / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
        (HERE / "report").mkdir(exist_ok=True)
        (HERE / "report/bikes.png").write_bytes(plot(read(HERE / "results/summary.json")["bike"]["quarters"]))
        versions = {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
        }
        sources = [
            Path(__file__),
            CODE / "fleetcal/panel.py",
            CODE / "fleetcal/fleet.py",
            CODE / "fleetcal/quality.py",
            CODE / "fleetcal/period.py",
        ]
        status.write_bytes(
            encode(
                {
                    "state": "complete",
                    "versions": versions,
                    "inputs": {p.relative_to(CODE).as_posix(): v for p, v in INPUTS.items()},
                    "sources": {p.resolve().relative_to(CODE).as_posix(): digest(p) for p in sources},
                    "artifacts": {name: digest(HERE / name) for name in [*artifacts, "report/bikes.png"]},
                }
            )
        )
    saved = read(status)
    check(saved["state"] == "complete", saved["state"])
    for key in ("sources", "inputs", "artifacts"):
        for name, value in saved[key].items():
            check(digest((HERE if key == "artifacts" else CODE) / name) == value, f"digest mismatch: {name}")
    for name, value in artifacts.items():
        check((HERE / name).read_bytes().replace(b"\r\n", b"\n") == value, f"replay mismatch: {name}")
    print(f"E176 checked {summaries['queries']} paths and {summaries['ticks']} updates, 0 discrepancies")


if __name__ == "__main__":
    main()
