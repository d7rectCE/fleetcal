"""Reproduce E172 with no changes to the earlier experiments or package."""

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import time

import matplotlib
import numba as nb
import numpy as np
import paired as p
import river
from scipy.stats import beta

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAW = p.HERE / "results"
REPORT = p.HERE / "report"
ARCHIVE = p.HERE.parent / "E170-monitor-transfer/results"
SITES = ("Kelmarsh", "Penmanshiel", "Bike")
FAMILY = 56


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True) + "\n").encode()


def publish(path, content):
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Different content on reproduction: {path.name}")
    else:
        tmp = path.with_suffix(".tmp.npz")
        tmp.write_bytes(content)
        tmp.replace(path)


def save_npz(path, **values):
    stream = io.BytesIO()
    np.savez_compressed(stream, **values)
    publish(path, stream.getvalue())


def table(name, rows):
    output = io.StringIO()
    w = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    publish(REPORT / name, output.getvalue().encode())


def bounds(values, *, contrast=False):
    n = len(values)
    if contrast:
        if not np.all((-4 <= values) & (values <= 11)):
            raise ValueError("Invalid paired support")
        log = math.log(4 * FAMILY / 0.05)
        radius = math.sqrt(2 * values.var(ddof=1) * log / n) + 7 * 15 * log / (3 * (n - 1))
        return max(-4, values.mean() - radius), min(11, values.mean() + radius)
    if not np.all((0 <= values) & (values <= 1)):
        raise ValueError("Invalid support")
    radius = math.sqrt(math.log(2 * FAMILY / 0.05) / (2 * n))
    return max(0, values.mean() - radius), min(1, values.mean() + radius)


def criterion(row, measure, values):
    lo, hi = bounds(values, contrast=measure == "half_difference")
    if measure == "peak":
        passed, failed = hi <= 0.05, lo > 0.05
    elif measure == "half_difference":
        passed, failed = lo > 0, hi <= 0
    else:
        passed, failed = lo >= 0.80, hi < 0.80
    result = "pass" if passed else "fail" if failed else "open"
    return dict(row, metric=measure, estimate=values.mean(), lo=lo, hi=hi, result=result)


def summarize(values, seed, k, case):
    assert values.shape == (p.e.N, 2, len(p.FIELDS)) and np.isfinite(values).all()
    rows, tests, duplicates = [], [], []
    d = 192 if case == "strong" else 576
    info = {"seed": seed, "k": k, "case": case, "n": len(values)}
    for i, method in enumerate(p.MODES):
        key = dict(zip(p.FIELDS, values[:, i].T, strict=True))
        assert np.all(key["v"] <= key["r"]) and np.all(key["peak"] >= key["fdp"])
        np.testing.assert_array_equal(
            key["r"], key["h640"] + key["duplicates"] + key["outside"] + key["v"] - key["bad_outside"]
        )
        n = int(key["target"][0])
        assert np.all(key["target"] == n)
        head = dict(info, method=method)
        tests.append(criterion(head, "peak", key["peak"]))
        row = dict(head, deadline=d, targets=n)
        for field in ("r", "v", "fdp", "peak", "outside", "unaffected", "duplicates", "raw", "mean", "suppressed"):
            row[field] = key[field].mean()
        row["cp_lo"] = row["cp_hi"] = None
        if not n:
            np.testing.assert_array_equal(key["v"], key["r"])
            np.testing.assert_array_equal(key["peak"], key["r"] > 0)
            a = int(key["peak"].sum())
            row["cp_lo"] = beta.ppf(0.025, a, len(values) - a + 1) if a else 0
            row["cp_hi"] = beta.isf(0.025, a + 1, len(values) - a) if a < len(values) else 1
        else:
            assert np.all(key["duplicates"] <= n * (4 if i else 22))
            duplicates.append(key["duplicates"] / n)
            if i:
                tests.append(criterion(head, f"late{d}", key[f"late{d}"] / (n / 3)))
        for metric in (
            "duplicates",
            "h24",
            "h192",
            "h576",
            "h640",
            "raw576",
            "mean576",
            "fresh_first",
            "fresh_any",
            "fresh_first_native",
            f"wait{d}",
        ):
            name = "capped_delay" if metric.startswith("wait") else "per_target" if metric == "duplicates" else metric
            row[name] = key[metric].mean() / n if n else None
        for metric in ("one576", "two576", "late192", "late576", "late_fresh_first", "late_fresh_any"):
            row[metric] = key[metric].mean() / (n / 3) if n else None
        assert np.all(key["fresh_first_native"] <= key["fresh_first"])
        assert np.all(key["fresh_first"] <= key["fresh_any"]) and np.all(key["fresh_any"] <= key[f"h{d}"])
        rows.append(row)
    if duplicates:
        tests.append(criterion(dict(info, method="paired"), "half_difference", 0.5 * duplicates[0] - duplicates[1]))
    return rows, tests


def trial(seed, k, index, verify, replay):
    case = p.e.CASES[index]
    path = RAW / f"{seed}-{k}-{case}.npz"
    if replay and not path.exists():
        raise FileNotFoundError(path)
    ref = None if replay else p.check(seed, k, index)
    if verify or not path.exists():
        parts = [p.many(p.e.noise(seed, k, index, b, p.BLOCK), index) for b in range(p.e.N // p.BLOCK)]
        save_npz(path, values=np.concatenate(parts))
    with np.load(path, allow_pickle=False) as archive:
        values = archive["values"]
    if ref is not None:
        np.testing.assert_array_equal(ref, values[0])
    return summarize(values, seed, k, case), int(values[0, :, 0].sum())


def archive_summary(site, case, bits, ordinary, filtered, suppressed):
    row = {"site": site, "case": case, "n_bits": len(bits), "suppressed": int(suppressed)}
    changed = {"A": 0, "B": 1, "C": bits.shape[1]}[case]
    starts = np.arange(len(bits) // 1536) * 1536 + 513
    targets = len(starts) * changed
    row["targets"] = targets
    prior = None
    for mode, events in zip(p.MODES, (ordinary, filtered), strict=True):
        delays, fresh, repeats, inside = [], [], 0, 0
        for start in starts:
            for a in range(changed):
                group = events[(events[:, 1] == a) & (events[:, 0] >= start) & (events[:, 0] < start + 640)]
                ds = group[:, 0] - start + 1
                ds_new = ds[group[:, 2] >= start]
                delays.append(int(ds.min(initial=641)))
                fresh.append(int(ds_new.min(initial=641)))
                repeats += max(0, len(group) - 1)
                inside += len(group)
        row[f"{mode}_r"] = len(events)
        row[f"{mode}_outside"] = len(events) - inside
        row[f"{mode}_duplicates"] = repeats
        for d in (192, 576):
            now = np.asarray(delays) <= d
            row[f"{mode}_by{d}"] = int(now.sum())
            row[f"{mode}_fresh{d}"] = int((np.asarray(fresh) <= d).sum())
            if prior is not None:
                before = np.asarray(prior) <= d
                row[f"added{d}"] = int((now & ~before).sum())
                row[f"lost{d}"] = int((before & ~now).sum())
        prior = delays
    return row


def transfer(verify, replay):
    previous = json.loads((ARCHIVE / "status.json").read_bytes())
    assert previous["state"] == "complete"
    results = []
    for site in SITES:
        for case in "ABC":
            path = ARCHIVE / f"{site}_{case}.npz"
            if sha(path) != previous["outputs"][f"results/{path.name}"]:
                raise ValueError(f"Changed archive: {path}")
            with np.load(path, allow_pickle=False) as source:
                y, flags, old = source["bits"], source["PH"], source["PH_stepup"]
            original = np.column_stack([old[k] for k in ("time", "address", "flag_time")])
            saved = RAW / f"{site}-{case}.npz"
            if replay and not saved.exists():
                raise FileNotFoundError(saved)
            if verify or not saved.exists():
                unfiltered, _ = p.direct(y, flags, False)
                np.testing.assert_array_equal(original, unfiltered)
                events, suppressed = p.direct(y, flags, True)
                fast, count = p.gated(y, flags)
                np.testing.assert_array_equal(events, p.canonical(fast))
                assert suppressed == count
                save_npz(saved, stepup=unfiltered, gated=events, suppressed=suppressed)
            with np.load(saved, allow_pickle=False) as data:
                np.testing.assert_array_equal(original, data["stepup"])
                results.append(archive_summary(site, case, y, original, data["gated"], data["suppressed"].item()))
    return results


def chart(rows):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7))
    groups = [(case, k) for case in p.e.CASES[1:] for k in p.e.SIZES]
    for i, mode in enumerate(p.MODES):
        selected = [[r for r in rows if (r["case"], r["k"], r["method"]) == (case, k, mode)] for case, k in groups]
        for j, ax in enumerate(axes):
            values = [
                np.mean([r["per_target" if j == 0 else f"late{r['deadline']}"] for r in pair]) for pair in selected
            ]
            x = np.arange(len(groups)) + (i - 0.5) * 0.37
            ax.barh(
                x,
                values,
                height=0.32,
                color=("#617690", "#097966")[i],
                label=("Без фильтра", "После восстановления")[i],
            )
            for pos, v in zip(x, values, strict=True):
                ax.text(v + 0.012, pos, f"{v:.3f}" if j == 0 else f"{100 * v:.1f}%", va="center", fontsize=9)
    axes[0].set_yticks(range(6), [f"{c} · {k}" for c, k in groups])
    axes[1].set_yticks([])
    axes[0].set_xlim(0, 1.56)
    axes[1].set_xlim(0, 1.22)
    axes[1].axvline(0.8, color="#bd712c", ls="--", lw=1.2)
    axes[1].set_xticks([0, 0.4, 0.8, 1], ["0%", "40%", "80%", "100%"])
    for ax, title in zip(axes, ("Повторы на одну цель", "В срок в третьем эпизоде"), strict=True):
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.set_title(title, weight="bold")
        ax.tick_params(length=0)
        ax.grid(axis="x", alpha=0.12)
        ax.set_axisbelow(True)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", frameon=False, ncol=2)
    fig.subplots_adjust(left=0.14, bottom=0.18, right=0.985, wspace=0.10)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160)
    plt.close(fig)
    publish(REPORT / "tradeoff.png", buf.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for name in ("smoke", "verify", "replay"):
        group.add_argument(f"--{name}", action="store_true")
    args = parser.parse_args()
    nb.set_num_threads(min(6, nb.config.NUMBA_NUM_THREADS))
    start = time.monotonic()
    if not args.replay:
        p.smoke()
    if args.smoke:
        return
    RAW.mkdir(exist_ok=True)
    REPORT.mkdir(exist_ok=True)
    paths = [p.HERE / name for name in ("gate.py", "paired.py", "reproduce.py")]
    paths += [
        p.ROOT / "fleetcal/confirmation.py",
        p.HERE.parent / "E169-repeat-supfdr/engine.py",
        p.HERE.parent / "E165-stream-pvalue/stream.py",
        ARCHIVE / "status.json",
    ]
    settings = {
        "inputs": {path.relative_to(p.ROOT).as_posix(): sha(path) for path in paths},
        "versions": [platform.python_version(), np.__version__, nb.__version__, river.__version__],
        "fields": p.FIELDS,
        "modes": p.MODES,
        "n": p.e.N,
        "block_size": p.BLOCK,
        "seeds": p.SEEDS,
    }
    settings_file = RAW / "settings.json"
    statusfile = RAW / "status.json"
    if args.replay and not statusfile.exists():
        raise ValueError("Replay requires complete results")
    if statusfile.exists():
        existing = json.loads(statusfile.read_bytes())
        for key, digest in existing["artifacts"].items():
            if sha(p.HERE / key) != digest:
                raise ValueError(f"Hash mismatch: {key}")
    publish(settings_file, encode(settings))
    rows, tests = [], []
    checked = 0
    for seed in p.SEEDS:
        for k in p.e.SIZES:
            for index, case in enumerate(p.e.CASES):
                (summary, criteria), events = trial(seed, k, index, args.verify, args.replay)
                rows.extend(summary)
                tests.extend(criteria)
                checked += events
                print(seed, k, case, round(time.monotonic() - start, 1), flush=True)
    assert len(tests) == FAMILY
    archive = transfer(args.verify, args.replay)
    table("primary.csv", tests)
    table("summary.csv", rows)
    table("archive.csv", archive)
    chart(rows)
    files = [settings_file, *sorted(RAW.glob("*.npz")), *sorted(REPORT.glob("*.csv")), REPORT / "tradeoff.png"]
    artifacts = {path.relative_to(p.HERE).as_posix(): sha(path) for path in files}
    publish(
        statusfile,
        encode({"state": "complete", "matched_events": checked, "matched_panels": 16, "artifacts": artifacts}),
    )
    print(
        "Verified",
        len(files),
        "files and",
        checked,
        "stream events. Passed",
        sum(r["result"] == "pass" for r in tests),
        "of",
        FAMILY,
    )


if __name__ == "__main__":
    main()
