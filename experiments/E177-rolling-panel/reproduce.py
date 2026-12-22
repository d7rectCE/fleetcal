"""Replay four past-only calibration banks on the archived E78 demand losses."""

import argparse
import hashlib
import io
import json
import platform
import sys
import tomllib
from importlib.metadata import distribution, version
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(CODE))
from fleetcal.panel import PanelCalibration
from fleetcal.quality import LossPathPolicy

E78 = HERE.parent / "E78-bike-sharing-chronological/results"
E80 = HERE.parent / "E80-bike-context-transfer/results"
E176 = HERE.parent / "E176-native-panel-replay/results"
INPUTS = {
    E78 / "paths.npz": "83fec204518aaf48c350bd891341a147fc84fc67eb720813aaaf7e3459dfcdab",
    E78 / "summary.json": "45b55d2254138f8ccdf9519384f5a79d7cf01ed498ffd9b229c4529d0ecd5e15",
    E80 / "paths.npz": "9ddb387c4d687833ca5a9353a0ede73cc6e194a1f8824d9f32384f96d5a466ab",
    E80 / "summary.json": "776096cd092fd1d563eea5d300204a2ce481ac750f7ffb1cd7cbac5cc8612891",
    E176 / "bike.json": "02b69a19032cba045c97e146231289eaffb8ce805f4f8d39164bb9579aafc929",
}
NAMES = ("casual", "registered")
SCALE = np.array([2.0, 10.0])
MODES = ("fixed125", "fixed60", "rolling60", "rolling125")
SEEDS = (78001, 78002)
REPEATS = 4000


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode(obj, *, compact=False):
    options = {"separators": (",", ":")} if compact else {"indent": 2}
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False, **options) + "\n").encode()


def digest(path):
    raw = path.read_bytes()
    if path.suffix in {".json", ".py", ".md"}:
        raw = raw.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        raw = raw.split("\n## Результат".encode(), 1)[0].rstrip() + b"\n"
    return hashlib.sha256(raw).hexdigest()


def score_paths(loss, days):
    policy = LossPathPolicy(24, range(1, 25), minimum_targets=6)
    paths = np.full_like(loss, -np.inf)
    for day in days:
        for j in range(2):
            stream = (float(v) if np.isfinite(v) else None for v in loss[day, :, j])
            paths[day, :, j] = [v if v is not None else -np.inf for v in policy.scores(stream)]
        np.testing.assert_array_equal(np.isfinite(paths[day]), np.isfinite(loss[day]).cumsum(axis=0) >= 6)
    return paths


def first_ticks(active):
    return [int(np.argmax(col)) + 1 if col.any() else 0 for col in active.T]


def panel(bank, path):
    """Run the public monitor. Direct counts also identify blocked crossings."""
    cal = PanelCalibration(NAMES, bank, horizon=len(path), basis="empirical")
    monitor = cal.monitor()
    denominator = len(bank) + 1
    maxima = bank.max(axis=1)
    cutoff = sorted(maxima, reverse=True)[denominator // 20 - 1]
    check(cal.diagnostics()["threshold"] == cutoff, "common threshold")
    ranks = 1 + np.sum(maxima[:, None, None] >= path[None, :, :], axis=0)
    eligible = 20 * ranks <= denominator
    np.testing.assert_array_equal(eligible, path > cutoff)
    first = None
    for t, row in enumerate(path, 1):
        chosen = ()
        if first is None and eligible[t - 1].any():
            j = int(np.argmax(row))
            chosen = (NAMES[j],)
            first = {
                "address": NAMES[j],
                "tick": t,
                "score": float(row[j]),
                "fleet_tail_at_tick": int(ranks[t - 1, j]) / denominator,
            }
        actual = monitor.observe([float(v) if np.isfinite(v) else None for v in row])
        check(actual == chosen, (t, chosen, actual))
    result = monitor.result()
    check(result["closed"] and result["proposals"] == ([first] if first else []), result)
    check(result["fleet"]["rank"] == ranks.min() and result["fleet"]["denominator"] == denominator, result)
    check(result["fleet"]["p_value"] is None, "empirical only")
    return {
        "m": len(bank),
        "threshold": float(cutoff),
        "rank": int(ranks.min()),
        "first": first,
        "crossings": first_ticks(eligible),
    }


def local(bank, path):
    """Independent E80 check on unscaled scores with two quotas of 0.025."""
    d = len(bank) + 1
    ranks = 1 + np.sum(bank[:, None, :] >= path[None, :, :], axis=0)
    threshold = np.sort(bank, axis=0)[-(d // 40)]
    np.testing.assert_array_equal(40 * ranks <= d, path > threshold)
    return {"ticks": first_ticks(40 * ranks <= d), "thresholds": threshold.tolist()}


def smoke():
    for m in (60, 125):
        bank = np.tile([7.0, 8.0], (m, 1))
        empty = panel(bank, np.full((2, 2), -np.inf))
        check(empty["rank"] == m + 1 and empty["first"] is None, "empty")
        ties = panel(bank, np.array([[8, 8], [9, 9], [9, 20]]))
        check(ties["first"]["address"] == "casual" and ties["first"]["tick"] == 2, "ties")
        late = panel(bank, np.array([[7, 9], [10, 7]]))
        check(late["first"]["address"] == "registered" and late["crossings"] == [2, 1], "cap")


def clustered(workdays, false_counts):
    """E80 clusters start on 2011-01-01, which is exactly index zero here."""
    weeks, ids, n = np.unique(workdays // 7, return_inverse=True, return_counts=True)
    check(len(weeks) >= 4, "insufficient weeks")
    v = np.bincount(ids, weights=false_counts)
    intervals = {}
    for seed in SEEDS:
        samples = np.random.default_rng(seed).integers(len(n), size=(REPEATS, len(n)))
        rates = v[samples].sum(axis=1) / n[samples].sum(axis=1)
        intervals[str(seed)] = np.quantile(rates, [0.025, 0.975]).tolist()
    return intervals


def metrics(days, mode, base=None):
    covered = np.array([d["covered"] for d in days])
    roles = np.array([d["role"] for d in days])
    work = (roles == "workday") & covered
    targets = np.array([d["targets"] for d in days])
    if mode == "local60":
        issued = np.array([d[mode]["ticks"] for d in days]) > 0
        crossed = issued
    else:
        winners = [d[mode]["first"] for d in days]
        issued = np.array([[p is not None and p["address"] == name for name in NAMES] for p in winners])
        crossed = np.array([d[mode]["crossings"] for d in days]) > 0
    check(not (issued & ~crossed).any(), "unqualified proposal")
    false = issued[work]
    hit = (issued & targets).any(axis=1)
    target_days = targets.any(axis=1)
    n = int(work.sum())
    counts = {
        "false": false.sum(axis=0).tolist(),
        "rate": float(false.sum() / n),
        "interval": clustered(np.array([d["index"] for d in days])[work], false.sum(axis=1)),
        "hits": (issued & targets).sum(axis=0).tolist(),
        "blocked": (~issued & crossed & targets).sum(axis=0).tolist(),
        "below": (~crossed & targets).sum(axis=0).tolist(),
        "hit_days": int(hit.sum()),
        "all_hit_days": int((target_days & (issued | ~targets).all(axis=1)).sum()),
        "holiday_alerts": issued[covered & (roles == "holiday")].sum(axis=0).tolist(),
        "uncovered_alerts": issued[~covered].sum(axis=0).tolist(),
    }
    check(np.array_equal(np.sum([counts[k] for k in ("hits", "blocked", "below")], axis=0), targets.sum(axis=0)), mode)
    events = {"false_days": false.any(axis=1), "correct_days": hit}
    if mode != "local60":
        counts["meets_limits"] = bool(20 * false.sum() <= n and 5 * hit.sum() >= 3 * target_days.sum())
        counts["vs_fixed125"] = {}
        for kind, now in events.items():
            before = now if base is None else base[kind]
            counts["vs_fixed125"][kind] = {"added": int((now & ~before).sum()), "lost": int((before & ~now).sum())}
    return counts, events


def quarter(days, archive):
    roles = {}
    for name in ("workday", "weekend", "holiday"):
        subset = [d for d in days if d["role"] == name]
        roles[name] = [len(subset), sum(d["covered"] for d in subset)]
    target = np.array([d["targets"] for d in days])
    result = {
        "roles": roles,
        "targets": target.sum(axis=0).tolist(),
        "dual": int(target.all(axis=1).sum()),
        "target_days": int(target.any(axis=1).sum()),
    }
    base = None
    for mode in MODES:
        result[mode], events = metrics(days, mode, base)
        if mode == "fixed125":
            base = events
    control, _ = metrics(days, "local60")
    check(roles["workday"][1] == archive["normal_common"], "E80 coverage")
    check(result["targets"] == archive["targets"] and control["hits"] == archive["hits"], "E80 targets and hits")
    check(control["false"] == archive["common_false"], "E80 false")
    check(list(control["interval"].values()) == archive["interval"], "E80 intervals")
    result["local60"] = control
    return result


def replay(small):
    with np.load(E78 / "paths.npz", allow_pickle=False) as data:
        dates, initial, test, roles, losses = (data[key] for key in ("dates", "bank", "test", "roles", "losses"))
    dates = dates.astype("datetime64[D]")
    np.testing.assert_array_equal(dates, np.arange("2011-01-01", "2013-01-01", dtype="datetime64[D]"))
    np.testing.assert_array_equal(test, np.flatnonzero(dates >= np.datetime64("2012-07-01")))
    valid = np.isfinite(losses).all(axis=2)
    np.testing.assert_array_equal(valid, np.isfinite(losses).any(axis=2))
    count = valid.sum(axis=1)
    eligible = (dates >= np.datetime64("2012-01-01")) & (roles == "workday") & (count >= 18)
    np.testing.assert_array_equal(initial, np.flatnonzero(eligible & (dates < np.datetime64("2012-07-01"))))
    check(len(initial) == 125 and len(test) == 184, "archive length")
    tested = test[:3] if small else test
    raw = score_paths(losses, np.r_[initial, tested])
    scaled = raw / SCALE
    maxima = scaled.max(axis=1)
    days = []
    past = initial.tolist()
    for day in tested:
        banks = (initial, initial[-60:], past[-60:], past[-125:])
        item = {
            "date": str(dates[day]),
            "index": int(day),
            "quarter": "3" if dates[day] < np.datetime64("2012-10-01") else "4",
        }
        for mode, bank, size in zip(MODES, banks, (125, 60, 60, 125), strict=True):
            check(len(bank) == size and np.all(np.diff(bank) > 0) and bank[-1] < day and eligible[bank].all(), mode)
            if mode.startswith("rolling"):
                np.testing.assert_array_equal(bank, np.flatnonzero(eligible[:day])[-size:])
            item[mode] = panel(maxima[bank], scaled[day])
            item[mode]["indices"] = np.asarray(bank).tolist()
        item["local60"] = local(raw[past[-60:]].max(axis=1), raw[day])
        days.append(item)
        if eligible[day]:
            past.append(int(day))

    # Attach eligibility and target labels for scoring only after all emissions.
    means = np.divide(
        np.nansum(losses, axis=1), count[:, None], out=np.full((len(count), 2), np.nan), where=count[:, None] > 0
    )
    median = np.median(means[initial], axis=0)
    limits = np.maximum(1.5 * median, median + SCALE)
    np.testing.assert_array_equal(limits, read(E78 / "summary.json")["target"])
    archived = read(E176 / "bike.json")["late"]["panel-125"]
    check(len(archived) == len(test), "E176 dates")
    with np.load(E80 / "paths.npz", allow_pickle=False) as data:
        np.testing.assert_array_equal(data["dates"].astype("datetime64[D]"), dates)
        np.testing.assert_array_equal(data["test"], test)
        bank_ids, levels, alarms = (data[k][1] for k in ("reference_indices", "thresholds", "alarms"))
    for i, (day, item) in enumerate(zip(tested, days, strict=True)):
        covered = bool(count[day] >= 18)
        weekend = covered and roles[day] == "weekend"
        item.update(
            covered=covered,
            role=str(roles[day]),
            targets=(means[day] >= limits).tolist() if weekend else [False, False],
        )
        for k in ("date", "quarter", "covered", "role", "targets"):
            check(item[k] == archived[i][k], ("E176", k, item["date"]))
        for k in ("m", "threshold", "first", "rank"):
            check(item["fixed125"][k] == archived[i][k], ("E176", k, item["date"]))
        np.testing.assert_array_equal(item["rolling60"]["indices"], bank_ids[i][bank_ids[i] >= 0])
        np.testing.assert_array_equal(item["local60"]["thresholds"], levels[day])
        np.testing.assert_array_equal(item["local60"]["ticks"], alarms[day])
    if small:
        return days, None
    old = read(E80 / "summary.json")["quarters"]
    quarters = {q: quarter([d for d in days if d["quarter"] == q], old[q]["recent60"]) for q in ("3", "4")}
    summary = {
        "addresses": NAMES,
        "scales": SCALE.tolist(),
        "target_limits": limits.tolist(),
        "weeks_from": str(dates[0]),
        "seeds": SEEDS,
        "repeats": REPEATS,
        "dates": len(days),
        "panels": len(days) * len(MODES),
        "ticks": len(days) * len(MODES) * 24,
        "quarters": quarters,
        "primary": "rolling60",
        "passed": all(q["rolling60"]["meets_limits"] for q in quarters.values()),
        "discrepancies": 0,
    }
    return days, summary


def plot(quarters):
    """Draw a two-panel dot chart in memory, without creating a font cache."""
    fonts = distribution("matplotlib").locate_file("matplotlib/mpl-data/fonts/ttf")
    regular, bold = [fonts / f"DejaVuSans{suffix}.ttf" for suffix in ("", "-Bold")]
    image = Image.new("RGB", (1600, 670), "white")
    draw = ImageDraw.Draw(image)
    ink, quiet, accent = "#182F42", "#4D6373", "#9E3C15"

    def label(x, y, text, size=24, color=ink, strong=False, anchor="lm"):
        font = ImageFont.truetype(str(bold if strong else regular), size)
        draw.text((x, y), text, fill=color, font=font, anchor=anchor)

    headings = ("Ложных адресов за рабочие сутки", "Доля целевых дней с верным адресом")
    label(35, 44, "Опора", 27, strong=True)
    label(360, 44, headings[0], 26, strong=True)
    label(962, 44, headings[1], 26, strong=True)
    rates = [row[mode]["rate"] for row in quarters.values() for mode in MODES]
    top = max(0.10, float(np.ceil(max(rates) * 20) / 20))
    for j, (q, title) in enumerate((("3", "III квартал"), ("4", "IV квартал"))):
        y = 110 + 270 * j
        data = quarters[q]
        draw.rectangle((20, y - 25, 1580, y + 23), fill="#E9F0F6")
        label(35, y, title, 23, strong=True)
        for x, maximum, limit, text in ((362, top, 0.05, "0,05"), (962, 1, 0.6, "60%")):
            cut = x + int(400 * limit / maximum)
            label(cut, y, text, 22, quiet, anchor="mm")
            for k in range(y + 26, y + 230, 12):
                draw.line((cut, k, cut, k + 6), fill=quiet, width=2)
        for i, (mode, name) in enumerate(
            zip(MODES, ("Фиксированные 125", "Фиксированные 60", "Подвижные 60", "Подвижные 125"), strict=True)
        ):
            row = data[mode]
            pos = y + 51 + 50 * i
            primary = mode == "rolling60"
            color = "#006D6A" if primary else ink
            label(35, pos, name, 23, color, primary)
            for x, maximum, value, limit, text in (
                (362, top, row["rate"], 0.05, f"{row['rate']:.5f}".replace(".", ",")),
                (962, 1, row["hit_days"] / data["target_days"], 0.6, f"{row['hit_days']}/{data['target_days']}"),
            ):
                failed = value > limit if x == 362 else value < limit
                dot = accent if failed else color
                point = x + int(400 * value / maximum)
                draw.line((x, pos, x + 400, pos), fill="#C7D3D9", width=2)
                draw.ellipse((point - 9, pos - 9, point + 9, pos + 9), fill=dot)
                label(x + 428, pos, text, 23, dot, primary)
    label(35, 630, "Пунктир — заданная граница. Оранжевый цвет отмечает невыполненное условие.", 22, quiet)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for arg in ("smoke", "run", "verify"):
        group.add_argument("--" + arg, action="store_true")
    args = parser.parse_args()
    for path, expected in INPUTS.items():
        check(digest(path) == expected, f"input changed: {path}")
    smoke()
    days, summary = replay(args.smoke)
    if args.smoke:
        print("E177 smoke passed: 3 dates, 4 banks, empty/ties/cap")
        return
    artifacts = {
        "results/daily.json": encode(days, compact=True),
        "results/summary.json": encode(summary),
        "report/banks.png": plot(summary["quarters"]),
    }
    package = CODE / "fleetcal"
    sources = [
        HERE / "README.md",
        Path(__file__).resolve(),
        *(package / f"{name}.py" for name in ("panel", "fleet", "quality", "period")),
    ]
    versions = {name: version(name) for name in ("numpy", "matplotlib", "Pillow")}
    versions["python"] = platform.python_version()
    versions["fleetcal"] = tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    artifacts["results/status.json"] = encode(
        {
            "state": "complete",
            "versions": versions,
            "inputs": {p.relative_to(CODE).as_posix(): v for p, v in INPUTS.items()},
            "sources": {p.relative_to(CODE).as_posix(): digest(p) for p in sources},
            "hash_scope": "SHA-256, LF-normalized text. README covers pre-run protocol up to the result section.",
            "artifacts": {name: hashlib.sha256(raw).hexdigest() for name, raw in artifacts.items()},
        }
    )
    for name, expected in artifacts.items():
        path = HERE / name
        check(path.resolve().is_relative_to(HERE), f"unexpected destination: {path}")
        if args.run:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(expected)
        check(digest(path) == hashlib.sha256(expected).hexdigest(), f"replay mismatch: {path}")
    for q, table in summary["quarters"].items():
        for mode in (*MODES, "local60"):
            print(q, mode, {k: table[mode][k] for k in ("false", "hits", "blocked", "hit_days", "all_hit_days")})
    print("E177 verified; discrepancies: 0; rolling60 passed:", summary["passed"])


if __name__ == "__main__":
    main()
