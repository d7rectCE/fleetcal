"""Exhaustive fixed-archive audit of pooled and machine-specific short banks."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import platform
from collections import Counter
from fractions import Fraction
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import hypergeom

from fleetcal.context_rank import ContextRankCalibration

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E07 = HERE.parent / "E07B-real-labelled-regimes"
WAV = "eeac36187c8307f843fb416cb84aa313bf147c602a6dcac87fcc34eefbb75b9a"
REPLAY = "5e1444e9cb4f2d233ec20fa8df071d644820cd1b2f880e9bdc7451dcc5060a6b"
BASELINE = "4369bc8f6ca1a2dffb4de6d960759f47cde1b0374fca0e056ef774d9c5ae9367"
SOURCE = ("05", "08", "13")
TARGET = ("00", "02", "11")
MEASURES = ("cusum", "mean")
POLICIES = ("pooled", "context")
ALPHA = Fraction(1, 20)
SEEDS = (186001, 186002)


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def hash_file(path):
    return digest(path.read_bytes().replace(b"\r\n", b"\n"))


def encode(data, pretty=False):
    return (json.dumps(data, sort_keys=True, indent=2 if pretty else None, allow_nan=False) + "\n").encode()


def machine(name):
    return Path(name).stem.rsplit("_id_", 1)[1]


def input_data():
    files = sorted((E07 / "input/audio").glob("section_02_*.wav"))
    hashes = {p.name: digest(p.read_bytes()) for p in files}
    check(len(set(hashes.values())) == 402, "unique WAV contents")
    check(digest("".join(f"{n} {h}\n" for n, h in hashes.items()).encode()) == WAV, "audio manifest")
    check(hash_file(E07 / "replay.py") == REPLAY, "E07B version")
    spec = importlib.util.spec_from_file_location("e07b_reference", E07 / "replay.py")
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    table = replay.read(("02",))
    origin = table["02", "source", "train", "normal"]
    check(len(origin) == 192, "source sizes")
    fit = [name for name, _ in origin[:96]]
    reference = np.stack([x[0] for _, x in origin[:96]]).ravel()[::10]
    check(reference.size == 960, "E07B reference")
    lo, center, hi = np.quantile(reference, [0.25, 0.5, 0.75])
    scale = max(1e-12, hi - lo)
    roles = {"bank": [n for n, _ in origin[96:]], "extra": [n for n, _ in table["02", "target", "train", "normal"]]}
    for domain, ids, counts in (("source", SOURCE, [16, 17, 17]), ("target", TARGET, [16, 17, 17])):
        roles[domain] = []
        for label in ("normal", "anomaly"):
            part = [n for n, _ in table["02", domain, "test", label]]
            check(len(part) == 50 and [sum(machine(n) == key for n in part) for key in ids] == counts, "test roles")
            roles[domain].extend(part)
    for role, ids, counts in (("bank", SOURCE, [30, 29, 37]), ("extra", TARGET, [4, 3, 3])):
        check([sum(machine(n) == key for n in roles[role]) for key in ids] == counts, role)
    all_names = fit + [name for names in roles.values() for name in names]
    check(len(all_names) == len(set(all_names)) == 402 and set(all_names) == set(hashes), "role separation")
    scores = {name: {} for name in MEASURES}
    for rows in table.values():
        for name, features in rows:
            if name in fit:
                continue
            x = features[0]
            z = (x - center) / scale
            original = replay.detector_paths(x, reference)[1].max()
            signed = np.cumsum(np.vstack((z, -z)) - 0.25, axis=1)
            floors = np.minimum(0.0, np.minimum.accumulate(signed, axis=1))
            check(abs(original - (signed - floors).max()) < 1e-9, "CUSUM cross-check")
            scores["cusum"][name] = float(original)
            scores["mean"][name] = float(abs(z.mean()))
    for values in scores.values():
        check(len(values) == 306 and np.all(np.isfinite(list(values.values()))), "complete scores")
    compare_original(scores["cusum"], roles)
    return {"fit": fit, "center": float(center), "scale": float(scale), "roles": roles, "scores": scores}


def compare_original(values, roles):
    path = E07 / "results/section-02.csv"
    check(hash_file(path) == BASELINE, "original E07B outcomes")
    expected = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["policy"] != "source_bank" or row["domain"] != "source":
                continue
            if row["feature"] == "log_energy" and row["detector"] == "two_sided_cusum" and float(row["q"]) == 0.05:
                check(int(row["bank"]) == 96 and row["file"] not in expected, "source_bank records")
                expected[row["file"]] = float(row["p"])
    check(set(expected) == set(roles["source"]), "original source tests")
    for name, p in expected.items():
        r = 1 + sum(values[n] >= values[name] for n in roles["bank"])
        check(abs(p - r / 97) < 1e-12, "original rank")


def audit_grid(ranks, denominator):
    counts = np.bincount(ranks, minlength=denominator + 1).cumsum()[1:]
    check(ranks.min() >= 1 and counts.shape == (denominator,), "rank support")
    excess = counts * denominator - np.arange(1, denominator + 1) * len(ranks)
    fail = np.flatnonzero(excess > 0)
    return int(fail[0]) + 1 if len(fail) else None


def inspect(ranks, denominator):
    out = {}
    for seed in SEEDS:
        rows = np.random.Generator(np.random.PCG64(seed)).choice(50, 25, replace=False)
        hits = int(np.sum(ranks[rows] * 20 <= denominator))
        total = np.arange(51)
        valid = total[(hypergeom.cdf(hits, 50, total, 25) >= 0.025) & (hypergeom.sf(hits - 1, 50, total, 25) >= 0.025)]
        out[str(seed)] = {"hits": hits, "interval": [int(valid.min()), int(valid.max())]}
    return out


def conditions(ranks, denominator, subset):
    normal = ranks[:50][subset[:50]]
    anomaly = ranks[50:][subset[50:]]
    false = int((normal * 20 <= denominator).sum())
    found = int((anomaly * 20 <= denominator).sum())
    budget = 20 * false <= len(normal)
    power = 5 * found >= 3 * len(anomaly)
    fail = audit_grid(normal, denominator)
    return {
        "false": false,
        "found": found,
        "budget_ok": budget,
        "power_ok": power,
        "both_ok": budget and power,
        "first_violation": fail,
        "grid_ok": fail is None,
        "joint_ok": budget and power and fail is None,
    }


def summarize(rows):
    pairs = Counter((row["false"], row["found"]) for row in rows)
    return {
        "distribution": [{"false": f, "found": t, "positions": n} for (f, t), n in sorted(pairs.items())],
        "totals": {
            field: sum(row[field] for row in rows)
            for field in ("budget_ok", "power_ok", "both_ok", "grid_ok", "joint_ok")
        },
        "range": {
            field: [min(row[field] for row in rows), max(row[field] for row in rows)] for field in ("false", "found")
        },
    }


def compare(rows):
    paired = list(zip(rows["pooled"], rows["context"], strict=True))
    equal = [(pool, ctx) for pool, ctx in paired if pool["false"] == ctx["false"]]
    return {
        "joint": {
            "both": sum(pool["joint_ok"] and ctx["joint_ok"] for pool, ctx in paired),
            "context_only": sum(not pool["joint_ok"] and ctx["joint_ok"] for pool, ctx in paired),
            "pooled_only": sum(pool["joint_ok"] and not ctx["joint_ok"] for pool, ctx in paired),
            "neither": sum(not pool["joint_ok"] and not ctx["joint_ok"] for pool, ctx in paired),
        },
        "equal_false": {
            "total": len(equal),
            "context_more": sum(ctx["found"] > pool["found"] for pool, ctx in equal),
            "same": sum(ctx["found"] == pool["found"] for pool, ctx in equal),
            "pooled_more": sum(ctx["found"] < pool["found"] for pool, ctx in equal),
        },
    }


def evaluate(values, bank, queries, pooled):
    def key(name):
        return "all" if pooled else machine(name)

    calibration = ContextRankCalibration((key(n), values[n]) for n in bank)
    ref = {}
    for n in bank:
        ref.setdefault(key(n), []).append(values[n])
    keys = [key(n) for n in queries]
    out = [calibration.evaluate(label, values[n]) for label, n in zip(keys, queries, strict=True)]
    check(all(r.p_value is None for r in out), "diagnostic mode")
    for label in set(keys):
        indices = [i for i, k in enumerate(keys) if k == label]
        selected = np.array(ref.get(label, []))
        x = np.array([values[queries[i]] for i in indices])
        r = 1 + (selected[:, None] >= x).sum(axis=0)
        d = len(selected) + 1
        threshold = np.sort(selected)[-(d // 20)] if d >= 20 else np.inf
        check(all(out[i].matches == len(selected) for i in indices), "matched counts")
        check(np.array_equal(r, [out[i].rank for i in indices]), "direct rank")
        check(np.array_equal(r * 20 <= d, x > threshold), "strict threshold")
    return out


def target(values, roles, bank):
    records = {}
    for mode, extra in (("missing", []), ("augmented", roles["extra"])):
        names = roles["target"]
        rows = evaluate(values, bank + extra, names, False)
        counts = (0, 0, 0) if not extra else (4, 3, 3)
        matches = dict(zip(TARGET, counts, strict=True))
        check(all(row.matches == matches[machine(n)] for n, row in zip(names, rows, strict=True)), "target support")
        check(all(row.floor > ALPHA and row.tail > ALPHA for row in rows), "inactive target")
        records[mode] = {
            "matches": matches,
            "ranks": [r.rank for r in rows],
            "coverage": sum(r.floor <= ALPHA for r in rows),
            "false": sum(r.tail <= ALPHA for r in rows[:50]),
            "found": sum(r.tail <= ALPHA for r in rows[50:]),
        }
    return records


def stability(count):
    return count * 10 >= 9 * 1980


def compute():
    info = input_data()
    roles = info["roles"]
    pool = [[n for n in roles["bank"] if machine(n) == device] for device in SOURCE]
    positions = list(product(*(range(len(group) - 19) for group in pool)))
    check(len(positions) == len(set(positions)) == 1980, "exhaustive banks")
    groups = {device: np.array([machine(n) == device for n in roles["source"]]) for device in SOURCE}
    all_test = np.ones(100, dtype=bool)
    records = {**info, "starts": [[i + 1 for i in pos] for pos in positions]}
    stats = {}
    for measure, values in info["scores"].items():
        rows = {key: [] for key in POLICIES}
        ranks_trace = {key: [] for key in POLICIES}
        stats[measure] = {}
        for pos in positions:
            bank = [n for i, group in zip(pos, pool, strict=True) for n in group[i : i + 20]]
            check(len(set(bank)) == 60, "bank composition")
            if pos == (0, 0, 0):
                # All source banks have the same IDs, disjoint from all target IDs.
                records[measure + "_target"] = target(values, roles, bank)
                stats[measure]["target"] = {
                    k: {field: v for field, v in row.items() if field != "ranks"}
                    for k, row in records[measure + "_target"].items()
                }
            for policy in POLICIES:
                pooled = policy == "pooled"
                d = 61 if pooled else 21
                result = evaluate(values, bank, roles["source"], pooled)
                check(len(result) == 100 and all(r.matches + 1 == d for r in result), "source coverage")
                ranks = np.array([r.rank for r in result])
                row = conditions(ranks, d, all_test)
                row["by_id"] = {k: conditions(ranks, d, group) for k, group in groups.items()}
                rows[policy].append(row)
                ranks_trace[policy].append(ranks.tolist())
        records[measure + "_ranks"] = ranks_trace
        for key in POLICIES:
            part = rows[key]
            stats[measure][key] = {
                **summarize(part),
                "positions": len(part),
                "coverage_per_bank": 100,
                "first": part[0],
                "by_id": {device: summarize([r["by_id"][device] for r in part]) for device in SOURCE},
            }
            if measure == "cusum":
                stats[measure][key]["inspection"] = inspect(
                    np.array(ranks_trace[key][0]), 61 if key == "pooled" else 21
                )
        stats[measure]["comparison"] = compare(rows)
    stats["passed"] = stability(stats["cusum"]["context"]["totals"]["joint_ok"])
    return stats, records


def smoke():
    # One query for each context, including ties and an unseen ID.
    for m in (18, 19, 20):
        cal = ContextRankCalibration([("a", 1.0)] * m)
        check(cal.evaluate("a", 1.0).tail == cal.evaluate("b", 2.0).tail == 1, "ties and unknown")
        hit = cal.evaluate("a", 2.0)
        check(hit.floor == hit.tail == Fraction(1, m + 1) and (hit.tail <= ALPHA) == (m >= 19), "resolution")
    bank = [f"ref_{i}_id_05.wav" for i in range(60)]
    tests = [f"test_{i}_id_05.wav" for i in (57, 58, 60)]
    vals = {k: float(k.split("_")[1]) for k in bank + tests}
    out = evaluate(vals, bank, tests, True)
    check([r.rank for r in out] == [4, 3, 1], "third largest")
    for d in (21, 61):
        healthy = np.full(50, d)
        anomaly = np.r_[np.ones(30, dtype=int), np.full(20, d)]
        check(conditions(np.r_[healthy, anomaly], d, np.ones(100, dtype=bool))["joint_ok"], "acceptance")
        healthy[:3] = 1
        bad = conditions(np.r_[healthy, anomaly], d, np.ones(100, dtype=bool))
        check(not bad["budget_ok"] and not bad["grid_ok"] and bad["found"] == 30, "budget and grid")
    check(stability(1782) and not stability(1781), "boundary")
    print("E186 smoke passed")


def chart(records):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(10.2, 5.6), layout="constrained")
    axes = fig.subplots(1, 2, sharex=True, sharey=True)
    for ax, policy, title in zip(axes, POLICIES, ("Смешанный банк из 60", "По 20 на каждое устройство"), strict=True):
        d = 61 if policy == "pooled" else 21
        ranks = np.array(records["cusum_ranks"][policy])
        flags = ranks * 20 <= d
        points, sizes = np.unique(
            np.column_stack((flags[:, :50].sum(axis=1), flags[:, 50:].sum(axis=1))), axis=0, return_counts=True
        )
        ax.axhline(30, lw=1, color="#a64d19", ls="--")
        ax.axvline(2.5, lw=1, color="#a64d19", ls="--")
        ax.fill_between([-1, 2.5], 30, 51, color="#e2f2e7")
        ax.scatter(points[:, 0], points[:, 1], s=13 + sizes * 0.4, color="#0d5069", alpha=0.85)
        for (f, t), count in zip(points, sizes, strict=True):
            ax.annotate(str(count), (f, t), xytext=(0, 15), textcoords="offset points", ha="center", color="#0d5069")
        ax.set_title(title, pad=12)
        ax.set_xlabel("Ложные заявки из 50")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Обнаружения из 50")
    axes[0].set_ylim(-2, 52)
    axes[0].set_xlim(left=-0.25, right=max(6, axes[0].get_xlim()[1] + 0.5))
    fig.suptitle(
        "CUSUM на 1980 вариантах банка в каждой схеме\nЧисла над точками показывают, сколько раз встретился результат",
        fontsize=13,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130)
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for action in ("smoke", "run", "verify"):
        group.add_argument("--" + action, action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
        return
    stats, records = compute()
    files = {
        "results/summary.json": encode(stats, True),
        "results/records.json": encode(records),
        "report/context.png": chart(records),
    }
    manifest = {
        "state": "complete",
        "inputs": {"E07B_02_audio": WAV, "E07B_02_results": BASELINE, "E07B_replay": REPLAY},
        "sources": {
            "reproduce.py": hash_file(Path(__file__)),
            **{name: hash_file(ROOT / name) for name in ("fleetcal/context_rank.py", "fleetcal/panel.py")},
        },
        "versions": {
            "python": platform.python_version(),
            **{k: version(k) for k in ("numpy", "matplotlib", "scipy", "pandas")},
        },
        "artifacts": {k: digest(content) for k, content in files.items()},
    }
    path = HERE / "results/status.json"
    if args.run:
        for name, content in files.items():
            dest = HERE / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(content)
        path.write_bytes(encode(manifest, True))
    check(json.loads(path.read_text(encoding="utf-8")) == manifest, "manifest")
    for name, value in files.items():
        src = (HERE / name).read_bytes()
        if name.endswith(".json"):
            src = src.replace(b"\r\n", b"\n")
        check(src == value, name)
    print("E186 verified", stats["passed"], stats["cusum"]["context"]["totals"])


if __name__ == "__main__":
    main()
