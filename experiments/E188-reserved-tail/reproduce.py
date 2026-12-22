"""Audit one pooled rank position and a prespecified within-context tail."""

import argparse
import hashlib
import io
import json
import platform
from collections import Counter
from fractions import Fraction
from importlib.metadata import version
from math import comb, lcm
from pathlib import Path

import numpy as np
from scipy.stats import hypergeom

HERE = Path(__file__).resolve().parent
INPUTS = {
    "E185-flow-context": "bf686d2bf193442939f07ba8171c9e26ca6bf85b8ef261e915016910ede9a0e1",
    "E186-mimii-context": "0a385a9d254001581e021d5df1fa81ff3d99121c32c727fa7b1b37a7bd83f21b",
}
KEYS = ("pooled", "context", "reserved")
Q = Fraction(1, 20)
PROPORTIONS = (Fraction(1, 10), Fraction(1, 2))
SEEDS = (188001, 188002)


def check(ok, what):
    if not ok:
        raise AssertionError(what)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value, pretty=False):
    return (json.dumps(value, indent=2 if pretty else None, sort_keys=True, allow_nan=False) + "\n").encode()


def load(name):
    raw = (HERE.parent / name / "results/records.json").read_bytes().replace(b"\r\n", b"\n")
    check(sha(raw) == INPUTS[name], name)
    return json.loads(raw)


def tails(r, d, s, e):
    a, b = Fraction(r, d), Fraction(s, e)
    return a, b, min(1, 3 * a, 3 * b / 2)


def mixture(n):
    # Under separated continuous supports the within-context rank is
    # uniform and the pooled rank is either the same or n positions lower.
    by_label = {}
    for label, den, offset in (("rare", n + 1, 0), ("usual", 61 - n, n)):
        values = [tails(k + offset, 61, k, den) for k in range(1, den + 1)]
        by_label[label] = {key: Fraction(sum(row[i] <= Q for row in values), den) for i, key in enumerate(KEYS)}
    check(by_label["rare"]["reserved"] == Fraction(max(1, (n + 1) // 30), n + 1), "rare formula")
    check(by_label["usual"]["reserved"] == Fraction(max(0, 1 - n, (61 - n) // 30), 61 - n), "usual formula")
    return by_label


def analytical():
    rows = [mixture(n) for n in range(61)]
    output = {}
    for prob in PROPORTIONS:
        weights = [comb(60, n) * prob**n * (1 - prob) ** (60 - n) for n in range(61)]
        check(sum(weights) == 1, "binomial mass")
        risk = [{k: prob * row["rare"][k] + (1 - prob) * row["usual"][k] for k in KEYS} for row in rows]
        iid = {k: sum(weight * row[k] for weight, row in zip(weights, risk, strict=True)) for k in KEYS}
        check(iid["pooled"] == Fraction(3, 61) and all(0 <= x <= Q for x in iid.values()), "iid risk")
        output[str(prob)] = {
            "risk": [{k: str(v) for k, v in row.items()} for row in risk],
            "excess_1_14": {k: [n for n in range(1, 15) if risk[n][k] > Q] for k in KEYS},
            "iid_exact": {k: str(v) for k, v in iid.items()},
            "iid": {k: float(v) for k, v in iid.items()},
        }
    output["conditional"] = [
        {label: {k: str(v) for k, v in mode.items()} for label, mode in row.items()} for row in rows
    ]
    return output


def combine(r, d, s, e):
    check(np.all((1 <= s) & (s <= e) & (s <= r) & (r <= d) & (r - s <= d - e) & (e <= d)), "nested ranks")
    pooled = 2 * r * e <= s * d
    den = np.where(pooled, d, 2 * e)
    num = np.minimum(den, np.where(pooled, 3 * r, 3 * s))
    check(np.array_equal(20 * num <= den, (60 * r <= d) | (30 * s <= e)), "two routes")
    return num, den


def grid(num, den):
    if not len(num):
        return None
    scale = lcm(*np.unique(den).tolist())
    check(scale * len(num) < 2**62 and np.all(den >= 1), "integer grid")
    # Check every attained fraction at the rightmost tied observation.
    values, counts = np.unique(num * (scale // den), return_counts=True)
    bad = np.flatnonzero(counts.cumsum() * scale > values * len(num))
    return {"ok": not len(bad), "first": str(Fraction(int(values[bad[0]]), scale)) if len(bad) else None}


def inspect(events):
    size = len(events)
    totals = np.arange(size + 1)
    out = {}
    for seed in SEEDS:
        selected = np.random.Generator(np.random.PCG64(seed)).choice(size, size // 2, replace=False)
        found = int(events[selected].sum())
        valid = totals[
            (hypergeom.cdf(found, size, totals, size // 2) >= 0.025)
            & (hypergeom.sf(found - 1, size, totals, size // 2) >= 0.025)
        ]
        out[str(seed)] = {"found": found, "interval": [int(valid.min()), int(valid.max())]}
    return out


def outcomes(events, size):
    if size == 304:
        check(events.size == 864, "pump roles")
        return {"false": int(events[:304].sum()), "weak": int(events[304:584].sum()), "found": int(events[584:].sum())}
    check(size == 50 and events.size == 100, "acoustic roles")
    return {"false": int(events[:50].sum()), "found": int(events[50:].sum())}


def evaluate(r, d, s, e, size, groups=None, inspection=False):
    num, den = combine(r, d, s, e)
    row = {}
    for key, (a, b) in zip(KEYS, ((r, d), (s, e), (num, den)), strict=True):
        events = 20 * a <= b
        outcome = outcomes(events, size)
        test = grid(a[:size], b[:size])
        budget = outcome["false"] * 20 <= size
        power = outcome["found"] >= (168 if size == 304 else 30)
        item = {
            **outcome,
            "budget": budget,
            "power": power,
            "both": budget and power,
            "grid": test["ok"],
            "first": test["first"],
            "joint": budget and power and test["ok"],
        }
        if groups is not None:
            item["groups"] = {}
            for label, mask in groups.items():
                z = mask[:size]
                item["groups"][label] = {
                    "total": outcomes(mask, size),
                    "hits": outcomes(events & mask, size),
                    "grid": grid(a[:size][z], b[:size][z]),
                }
        if inspection and key == "reserved":
            item["inspection"] = inspect(events[:size])
        row[key] = item
    row["routes"] = {
        "only_pooled": outcomes((60 * r <= d) & (30 * s > e), size),
        "only_context": outcomes((60 * r > d) & (30 * s <= e), size),
        "overlap": outcomes((60 * r <= d) & (30 * s <= e), size),
    }
    if size == 50:
        check(np.array_equal(num * 20 <= den, r == 1) and not (30 * s <= e).any(), "source-only rank 1")
    return row


def summary(rows):
    out = {}
    for k in KEYS:
        vals = [row[k] for row in rows]
        fields = ["false", "found"] + (["weak"] if "weak" in vals[0] else [])
        out[k] = {
            "totals": {key: sum(item[key] for item in vals) for key in ("budget", "power", "both", "grid", "joint")},
            "range": {f: [min(row[f] for row in vals), max(row[f] for row in vals)] for f in fields},
            "first": vals[0],
        }
    pairs = [
        row["reserved"]["found"] - row["context"]["found"]
        for row in rows
        if row["reserved"]["false"] == row["context"]["false"]
    ]
    out["matched"] = {"total": len(pairs), "delta": dict(Counter(pairs))}
    out["common_only"] = {
        k: [min(row["routes"]["only_pooled"][k] for row in rows), max(row["routes"]["only_pooled"][k] for row in rows)]
        for k in fields
    }
    return out


def pump():
    data = load("E185-flow-context")
    ids = np.array(data["archive_indices"])
    check(ids.shape == (989,) and len(set(ids)) == 989 and ids[:125].max() < ids[125:].min(), "pump split")
    check(
        all(np.all(np.diff(ids[sl]) > 0) for sl in (slice(125), slice(125, 429), slice(429, 709), slice(709, None))),
        "order",
    )
    labels = np.array(data["labels"])
    check(np.array_equal(labels, np.where(np.array(data["duration"]) >= 15, "drop", "other")), "fixed labels")
    groups = {key: labels[125:] == key for key in ("drop", "other")}
    result = {}
    traces = {}
    for score in ("mean", "cusum", "ph"):
        cases = data[score]
        check(all(len(cases[k]) == 67 for k in ("pooled", "context")), "complete pump banks")
        rows = []
        for i in range(67):
            start, m = (i, 60) if i < 66 else (0, 125)
            bank = labels[start : start + m]
            r, d = np.array(cases["pooled"][i], dtype=np.int64)
            s, e = np.array(cases["context"][i], dtype=np.int64)
            check(r.shape == s.shape == (864,) and np.all(d == m + 1), "pooled denominator")
            check(np.array_equal(e, 1 + (bank[:, None] == labels[125:]).sum(axis=0)), "context denominator")
            row = evaluate(r, d, s, e, 304, groups, score == "mean" and i == 0)
            row["start"] = start + 1
            row["size"] = m
            row["support"] = {}
            for label in groups:
                n = int((bank == label).sum())
                w = tails(1, m + 1, 1, n + 1)[2]
                row["support"][label] = {"n": n, "floor": str(w), "reachable": w <= Q}
            rows.append(row)
        traces[score] = rows
        result[score] = {**summary(rows[:66]), "full": rows[66]}
    support = [row["support"] for row in traces["mean"][:66]]
    result["support"] = {
        k: {
            "reachable": sum(row[k]["reachable"] for row in support),
            "range": [min(row[k]["n"] for row in support), max(row[k]["n"] for row in support)],
        }
        for k in groups
    }
    result["passed"] = result["mean"]["reserved"]["totals"]["joint"] >= 60 and all(
        row["reachable"] == 66 for row in result["support"].values()
    )
    return result, traces


def gearbox():
    data = load("E186-mimii-context")
    roles = data["roles"]
    check(len(set(data["fit"] + roles["bank"] + roles["source"])) == 96 + 96 + 100, "source split")
    check(
        all("_normal_" in k for k in roles["source"][:50]) and all("_anomaly_" in k for k in roles["source"][50:]),
        "source labels",
    )
    check(len(set(map(tuple, data["starts"]))) == len(data["starts"]) == 1980, "all triples")
    result = {}
    traces = {}
    for score in ("cusum", "mean"):
        r = np.array(data[score + "_ranks"]["pooled"], dtype=np.int64)
        s = np.array(data[score + "_ranks"]["context"], dtype=np.int64)
        check(r.shape == s.shape == (1980, 100), "source sizes")
        d = np.full(100, 61)
        e = np.full(100, 21)
        rows = [evaluate(r[i], d, s[i], e, 50, inspection=i == 0 and score == "cusum") for i in range(1980)]
        traces[score] = rows
        result[score] = summary(rows)
        result[score]["passes_186"] = result[score]["reserved"]["totals"]["joint"] >= 1782
    return result, traces


def smoke():
    for n in (0, 28, 29):
        r = np.array([1, 2, 61])
        s = np.array([1, 1, n + 1])
        num, den = combine(r, np.full(3, 61), s, np.full(3, n + 1))
        check((num * 20 <= den).tolist() == [True, n == 29, False], "threshold edge")
        for i in range(3):
            check(Fraction(int(num[i]), int(den[i])) == tails(int(r[i]), 61, int(s[i]), n + 1)[2], "direct formula")
    check(tails(1, 60, 1, 30)[2] == Q and tails(1, 59, 1, 29)[2] > Q, "exact boundary")
    check(grid(np.array([1, 1, 1]), np.array([3, 2, 1]))["first"] == "1/2", "unequal denominators")
    check(grid(np.array([1, 2, 1]), np.array([3, 3, 1]))["ok"], "uniform discrete")
    check(grid(np.array([1, 2]), np.array([2, 4]))["first"] == "1/2", "tied fractions")
    check(mixture(0)["rare"]["reserved"] == 1 and mixture(60)["usual"]["reserved"] == 0, "empty group")
    print("E188 smoke passed")


def plot(model):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(10.5, 5.6), layout="constrained")
    axes = fig.subplots(1, 2, sharex=True)
    for ax, prob in zip(axes, PROPORTIONS, strict=True):
        x = np.arange(1, 15)
        risks = model[str(prob)]["risk"][1:15]
        for key, label, color in (("reserved", "Резерв", "#0e5475"), ("context", "По режиму", "#267858")):
            ax.plot(x, [100 * float(Fraction(r[key])) for r in risks], lw=2, marker="o", ms=4, color=color, label=label)
        ax.axhline(5, lw=1.5, color="#9b431e", ls="--", label="Бюджет 5%")
        ax.set_title(f"Доля редкого режима в проверке {100 * int(prob.numerator) // int(prob.denominator)}%")
        ax.set_xticks([1, 2, 4, 6, 8, 10, 12, 14])
        ax.set_ylim(bottom=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("Число редких опор из 60")
        ax.legend(frameon=False, loc="upper right")
    axes[0].set_ylabel("Вероятность ложной заявки, %")
    fig.suptitle("Одинаковые законы внутри режима при разном составе опоры", fontsize=13)
    dst = io.BytesIO()
    fig.savefig(dst, format="png", dpi=130)
    return dst.getvalue()


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for flag in ("smoke", "run", "verify"):
        group.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        return
    model = analytical()
    pump_summary, pump_records = pump()
    gearbox_summary, gearbox_records = gearbox()
    output = {
        "results/summary.json": encode({"pump": pump_summary, "gearbox": gearbox_summary}, True),
        "results/records.json": encode({"pump": pump_records, "gearbox": gearbox_records}),
        "results/analytical.json": encode(model, True),
        "report/mixture.png": plot(model),
    }
    protocol = (HERE / "README.md").read_bytes().replace(b"\r\n", b"\n").split("\n## Результат".encode())[0].rstrip()
    manifest = {
        "state": "complete",
        "inputs": INPUTS,
        "sources": {
            "README.md before result": sha(protocol),
            "reproduce.py": sha(Path(__file__).read_bytes().replace(b"\r\n", b"\n")),
        },
        "versions": {"python": platform.python_version(), **{k: version(k) for k in ("numpy", "matplotlib", "scipy")}},
        "artifacts": {k: sha(value) for k, value in output.items()},
    }
    status = HERE / "results/status.json"
    if args.run:
        for name, value in output.items():
            path = HERE / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(value)
        status.write_bytes(encode(manifest, True))
    check(json.loads(status.read_bytes()) == manifest, "manifest")
    for name, value in output.items():
        src = (HERE / name).read_bytes()
        if name.endswith(".json"):
            src = src.replace(b"\r\n", b"\n")
        check(value == src, name)
    print("E188 verified", pump_summary["passed"], pump_summary["mean"]["reserved"]["totals"])


if __name__ == "__main__":
    main()
