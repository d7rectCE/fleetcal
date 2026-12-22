"""Reproduce E187 histories and compare prespecified smaller signed-rank banks."""

import argparse
import hashlib
import importlib.util
import io
import json
import platform
import sys
import tomllib
from pathlib import Path

import numpy as np
import scipy
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.dont_write_bytecode = True
E182 = HERE.parent / "E182-ar-phase"
E184 = HERE.parent / "E184-sum-ranks"
E187 = HERE.parent / "E187-symmetric-ranks"
PRIOR = {
    E182 / "reproduce.py": "8d70f1b9f03609bc9ac66efe49401f2140145d0b56ae2b15b47b05f115cf8e5b",
    E184 / "reproduce.py": "2fe81f74303b429a3390307cd8ea551da5fb1669f56b253d494f458f0a3215e3",
    E187 / "reproduce.py": "fddd3a5bb577b1f364389079674998379ca27bdc8ed61ff96e1b22f896aad6c5",
    E187 / "results/summary.json": "463c446c83d6c378635d3f27b64b61e4e134e54fac2e1698abd66a90efab2f3b",
}
OLD = (182014, 182114, 184014, 184114, 187014, 187114)
NEW = (190014, 190114, 190214, 190314)
SIZES = (11, 19, 29, 59)
STARTS = (0, 1, 361)
D = 60
TOL = 1e-8


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if path.name == "README.md":
        raw = raw.split("\n## Результат".encode(), 1)[0].rstrip()
    return sha(raw)


def module(folder, bins=None):
    # A private import per grid avoids sharing E187's cache keyed only by D.
    spec = importlib.util.spec_from_file_location(f"{folder.name}_{bins}", folder / "reproduce.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if bins is not None:
        mod.BINS = bins
    return mod


def paired(m, old, base):
    bins = 2 * (m + 1)
    check(bins == old.BINS and 120 % bins == 0, "nested grids")
    scores, tails, slopes, prices = old.exact_grid(D)
    pos = int(np.searchsorted(prices, slopes[0], side="right")) - 1
    check(pos >= 0 and 0 < tails[pos] < 1, "first available")
    out = {
        "bins": bins,
        "grouping": 120 // bins,
        "risk": float(tails[pos]),
        "risk_exact": str(tails[pos]),
        "minimum_sum": int(scores.max() * D - pos),
    }
    shifts = {start: base.shifts(6, start) for start in STARTS}
    for size in (m, 59):
        copies = 2 * (size + 1) // bins
        table = np.repeat(scores, copies)
        check(len(table) == 2 * (size + 1), "merged ranks")
        edges = np.flatnonzero(np.diff(table)) + 1
        check(np.all(edges % copies == 0), "exact merging")
        phase = {}
        errors = []
        for mu in sorted(set(np.concatenate(list(shifts.values())).tolist())):
            results = [old.rank_probability(size, int(r), mu) for r in edges]
            phase[mu] = base.from_cumulative(table, np.array([a for a, _ in results]))
            errors.extend(e for _, e in results)
        power = {}
        for start, path in shifts.items():
            pmf = np.stack([phase[float(x)] for x in path])
            power[str(start)] = float(base.convolve(pmf)[pos])
        check(abs(power["0"] - float(tails[pos])) < 1e-12 and max(errors) < 1e-9, "paired risk")
        out[str(size)] = {"power": power, "max_error": max(errors)}
    for start in STARTS[1:]:
        a = out[str(m)]["power"][str(start)]
        loss = out["59"]["power"][str(start)] - a
        out[f"onset{start}"] = {
            "loss": loss,
            "pass": a - TOL >= 0.8 and loss + TOL <= 0.05,
            "fail": a + TOL < 0.8 or loss - TOL > 0.05,
        }
    return out


def smoke(e182, base, grids):
    rng = np.random.default_rng(190013)
    e182.check_count()
    noise = rng.standard_normal((720, 100))
    cases = {start: [base.blocks(noise, start, validate=True)[6]] for start in STARTS}
    long = rng.standard_normal((59, D, 100))
    ties = rng.integers(-2, 3, (59, D, 100)).astype(float)
    for m, old in grids.items():
        check(old.BINS == 2 * (m + 1), "grid size")
        for ref in (long[:m], long) if m < 59 else (long,):
            args = old.grid_and_check(ref)
            old.validate(cases, ref, *args)
            base.conditional(old.mirror(ref), args[1], 6, args[-1])
        values = [np.full((D, 100), x) for x in (-3.0, -1.0, 0.0, 1.0, 3.0)]
        old.validate({0: values}, ties[:m], *old.grid_and_check(ties[:m]))
    print("E190 smoke passed", flush=True)


def describe(part):
    mixed = [r for r in part if r["start"]]
    null = [r for r in part if not r["start"]]
    weakest = min(mixed, key=lambda x: x["first_min"])
    return {
        "max_EV_upper": max(x["EV_upper"] for x in part),
        "max_EV_null_upper": max(x["EV_upper"] for x in null),
        "max_sup_upper": max(x["sup_upper"] for x in part),
        "weakest": {
            "power": weakest["first_min"],
            "seed": weakest["seed"],
            "address": int(np.argmin(weakest["first_by_address"])) + 1,
        },
        "min_lower": min(min(x["zero_previous_lower"]) for x in mixed),
        "seeds_miss_power": [x["seed"] for x in mixed if x["power_fail"]],
        "count_below": sum(v + TOL < 0.8 for x in mixed for v in x["first_by_address"]),
        "risk_pass": all(x["risk_pass"] for x in part),
        "power_pass": all(x["power_pass"] for x in mixed),
    }


def compute(e182, base, grids):
    previous = json.loads((E187 / "results/summary.json").read_bytes())["bank_hashes"]
    check(set(previous) == set(map(str, OLD)), "old seeds")
    matches = {str(m): paired(m, grids[m], base) for m in SIZES[:-1]}
    series = []
    hashes = {}
    validated = 0
    for seed in (*OLD, *NEW):
        banks, paths = base.history(seed)
        full = banks[6]
        check(full.shape == (121, D, 100), "bank shape")
        hashes[str(seed)] = sha(full.tobytes())
        if seed in OLD:
            check(hashes[str(seed)] == previous[str(seed)], "E187 bank")
        check(set(paths[6]) == set(STARTS) and all(len(seq) == 24 for seq in paths[6].values()), "monitoring paths")
        for m, old in grids.items():
            ref = full[:m]
            cal, table, tails, slopes, prices = old.grid_and_check(ref)
            check(cal.bins == len(table) == 2 * (m + 1), "natural full grid")
            direct = old.validate(paths[6], ref, cal, table, tails, slopes, prices)
            validated += 24 * 100 * len(direct)
            laws = base.conditional(old.mirror(ref), table, 6, prices)
            for start in STARTS:
                data = e182.evaluate(laws[0], laws[start], slopes, prices, start)
                series.append(
                    {
                        "seed": seed,
                        "m": m,
                        "bins": cal.bins,
                        "method": "signed6",
                        "start": start,
                        "verified_alerts": direct[str(start)],
                        **data,
                    }
                )
        print("Bank checked", seed, flush=True)
    check(validated == 288000 and len(series) == 120 and len(set(hashes.values())) == 10, "coverage")
    results = []
    descriptions = {}
    for start in STARTS[1:]:
        relevant = [x for x in series if x["start"] in (0, start)]
        by_size = {}
        for m in SIZES:
            part = [x for x in relevant if x["m"] == m]
            by_size[str(m)] = {
                "all": describe(part),
                "old": describe([r for r in part if r["seed"] in OLD]),
                "fresh": describe([r for r in part if r["seed"] in NEW]),
            }
        descriptions[str(start)] = by_size
        for m in SIZES[:-1]:
            comparison = matches[str(m)][f"onset{start}"]
            both = [r for r in relevant if r["m"] in (m, 59)]
            mixed = [r for r in both if r["start"]]
            risk = all(r["risk_pass"] for r in both)
            power = all(r["power_pass"] for r in mixed)
            fail = (
                any(r["power_fail"] for r in mixed)
                or any(max(r["EV"]) - TOL > 0.05 for r in both)
                or comparison["fail"]
            )
            passed = power and risk and comparison["pass"]
            check(not (passed and fail), "verdict ambiguity")
            results.append(
                {
                    "start": start,
                    "m": m,
                    "risk_pass": risk,
                    "power_pass": power,
                    "matched_pass": comparison["pass"],
                    "verdict": "pass" if passed else "fail" if fail else "unresolved",
                }
            )
    return {
        "series": series,
        "matches": matches,
        "bank_hashes": hashes,
        "verified_decisions": validated,
        "discrepancies": 0,
        "conclusions": results,
        "descriptions": descriptions,
    }


def chart(summary):
    fig = Figure(figsize=(10.5, 5.0), layout="constrained")
    axes = fig.subplots(1, 2, sharex=True, sharey=True)
    for ax, start in zip(axes, (361, 1), strict=True):
        ax.axvline(0.8, color="#974119", ls="--", lw=1.5)
        for index, m in enumerate(SIZES):
            points = [r["first_min"] for r in summary["series"] if r["m"] == m and r["start"] == start]
            ax.hlines(index, min(points), max(points), color="#83a9bf", lw=1.7)
            ax.scatter(
                points[:6],
                [index] * 6,
                marker="o",
                facecolors="none",
                edgecolors="#0c537a",
                s=49,
                label="Из E187" if index == 0 else None,
            )
            ax.scatter(
                points[6:], [index] * 4, marker="x", c="#a33a20", s=42, label="Новые банки" if index == 0 else None
            )
        ax.set_yticks(range(4), list(map(str, SIZES)))
        ax.set_ylim(3.5, -0.5)
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.grid(axis="x", alpha=0.18)
        ax.set_title(f"Сдвиг с часа {start}")
        ax.set_xlabel("Минимум по десяти адресам")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Число опорных периодов")
    fig.suptitle("Вероятность обнаружения в седьмом периоде", fontsize=14)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
    data = io.BytesIO()
    fig.savefig(data, format="png", dpi=145)
    return data.getvalue()


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for action in ("smoke", "run", "verify"):
        group.add_argument("--" + action, action="store_true")
    args = parser.parse_args()
    for path, sig in PRIOR.items():
        check(digest(path) == sig, path)
    e182, base = module(E182), module(E184)
    grids = {m: module(E187, 2 * (m + 1)) for m in SIZES}
    smoke(e182, base, grids)
    if args.smoke:
        return
    summary = compute(e182, base, grids)
    csv = grids[59].addresses(summary)
    check(len(csv.splitlines()) == 801, "address results")
    artifacts = {
        "results/summary.json": base.encode(summary),
        "report/addresses.csv": csv,
        "report/minima.png": chart(summary),
    }
    deps = [
        CODE / "fleetcal" / (part + ".py")
        for part in ("detectors", "online", "phases", "panel", "fleet", "period", "ranksums", "signed_ranks")
    ]
    sources = [Path(__file__).resolve(), HERE / "README.md", *PRIOR, *deps]
    manifest = {
        "state": "complete",
        "hash_scope": "SHA-256 LF-normalized, README before results right trimmed",
        "sources": {path.relative_to(CODE).as_posix(): digest(path) for path in sources},
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "fleetcal": tomllib.loads((CODE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
        },
        "artifacts": {path: sha(content) for path, content in artifacts.items()},
    }
    status = HERE / "results/status.json"
    if args.run:
        for name, value in artifacts.items():
            dest = HERE / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(value)
        status.write_bytes(base.encode(manifest))
    check(json.loads(status.read_bytes()) == manifest, "manifest")
    for name, value in artifacts.items():
        saved = (HERE / name).read_bytes()
        if not name.endswith(".png"):
            saved = saved.replace(b"\r\n", b"\n")
        check(value == saved, name)
    print("E190 verified 288000 decisions, 0 discrepancies", summary["conclusions"])


if __name__ == "__main__":
    main()
