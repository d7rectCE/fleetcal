"""E171. Calendar-dependent scale for forecast bands, with fixed PH confirmation."""

import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
from river import drift

from fleetcal import FleetConfirmation

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E170-monitor-transfer" / "results"
SRC = HERE.parent / "E78-bike-sharing-chronological"
sys.path.insert(0, str(SRC))
import replay as bike

HISTORY = 256
RANK = 231
STEP = 1536
LENGTH = 640
DEADLINE = 576
STARTS = (513, 129, 897)


def scale_profile(deviations, groups):
    scale = np.empty((48, 2))
    counts = np.empty((48, 2), int)
    for i in range(48):
        part = deviations[groups == i]
        counts[i] = np.isfinite(part).sum(axis=0)
        if counts[i].min() < 20:
            raise ValueError(f"Too few observations in calendar cell {i}")
        scale[i] = np.maximum(1, np.nanmedian(part, axis=0))
    return scale, counts


def radius(x, scale):
    assert x.shape == scale.shape and np.all(scale >= 1) and np.isfinite(x).all()
    windows = np.lib.stride_tricks.sliding_window_view((x / scale)[:-1], HISTORY, axis=0)
    quantile = np.partition(windows, RANK - 1, axis=-1)[..., RANK - 1]
    return quantile * scale[HISTORY:]


def smoke():
    groups = np.arange(48).repeat(20)
    profile, count = scale_profile(np.column_stack((groups, groups * 2)), groups)
    assert np.all(count == 20) and profile.min() == 1
    np.testing.assert_array_equal(profile[36], [36, 72])
    for case in range(3):
        x = np.column_stack([np.arange(600), np.arange(600)[::-1]]).astype(float)
        s = np.ones_like(x)
        if case == 1:
            s *= 3
        if case == 2:
            s[::3] *= 7
        r = radius(x, s)
        for t in (256, 301, 599):
            direct = np.sort((x / s)[t - 256 : t], axis=0)[230] * s[t]
            np.testing.assert_allclose(r[t - 256], direct, rtol=1e-14)
            pert = x.copy()
            pert[t:] += 100
            np.testing.assert_array_equal(radius(pert, s)[: t - 255], r[: t - 255])
    print("Three scale/causality checks OK", flush=True)


def inputs():
    clock, calendar, target, weather = bike.load()
    work = calendar.workingday.eq(1).to_numpy()
    forecasts, train = bike.forecast(clock, target, weather, work)
    assert np.all(clock.year[train] == 2011)
    errors = np.abs(target - forecasts).reshape(-1, 2)
    groups = (np.arange(24) + 24 * work[:, None]).ravel()
    years = np.repeat(clock.year.to_numpy(), 24)
    test = (years == 2012) & np.isfinite(errors).all(axis=1)
    profile, count = scale_profile(errors[years == 2011], groups[years == 2011])
    dates = (clock.to_numpy(dtype="datetime64[h]")[:, None] + np.arange(24)).ravel()[test]
    np.testing.assert_array_equal(dates[HISTORY:], np.load(OLD / "Bike_times.npz")["times"])
    return errors[test], profile[groups[test]], profile, count


def path(bits):
    flags = np.zeros_like(bits)
    for a in range(2):
        ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
        for t, x in enumerate(bits[:, a]):
            ph.update(int(x))
            flags[t, a] = ph.drift_detected
    mean = np.zeros_like(bits)
    mean[63:] = np.lib.stride_tricks.sliding_window_view(bits, 64, axis=0).sum(axis=-1) >= 20
    monitor = FleetConfirmation(2, mode="stepup", alternatives=(0.25,))
    issued = np.zeros_like(bits, dtype=np.int32)
    for loss, fl in zip(bits.tolist(), flags.tolist(), strict=True):
        batch = monitor.update(loss, fl)
        for row in batch.rows:
            if row.alert:
                issued[row.time - 1, row.address] = row.flag_time
    return {"bits": bits, "PH": flags, "mean": mean, "issued": issued}


def compare(case, data):
    name = f"Bike_{case}.npz"
    manifest = json.loads((OLD / "status.json").read_bytes())
    assert digest(OLD / name) == manifest["outputs"]["results/" + name]
    with np.load(OLD / name) as old:
        for key in ("bits", "mean", "PH"):
            np.testing.assert_array_equal(data[key], old[key])
        ledger = np.zeros_like(data["issued"])
        for row in old["PH_stepup"]:
            ledger[row["time"] - 1, row["address"]] = row["flag_time"]
        np.testing.assert_array_equal(data["issued"], ledger)


def first(signal):
    ids = np.flatnonzero(signal)
    return int(ids[0]) + 1 if len(ids) else 0


def describe(signal, base, s, a):
    e = s + DEADLINE
    decisions = signal["issued"][s:e, a]
    return {
        "hit": first(decisions),
        "fresh": first(decisions > s),
        "base": first(base["issued"][s:e, a]),
        "raw": first(signal["PH"][s:e, a]),
        "mean": first(signal["mean"][s:e, a]),
        "fraction": signal["bits"][s:e, a].mean(),
        "count": np.count_nonzero(signal["issued"][s : s + LENGTH, a]),
    }


def record(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def save(file, content):
    if file.exists():
        if file.read_bytes() != content:
            raise RuntimeError(f"Nonidentical replay {file.name}")
    else:
        with file.open("xb") as f:
            f.write(content)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plot(rows):
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4))
    xs = np.arange(3)
    for ax, case in zip(axes, "BC", strict=True):
        for i, (name, label, color) in enumerate(
            [("raw", "Общий радиус", "#8a9eb0"), ("calendar", "Календарный масштаб", "#037766")]
        ):
            group = [r for r in rows if r["case"] == case and r["method"] == name]
            values = [100 * r["hit"] / r["targets"] for r in group]
            bars = ax.bar(xs + 0.34 * (i - 0.5), values, width=0.33, label=label, color=color)
            ax.bar_label(bars, labels=[f"{r['hit']}/{r['targets']}" for r in group], padding=4, fontsize=9)
        ax.axhline(80, c="#96551e", lw=1, ls="--")
        ax.set(ylim=(0, 114), xticks=xs, xticklabels=["513", "129", "897"], xlabel="Начало внутри блока")
        ax.set_title("Один адрес" if case == "B" else "Оба адреса", loc="left", weight="bold")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Подтверждения к 576, %")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.subplots_adjust(bottom=0.26, top=0.8)
    fig.suptitle("Прокат велосипедов   /   исходное и сдвинутые вмешательства", fontsize=14, weight="bold")
    fig.savefig(HERE / "report" / "transfer.png", dpi=145)
    plt.close(fig)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    smoke()
    if parser.parse_args().smoke:
        return
    results = HERE / "results"
    report = HERE / "report"
    for folder in (results, report):
        folder.mkdir(exist_ok=True)
    x, scale, profile, counts = inputs()
    errors = x[HISTORY:]
    n = len(errors)
    detail = []
    summary = []
    widths = []
    payload = {"profile": profile, "counts": counts, "errors": errors}
    for method, s in [("raw", np.ones_like(x)), ("calendar", scale)]:
        band = radius(x, s)
        payload[method + "_band"] = band
        base = path((errors > band).astype(np.uint8))
        if method == "raw":
            compare("A", base)
        payload.update({f"{method}_A_{k}": v for k, v in base.items()})
        for a, label in enumerate(bike.NAMES):
            widths.append(
                {
                    "method": method,
                    "address": label,
                    "n": n,
                    "mean_width": 2 * band[:, a].mean(),
                    "coverage": 1 - base["bits"][:, a].mean(),
                    "alarms": np.count_nonzero(base["issued"][:, a]),
                    "raw": base["PH"][:, a].sum(),
                    "mean": base["mean"][:, a].sum(),
                }
            )
        for start in STARTS:
            starts = [i * STEP + start - 1 for i in range(n // STEP)]
            assert len(starts) == 5
            for case, m in [("B", 1), ("C", 2)]:
                bits = base["bits"].copy()
                for b in starts:
                    w = slice(b, b + LENGTH)
                    bits[w, :m] = errors[w, :m] > 0.5 * band[w, :m]
                data = path(bits)
                if method == "raw" and start == 513:
                    compare(case, data)
                payload.update({f"{method}_{case}_{start}_{k}": v for k, v in data.items()})
                ids = {"method": method, "start": start, "case": case}
                group = [
                    dict(**ids, episode=i + 1, address=bike.NAMES[a], **describe(data, base, b, a))
                    for i, b in enumerate(starts)
                    for a in range(m)
                ]
                detail.extend(group)
                summary.append(
                    dict(
                        **ids,
                        targets=len(group),
                        hit192=sum(0 < r["hit"] <= 192 for r in group),
                        **{key: sum(r[key] > 0 for r in group) for key in ("hit", "fresh", "base", "raw", "mean")},
                        gain=sum(r["hit"] > 0 and not r["base"] for r in group),
                        lost=sum(r["base"] > 0 and not r["hit"] for r in group),
                        wait=np.mean([r["hit"] or DEADLINE for r in group]),
                        alarmsA=np.count_nonzero(base["issued"]),
                        alarms=np.count_nonzero(data["issued"]),
                        repeats=sum(max(0, r["count"] - 1) for r in group),
                    )
                )
    buf = io.BytesIO()
    np.savez_compressed(buf, **payload)
    save(results / "paths.npz", buf.getvalue())
    for name, rows in [("summary", summary), ("episodes", detail), ("width", widths)]:
        save(report / f"{name}.csv", record(rows))
    plot(summary)
    main = next(r for r in summary if r["method"] == "calendar" and r["case"] == "B" and r["start"] == 513)
    status = {
        "state": "complete",
        "source": bike.SHA,
        "min_cell": int(counts.min()),
        "primary": bool(main["hit"] >= 4 and main["gain"] > main["lost"] and main["alarmsA"] <= 2),
        "hashes": {
            str(p.relative_to(HERE)): digest(p)
            for p in (
                results / "paths.npz",
                *sorted(report.glob("*.csv")),
                report / "transfer.png",
                Path(__file__).resolve(),
            )
        },
        "monitor": digest(HERE.parents[1] / "fleetcal/confirmation.py"),
        "forecast": digest(SRC / "replay.py"),
    }
    save(results / "status.json", json.dumps(status, indent=2).encode())
    print(main, status["primary"])


if __name__ == "__main__":
    run()
