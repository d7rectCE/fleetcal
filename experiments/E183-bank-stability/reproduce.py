"""Audit all contiguous 60-of-125 banks and a dated, label-assisted replay."""

import argparse
import hashlib
import io
import json
import platform
from collections import deque
from importlib.metadata import version
from pathlib import Path

import numpy as np
from scipy.stats import hypergeom

HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / "E181-pump-direction/results/records.json"
SHA = "1c2c6422db2332e7ace230a87ba54cf50578627b30e0b61346852cf6625d15d5"
SEEDS = (183001, 183002)
LABELS = {"mean": "Средний дефицит", "cusum": "CUSUM дефицита"}


def check(condition, msg):
    if not condition:
        raise AssertionError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj, pretty=False):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, indent=2 if pretty else None) + "\n").encode()


def inspect(ranks):
    stats = {}
    for seed in SEEDS:
        chosen = np.random.Generator(np.random.PCG64(seed)).choice(304, 152, replace=False)
        found = int(np.sum(ranks[chosen] <= 3))
        m = np.arange(305)
        viable = m[(hypergeom.cdf(found, 304, m, 152) >= 0.025) & (hypergeom.sf(found - 1, 304, m, 152) >= 0.025)]
        stats[str(seed)] = {"found": found, "total_interval": [int(viable.min()), int(viable.max())]}
    return stats


def summarize(ranks, inspection=False):
    check(ranks.shape == (864,) and ranks.min() >= 1 and ranks.max() <= 61, "ranks")
    accepted = ranks <= 3
    false = int(accepted[:304].sum())
    weak = int(accepted[304:584].sum())
    strong = int(accepted[584:].sum())
    cdf = np.bincount(ranks[:304], minlength=62).cumsum()[1:]
    diff = cdf * 61 - np.arange(1, 62) * 304
    violations = np.flatnonzero(diff > 0) + 1
    grid = not len(violations)
    both = false <= 15 and strong >= 168
    result = {
        "false": false,
        "weak": weak,
        "strong": strong,
        "budget_ok": false <= 15,
        "power_ok": strong >= 168,
        "both_ok": both,
        "grid_ok": grid,
        "joint_ok": both and grid,
        "first_violation": int(violations[0]) if len(violations) else None,
        "max_excess": float(diff.max() / (61 * 304)),
        "cdf_counts": cdf.tolist(),
    }
    if inspection:
        result["inspection"] = inspect(ranks)
    return result


def compare(bank, query):
    check(bank.shape == (60,), "bank size")
    threshold = float(np.sort(bank)[-3])
    ranks = 1 + (bank[:, None] >= query[None, :]).sum(axis=0)
    check(np.array_equal(ranks <= 3, query > threshold), "strict threshold")
    return ranks, threshold


def causal(bank_dates, bank_scores, dates, scores, normal):
    ids = np.argsort(dates)
    active = deque(zip(bank_dates[-60:], bank_scores[-60:], strict=True), maxlen=60)
    verified = np.r_[bank_dates, np.sort(dates[normal])]
    ranks = np.zeros(len(dates), dtype=int)
    history = []
    for i in ids:
        date = dates[i]
        rows, values = zip(*active, strict=True)
        reference = verified[verified < date][-60:]
        check(np.array_equal(rows, reference) and rows[-1] < date, "future leak")
        rank = 1 + sum(x >= scores[i] for x in values)
        cutoff = float(sorted(values, reverse=True)[2])
        check((rank <= 3) == (scores[i] > cutoff), "rolling cutoff")
        ranks[i] = rank
        history.append(
            {
                "date": int(date),
                "first_ref": int(rows[0]),
                "last_ref": int(rows[-1]),
                "threshold": cutoff,
                "rank": int(rank),
            }
        )
        if normal[i]:
            active.append((date, scores[i]))
    return ranks, history


def stable(count):
    return 10 * count >= 9 * 66


def smoke():
    x = np.arange(60)
    ranks, _ = compare(x, np.array([57, 58, 60]))
    check(ranks.tolist() == [4, 3, 1], "tie")
    ranks, _ = compare(np.ones(60), np.array([0.0, 1.0, 2.0]))
    check(ranks.tolist() == [61, 61, 1], "equal bank")
    ranks, rows = causal(x, x, np.array([65, 63, 61]), np.array([59, 90, 90]), np.array([True, False, True]))
    check(ranks.tolist() == [3, 2, 1] and [r["last_ref"] for r in rows] == [59, 61, 61], "rolling chronology")
    check(stable(60) and not stable(59), "acceptance")
    print("E183 smoke passed")


def compute():
    data = RECORDS.read_bytes().replace(b"\r\n", b"\n")
    check(sha(data) == SHA, "E181 input")
    doc = json.loads(data)
    fit, bank, audit = (np.array(doc[k]) for k in ("fit", "bank", "audit"))
    check((len(fit), len(bank), len(audit)) == (60, 125, 864), "roles")
    check(np.unique(np.r_[fit, bank, audit]).size == 1049 and bank[-1] == 1049, "indices")
    check(np.all(np.diff(np.r_[fit, bank]) > 0) and bank[-1] < audit.min(), "separation")
    check(all(np.all(np.diff(x) > 0) for x in (audit[:304], audit[304:584], audit[584:])), "labels")
    normal = np.arange(864) < 304
    stats = {}
    records = {"bank": bank.tolist(), "audit": audit.tolist()}
    for key in LABELS:
        values = np.array(doc["scores"][key])
        check(values.shape == (989,) and np.all(np.isfinite(values)), "complete scores")
        history, query = values[:125], values[125:]
        rows = []
        all_ranks = []
        for i in range(66):
            ranks, cutoff = compare(history[i : i + 60], query)
            if i == 65:
                base = doc["records"][key + "_rank60"]
                check(
                    np.array_equal(ranks, base["ranks"])
                    and np.array_equal(ranks <= 3, np.array(base["times"])[:, 0] > 0),
                    "E181 match",
                )
            rows.append({"start": i + 1, "threshold": cutoff, **summarize(ranks, i >= 63)})
            all_ranks.append(ranks.tolist())
        rolling, trace = causal(bank, history, audit, query, normal)
        stats[key] = {"fixed": rows, "rolling": summarize(rolling, True)}
        totals = {k: sum(r[k] for r in rows) for k in ("budget_ok", "power_ok", "grid_ok", "both_ok", "joint_ok")}
        limits = {k: [min(r[k] for r in rows), max(r[k] for r in rows)] for k in ("false", "strong", "weak")}
        stats[key].update(totals=totals, limits=limits)
        records[key] = {"fixed_ranks": all_ranks, "rolling": trace}
    stats["passed"] = stable(stats["mean"]["totals"]["joint_ok"])
    return stats, records


def chart(stats):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(12, 5.6), layout="constrained")
    axes = fig.subplots(2, 1, sharex=True)
    for ax, key in zip(axes, LABELS, strict=True):
        rows = stats[key]["fixed"]
        starts = np.arange(1, 67)
        for field, color, label, style in (("strong", "#144868", "Сильная", "-"), ("weak", "#197c5b", "Слабая", "--")):
            ax.plot(starts, [r[field] for r in rows], label=label, color=color, ls=style, lw=2.2)
        ax.axhline(168, ls=":", color="#aa5729")
        ax.scatter(
            starts,
            np.full_like(starts, 328),
            s=29,
            marker="s",
            c=["#008568" if r["joint_ok"] else "#d7dce0" for r in rows],
        )
        ax.set_ylim(-20, 363)
        ax.set_yticks([0, 84, 168, 280, 328], ["0", "84", "168", "280", "Все условия"])
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlim(0.2, 66.8)
        ax.set_title(LABELS[key])
    axes[0].legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)
    axes[1].set_xticks([1, 10, 20, 30, 40, 50, 60, 66])
    axes[1].set_xlabel("Номер начала опоры из 60 штатных циклов")
    fig.suptitle("Число обнаружений за 280 циклов каждого вида утечки")
    output = io.BytesIO()
    fig.savefig(output, format="png", dpi=130)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser()
    options = parser.add_mutually_exclusive_group(required=True)
    for action in ("smoke", "run", "verify"):
        options.add_argument("--" + action, action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        return
    stats, records = compute()
    data = {
        "results/summary.json": encode(stats, True),
        "results/records.json": encode(records),
        "report/stability.png": chart(stats),
    }
    meta = {
        "state": "complete",
        "inputs": {"E181_records": SHA},
        "sources": {"reproduce.py": sha(Path(__file__).read_bytes().replace(b"\r\n", b"\n"))},
        "versions": {"python": platform.python_version(), **{k: version(k) for k in ("numpy", "matplotlib", "scipy")}},
        "artifacts": {k: sha(value) for k, value in data.items()},
    }
    path = HERE / "results/status.json"
    if args.run:
        for name, content in data.items():
            dest = HERE / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(content)
        path.write_bytes(encode(meta, True))
    check(json.loads(path.read_text(encoding="utf-8")) == meta, "manifest")
    for name, value in data.items():
        saved = (HERE / name).read_bytes()
        if name.endswith(".json"):
            saved = saved.replace(b"\r\n", b"\n")
        check(saved == value, name)
    print("E183 verified", stats["passed"], {k: stats[k]["totals"] for k in LABELS})


if __name__ == "__main__":
    main()
