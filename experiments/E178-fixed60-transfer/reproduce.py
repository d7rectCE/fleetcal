"""Replay locked fixed-bank policies. No fitting on evaluation days."""

import argparse
import hashlib
import io
import json
import platform
import sys
import tomllib
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.panel import PanelCalibration
from fleetcal.quality import LossPathPolicy

E78 = HERE.parent / "E78-bike-sharing-chronological/results"
E85 = HERE.parent / "E85-household-transfer/results"
E176 = HERE.parent / "E176-native-panel-replay/results"
E177 = HERE.parent / "E177-rolling-panel/results"
SOURCES = {
    E78 / "paths.npz": "83fec204518aaf48c350bd891341a147fc84fc67eb720813aaaf7e3459dfcdab",
    E78 / "summary.json": "45b55d2254138f8ccdf9519384f5a79d7cf01ed498ffd9b229c4529d0ecd5e15",
    E85 / "paths.npz": "0f0a32789a640248366f87b35c16c60b8e410c141d545431ecb5c023ef569ab7",
    E85 / "summary.json": "bbdbf489fec3426066864713077b8a98201429be0cfa25a62c4447e7d1469617",
    E176 / "bike.json": "02b69a19032cba045c97e146231289eaffb8ce805f4f8d39164bb9579aafc929",
    E177 / "daily.json": "c2eeb2aa59bdc4e36ba575868ab86cdf4cc781a697fa2a72ff0483a7bce41dda",
}
SEEDS = (178001, 178002)
MODES = {"rank60": (60, False), "max60": (60, True), "rank125": (125, False), "max125": (125, True)}
TITLES = {
    "rank60": "Ранг 60",
    "max60": "Максимум 60",
    "rank125": "Ранг 125",
    "max125": "Максимум 125",
    "local": "Локальные",
}
DOMAINS = {"bike": "Велопрокат", "house": "Электропотребление"}
REPS = 4000


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    raw = path.read_bytes()
    if path.suffix in (".py", ".json", ".md"):
        raw = raw.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        raw = raw.split("\n## Результат".encode(), 1)[0].rstrip() + b"\n"
    return hashlib.sha256(raw).hexdigest()


def encode(data, *, compact=False):
    opts = {"separators": (",", ":")} if compact else {"indent": 2}
    return (json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True, **opts) + "\n").encode()


def same(a, b):
    np.testing.assert_array_equal(a, b)


def paths_from_losses(loss, days):
    policy = LossPathPolicy(24, range(1, 25), minimum_targets=6)
    paths = np.full(loss.shape, -np.inf)
    for i in days:
        for j in range(2):
            stream = (float(x) if np.isfinite(x) else None for x in loss[i, :, j])
            paths[i, :, j] = [x if x is not None else -np.inf for x in policy.scores(stream)]
    same(np.isfinite(paths[days]), np.isfinite(loss[days]).cumsum(axis=1) >= 6)
    return paths


def prepare(domain):
    house = domain == "house"
    base = E85 if house else E78
    with np.load(base / "paths.npz", allow_pickle=False) as doc:
        data = {k: doc[k] for k in doc.files}
    dates = data["dates"].astype("datetime64[D]")
    if house:
        same(dates, np.arange("2006-12-16", "2010-11-27", dtype="datetime64[D]"))
        # Restore the original day/hour/channel layout used by E85.
        loss = np.ascontiguousarray(data["losses"].transpose(1, 2, 0))
        roles = np.where((dates.astype(int) + 3) % 7 < 5, "workday", "weekend")
        names = ["active_power", "sub_metering_3"]
    else:
        same(dates, np.arange("2011-01-01", "2013-01-01", dtype="datetime64[D]"))
        loss = data["losses"]
        roles = data["roles"]
        names = ["casual", "registered"]
    full = np.isfinite(loss).all(axis=2)
    same(full, np.isfinite(loss).any(axis=2))
    counts = full.sum(axis=1)
    covered = counts >= (22 if house else 18)
    good = covered & (roles == "workday")
    year = dates.astype("datetime64[Y]").astype(int) + 1970
    month = dates.astype("datetime64[M]").astype(int) % 12
    quarter = month // 3 + 1
    means = np.divide(
        np.nansum(loss, axis=1), counts[:, None], out=np.full((len(counts), 2), np.nan), where=counts[:, None] > 0
    )
    old = load(base / "summary.json")
    if house:
        same(full, data["counts"] >= 48)
        same(data["forecast_train"], np.flatnonzero(good & (year == 2007)))
        train = good & (year == 2008)
        same(data["score_train"], np.flatnonzero(train))
        scale = np.median(means[train], axis=0)
        bank = np.flatnonzero(good & (year == 2009))
        days = np.flatnonzero(year == 2010)
        same(data["test"], days[covered[days]])
        check(len(bank) == 259 and len(data["test"]) == 314, "E85 coverage")
        same(np.abs(data["values"] - data["forecasts"][month]), loss)
        for k in range(12):
            same(np.nanmedian(data["values"][good & (year == 2007) & (month == k)], axis=0), data["forecasts"][k])
        limits = np.stack([1.5 * np.median(means[train & (quarter == q)], axis=0) for q in range(1, 5)])
        same(limits, [old["methods"]["quarter"]["collections"][str(q)]["target"] for q in range(1, 5)])
    else:
        scale = np.array([2.0, 10.0])
        bank = np.flatnonzero(good & (year == 2012) & (month < 6))
        days = np.flatnonzero(dates >= np.datetime64("2012-07-01"))
        same(data["test"], days)
        check(len(bank) == 125 and len(days) == 184, "E78 coverage")
        med = np.median(means[bank], axis=0)
        limit = np.maximum(1.5 * med, med + scale)
        same(limit, old["target"])
        limits = np.tile(limit, (4, 1))
    same(bank, data["bank"])
    check(bank[-1] < days[0] and np.all(scale > 0) and np.isfinite(scale).all(), "locked history")
    return data, names, dates, quarter, loss, scale, bank, days, means, limits, roles, covered


def crossings(eligible):
    return [int(np.argmax(col)) + 1 if col.any() else 0 for col in eligible.T]


def check_panel(cal, reference, path, strict):
    monitor = cal.monitor()
    m = len(reference)
    ranks = 1 + (reference[:, None, None] >= path[None, :, :]).sum(axis=0)
    active = (ranks == 1) if strict else (20 * ranks <= m + 1)
    same(active, path > cal.rule.threshold)
    expected = []
    for t, row in enumerate(path, 1):
        chosen = ()
        if not expected and active[t - 1].any():
            j = int(np.argmax(row))
            chosen = (cal.addresses[j],)
            expected.append(
                {
                    "address": chosen[0],
                    "tick": t,
                    "score": float(row[j]),
                    "fleet_tail_at_tick": int(ranks[t - 1, j]) / (m + 1),
                }
            )
        got = monitor.observe([float(v) if np.isfinite(v) else None for v in row])
        check(chosen == got, ("first", t, chosen, got))
    result = monitor.result()
    check(result["closed"] and result["proposals"] == expected and result["fleet"]["rank"] == ranks.min(), "panel")
    check(result["fleet"]["p_value"] is None and all(x["p_value"] is None for x in result["local"].values()), "no p")
    return {"first": expected[0] if expected else None, "crossings": crossings(active), "rank": int(ranks.min())}


def smoke():
    rows = np.column_stack([np.arange(60), np.arange(60)])
    path = np.array([[57, 57], [58, 58], [60, 61]], float)
    for fixed, probe, tick in [(False, path, 2), (True, path, 3), (True, np.minimum(path, 59), 0)]:
        c = PanelCalibration(["a", "b"], rows, horizon=3, fixed_maximum=fixed)
        item = check_panel(c, rows[:, 0], probe, fixed)
        check((item["first"] or {}).get("tick", 0) == tick, "smoke")


def replay(domain, small):
    data, names, dates, quarter, loss, scale, bank, test, means, limits, roles, covered = prepare(domain)
    house = domain == "house"
    if not house:
        e176 = load(E176 / "bike.json")["late"]["fixed-125"]
        e177 = load(E177 / "daily.json")
    days = test[:3] if small else test
    raw = paths_from_losses(loss, np.r_[bank, days])
    scaled = raw / scale
    rules = {}
    info = {}
    for mode, (m, fixed) in MODES.items():
        subset = bank[-m:]
        ref = scaled[subset].max(axis=1)
        maxima = ref.max(axis=1)
        c = PanelCalibration(names, ref, horizon=24, fixed_maximum=fixed)
        k = 1 if fixed else (m + 1) // 20
        check(c.rule.ready and c.rule.threshold == sorted(maxima, reverse=True)[k - 1], "ordinal")
        rules[mode] = (c, maxima)
        info[mode] = {"threshold": c.rule.threshold, "dates": list(map(str, dates[subset]))}
    rows = []
    for pos, i in enumerate(days):
        q = int(quarter[i])
        day = {"date": str(dates[i]), "quarter": q}
        for mode, (c, ref) in rules.items():
            day[mode] = check_panel(c, ref, scaled[i], MODES[mode][1])
        local = bank[quarter[bank] == q] if house else bank
        cols = raw[local].max(axis=1)
        cutoff = np.sort(cols, axis=0)[-((len(local) + 1) // 40)]
        local_ticks = crossings(raw[i] > cutoff)
        day["local"] = {"ticks": local_ticks, "threshold": cutoff.tolist(), "m": len(local)}
        if house:
            same(len(local), data["bank_size"][0, q - 1])
            same(cutoff, data["thresholds"][0, :, q - 1])
        else:
            same(local_ticks, data["live"][i])
            for mode, hist in [
                ("rank60", e177[pos]["fixed60"]),
                ("rank125", e177[pos]["fixed125"]),
                ("max125", e176[pos]),
            ]:
                check(
                    hist["first"] == day[mode]["first"]
                    and hist["rank"] == day[mode]["rank"]
                    and hist["threshold"] == info[mode]["threshold"],
                    (i, mode),
                )
        rows.append(day)
    for pos, (row, i) in enumerate(zip(rows, days, strict=True)):
        weekend = covered[i] and roles[i] == "weekend"
        targets = (means[i] >= limits[quarter[i] - 1]) if weekend else np.array([False, False])
        row.update(covered=bool(covered[i]), role=str(roles[i]), targets=targets.tolist())
        if house:
            same(targets, data["eligible"][:, i])
            if covered[i]:
                j = np.searchsorted(data["test"], i)
                same(data["test"][j], i)
                same(row["local"]["ticks"], data["alarms"][0, :, j])
        else:
            for k in ("date", "covered", "role", "targets"):
                check(row[k] == e176[pos][k] == e177[pos][k], (i, k))
    return rows, {"names": names, "scales": scale.tolist(), "banks": info, "target_levels": limits.tolist()}


def interval(days, nums, dens):
    # Shared indices for all modes and numerators, within each requested window.
    week = (np.array([d["date"] for d in days], dtype="datetime64[D]").astype(int) + 3) // 7
    _, indices = np.unique(week, return_inverse=True)
    total = indices.max() + 1
    n, d = (np.zeros((total, x.shape[1]), dtype=int) for x in (nums, dens))
    np.add.at(n, indices, nums)
    np.add.at(d, indices, dens)
    output = {}
    for seed in SEEDS:
        rng = np.random.Generator(np.random.PCG64(seed))
        sample = rng.integers(total, size=(REPS, total))
        top, bottom = n[sample].sum(axis=1), d[sample].sum(axis=1)
        ranges = []
        for a, b in zip(top.T, bottom.T, strict=True):
            use = b > 0
            bounds = np.quantile(a[use] / b[use], [0.025, 0.975]).tolist() if use.any() else [None, None]
            ranges.append({"bounds": bounds, "excluded": int((~use).sum())})
        output[str(seed)] = dict(zip(("false_load", "day_coverage", "address_1", "address_2"), ranges, strict=True))
    return output


def pair(old, new):
    return {"gained": int((new & ~old).sum()), "lost": int((old & ~new).sum())}


def metrics(rows, names):
    roles = np.array([r["role"] for r in rows])
    ok = np.array([r["covered"] for r in rows])
    targets = np.array([r["targets"] for r in rows])
    work = ok & (roles == "workday")
    wanted = targets.any(axis=1)
    result = {
        "coverage": {
            role: [int(((roles == role) & ok).sum()), int((roles == role).sum())]
            for role in ("workday", "weekend", "holiday")
        },
        "targets": targets.sum(axis=0).tolist(),
        "target_days": int(wanted.sum()),
        "dual": int(targets.all(axis=1).sum()),
    }
    for mode in (*MODES, "local"):
        if mode == "local":
            issued = np.array([r[mode]["ticks"] for r in rows]) > 0
            crossed = issued
        else:
            issued = np.array([[(r[mode]["first"] or {}).get("address") == name for name in names] for r in rows])
            crossed = np.array([r[mode]["crossings"] for r in rows]) > 0
        check(not (issued & ~crossed).any(), "ineligible")
        false = issued & work[:, None]
        hit = issued & targets
        day = hit.any(axis=1)
        all_hits = wanted & (issued | ~targets).all(axis=1)
        if mode == "rank60":
            base_false, base_hit, base_day = false, hit, day
        result[mode] = {
            "false": false.sum(axis=0).tolist(),
            "rate": float(false.sum() / work.sum()) if work.any() else None,
            "hit_days": int(day.sum()),
            "all_hit_days": int(all_hits.sum()),
            "hits": hit.sum(axis=0).tolist(),
            "blocked": (targets & crossed & ~issued).sum(axis=0).tolist(),
            "below": (targets & ~crossed).sum(axis=0).tolist(),
            "off_calendar": issued[(roles == "holiday") & ok].sum(axis=0).tolist(),
            "uncovered": issued[~ok].sum(axis=0).tolist(),
            "vs_rank60": {
                "days": pair(base_day, day),
                "addresses": [pair(base_hit[:, j], hit[:, j]) for j in (0, 1)],
                "false_addresses": pair(base_false, false),
            },
            "intervals": interval(
                rows,
                np.column_stack([false.sum(axis=1), day, hit]).astype(int),
                np.column_stack([work, wanted, targets]).astype(int),
            ),
        }
        if mode == "max60":
            outcome = [
                bool(20 * false.sum() <= work.sum()) if work.any() else None,
                bool(5 * day.sum() >= 3 * wanted.sum()) if wanted.any() else None,
            ]
            result["passed"] = False if False in outcome else None if None in outcome else True
    return result


def summarize(domain, rows, metadata):
    sections = {
        str(q): metrics([r for r in rows if r["quarter"] == q], metadata["names"])
        for q in sorted({r["quarter"] for r in rows})
    }
    old = load((E78 if domain == "bike" else E85) / "summary.json")
    for q, s in sections.items():
        if domain == "house":
            audit = old["methods"]["quarter"]["collections"][q]
            same(s["coverage"]["workday"][0], audit["healthy_periods"])
            same(s["coverage"]["weekend"][0], audit["weekends"])
            same(s["targets"], audit["effects"][-1]["target"])
            same(s["local"]["false"], audit["false"])
            same(s["local"]["hits"], audit["effects"][-1]["hit"])
        else:
            audit = old["quarters"][q]
            same(s["coverage"]["workday"][0], audit["normal"])
            same(s["coverage"]["weekend"][0], audit["weekend"])
            for key in ("false", "hits"):
                same(s["local"][key], [model[key] for model in audit["live"]["models"]])
    return {"dates": len(rows), "quarters": sections, "whole": metrics(rows, metadata["names"]), **metadata}


def plot(results):
    fig = Figure(figsize=(11, 6), layout="constrained")
    axes = fig.subplots(2, 2, sharex="col")
    for a, (domain, name) in enumerate(DOMAINS.items()):
        entries = results[domain]["quarters"]
        for col, heading in enumerate(("Заявок на рабочие сутки", "Целевых выходных с попаданием, %")):
            ax = axes[a, col]
            for i, (mode, color) in enumerate(zip(MODES, ["#3a668a", "#b44428", "#178665", "#8462aa"], strict=True)):
                val = [
                    x[mode]["rate"] if not col else 100 * x[mode]["hit_days"] / x["target_days"]
                    for x in entries.values()
                ]
                at = np.arange(len(entries)) + 0.17 * (i - 1.5)
                ax.barh(at, val, height=0.15, color=color, label=TITLES[mode])
            ax.axvline(60 if col else 0.05, color="#222", linestyle="--", linewidth=1)
            ax.set_yticks(range(len(entries)), [f"{q} кв." for q in entries])
            ax.invert_yaxis()
            ax.set_axisbelow(True)
            ax.grid(axis="x", alpha=0.22)
            if col:
                ax.set_xlim(0, 104)
            else:
                ax.set_ylabel(name)
            if not a:
                ax.set_title(heading)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=140)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("smoke", "run", "verify"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    for path, sha in SOURCES.items():
        check(digest(path) == sha, path)
    smoke()
    raw, results = {}, {}
    for domain in DOMAINS:
        rows, meta = replay(domain, args.smoke)
        if not args.smoke:
            raw[domain] = rows
            results[domain] = summarize(domain, rows, meta)
    if args.smoke:
        print("E178 three boundary cases and three dates per domain OK")
        return
    outcomes = [q["passed"] for item in results.values() for q in item["quarters"].values()]
    summary = {
        "domains": results,
        "passed": False if False in outcomes else None if None in outcomes else True,
        "seeds": SEEDS,
        "replicates": REPS,
        "discrepancies": 0,
    }
    artifacts = {"results/summary.json": encode(summary), "results/daily.json": encode(raw, compact=True)}
    status = HERE / "results/status.json"
    if args.run:
        artifacts["report/transfer.png"] = plot(results)
        for key, value in artifacts.items():
            path = HERE / key
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(value)
        sources = [
            Path(__file__).resolve(),
            HERE / "README.md",
            *[CODE / "fleetcal" / (x + ".py") for x in ("fleet", "panel", "period", "quality")],
        ]
        manifest = {
            "state": "complete",
            "versions": {
                "python": platform.python_version(),
                "numpy": np.__version__,
                "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
            },
            "hash_scope": "SHA-256, LF-normalized text. README covers pre-run protocol up to result heading.",
            "inputs": {p.relative_to(CODE).as_posix(): v for p, v in SOURCES.items()},
            "sources": {p.relative_to(CODE).as_posix(): digest(p) for p in sources},
            "artifacts": {k: digest(HERE / k) for k in artifacts},
        }
        status.write_bytes(encode(manifest))
    saved = load(status)
    check(saved["state"] == "complete", "status")
    for key in ("artifacts", "inputs", "sources"):
        for name, value in saved[key].items():
            check(value == digest((HERE if key == "artifacts" else CODE) / name), name)
    for key in ("results/summary.json", "results/daily.json"):
        check(artifacts[key] == (HERE / key).read_bytes().replace(b"\r\n", b"\n"), key)
    for name, result in results.items():
        print(
            name,
            [(q, x["max60"]["false"], x["max60"]["hit_days"], x["target_days"]) for q, x in result["quarters"].items()],
        )
    print("E178 verified, discrepancies 0, candidate passed:", summary["passed"])


if __name__ == "__main__":
    main()
