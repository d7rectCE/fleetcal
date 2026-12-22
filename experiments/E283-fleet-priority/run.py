"""Fixed-budget review of actual River alarms. See README for frozen rules."""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from fractions import Fraction
from pathlib import Path

import numpy as np
import river
from river import drift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
FILES = {}
B = ["fifo", "score", "scaled", "rank"]
FARMS = ("Kelmarsh", "Penmanshiel")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def source(n, f):
    path = next(HERE.parent.glob(f"E{n}-*")) / "results" / f
    FILES[path.relative_to(ROOT).as_posix()] = sha(path.read_bytes())
    return path


def obj(n, f="summary.json"):
    return json.loads(source(n, f).read_text("utf8"))


def native(x):
    d = drift.PageHinkley()
    for t, val in enumerate(x, 1):
        d.update(float(val))
        if d.drift_detected:
            return t, max(d._sum_increase - d._min_increase, d._max_decrease - d._sum_decrease)
    return None


def card(addr, t, s, sd, p, channel=None):
    assert s > 50 and sd > 0 and 0 < Fraction(p) <= 1
    return {"id": addr, "t": t, "score": s, "sd": sd, "scaled": s / sd, "p": str(p), "channel": channel}


def choose(rows, m):
    if not rows:
        return []

    def key(r):
        if m == "rank":
            return Fraction(r["p"])
        if m == "milford":
            return int(r["id"] != "Milford")
        return r["t"] if m == "fifo" else -r[m]

    best = min(map(key, rows))
    return sorted(r["id"] for r in rows if key(r) == best)


def group(day, rows, targets, complete, early):
    assert len({r["id"] for r in rows}) == len(rows)
    return {"date": day, "cards": rows, "targets": targets, "complete": complete, "early": early}


def assess(blocks, hvac=False):
    methods = B + (["milford"] if hvac else [])
    risks = {m: defaultdict(lambda: Fraction(1)) for m in methods}
    totals = {m: defaultdict(Fraction) for m in methods}
    paired = {m: defaultdict(Fraction) for m in B[:-1]}
    ids = set()
    available = set()
    flagged = set()
    out = {
        "blocks": len(blocks),
        "used": 0,
        "competition": 0,
        "target_competition": 0,
        "discriminating": 0,
        "targets": 0,
        "complete_targets": 0,
        "flagged_targets": 0,
        "cards": 0,
    }
    for q in blocks:
        rows = q["cards"]
        targets = q["targets"]
        out["cards"] += len(rows)
        out["targets"] += len(targets)
        active = {r["id"] for r in rows}
        for addr, events in targets.items():
            ids.update(events)
            if addr in q["complete"]:
                out["complete_targets"] += 1
                available.update(events)
            if addr in active:
                out["flagged_targets"] += 1
                flagged.update(events)
        if not rows:
            continue
        out["used"] += 1
        out["competition"] += int(len(rows) > 1)
        out["target_competition"] += int(len(rows) > 1 and bool(active.intersection(targets)))
        out["discriminating"] += int(bool(active.intersection(targets)) and bool(active.difference(targets)))
        y = {}
        for m in methods:
            win = choose(rows, m)
            y[m] = Fraction(sum(a in targets for a in win), len(win))
            totals[m]["hits"] += y[m]
            totals[m]["ties"] += int(len(win) > 1)
            totals[m]["early"] += Fraction(sum(a in q["early"] for a in win), len(win))
            for a in win:
                for event in targets.get(a, []):
                    risks[m][event] *= 1 - Fraction(1, len(win))
        for m, counts in paired.items():
            delta = y["rank"] - y[m]
            counts["better"] += int(delta > 0)
            counts["worse"] += int(delta < 0)
            counts["equal"] += int(delta == 0)
            counts["net"] += delta
    out.update(unique=len(ids), complete_unique=len(available), flagged_unique=len(flagged))
    for m in methods:
        totals[m]["other"] = out["used"] - totals[m]["hits"]
        totals[m]["unique_hits"] = sum(1 - v for v in risks[m].values())
    out["rules"] = {k: {a: float(b) for a, b in v.items()} for k, v in totals.items()}
    out["rank_vs"] = {k: {a: float(b) for a, b in v.items()} for k, v in paired.items()}
    return out


def audit_hvac():
    meta = obj(281)

    def read(name):
        p = source(281, name)
        assert sha(p.read_bytes()) == meta["outputs"][name]
        return [json.loads(l) for l in p.read_text("utf8").splitlines()]

    result = {}
    for seed in (28101, 28102):
        full = {}
        labels = defaultdict(dict)
        cards = defaultdict(list)
        for site in ("Colchester", "Milford"):
            full[site] = set()
            scale = {
                c: float(np.std([r["x"] for r in read(f"{site}-{c}.jsonl")], ddof=1))
                for c in ("suction_2", "cooling_split")
            }
            for phase in ("normal", "fault"):
                tag = f"{site}-{seed}-{phase}"
                count = {}
                for r in read(tag + "-days.jsonl"):
                    if r["complete"]:
                        dt = r["date"]
                        assert dt not in full[site]
                        full[site].add(dt)
                        count[dt] = r["counts"]["native"]
                        if phase == "fault":
                            labels[dt][site] = [site + "-episode"]
                first = {}
                for r in read(tag + "-flags.jsonl"):
                    dt = r["date"]
                    assert r["complete"] and r["site"] == site and r["seed"] == seed and r["phase"] == phase
                    count[dt] -= 1
                    key = (r["observations"], r["channel"])
                    if dt not in first or key < first[dt][0]:
                        first[dt] = key, r
                assert not any(count.values())
                for dt, ((t, c), r) in first.items():
                    cards[dt].append(card(site, t, r["score"], scale[c], r["flag_fraction"], c))
        result[str(seed)] = [
            group(dt, cards[dt], labels[dt], list(full), []) for dt in sorted(set.intersection(*full.values()))
        ]
    return result


def wind():
    meta = obj(88)
    with source(88, "events.csv").open(encoding="utf8", newline="") as f:
        events = list(csv.DictReader(f))
    assert len(events) == 64
    log = defaultdict(list)
    for i, r in enumerate(events):
        start, end = (datetime.fromisoformat(r[k]) for k in ("start", "end"))
        assert end - start >= timedelta(hours=6)
        log[r["farm"] + "-" + r["turbine"]].append((str(i + 1), start, end))
    a = np.load(source(88, "paths.npz"), allow_pickle=False)
    status = np.load(source(107, "status.npz"), allow_pickle=False)
    days = {}
    banks = {}
    for farm in FARMS:
        calendar = a[farm + "_calendar"]
        begin = datetime(2020, 1, 1, tzinfo=UTC)
        assert np.array_equal(calendar, (int(begin.timestamp()) + 86400 * np.arange(1827)) * 10**9)
        for j, unit in enumerate(meta["farms"][farm]["members"]):
            addr = f"{farm}-{unit}"
            loss = a[farm + "_losses"][j] * 100.0
            stop = a[farm + "_forced_long"][j]
            bank = []
            values = []
            for year in range(2020, 2025):
                d0 = datetime(year, 1, 1, tzinfo=UTC)
                offset = (d0 - begin).days
                n = (datetime(year + 1, 1, 1, tzinfo=UTC) - d0).days
                if year < 2023:
                    strict = status[f"{farm}_{year}_{unit}_strict"].reshape(n, 24, 6).all(axis=2).sum(axis=1) >= 18
                if year == 2023:
                    sd = float(np.std(np.concatenate(values), ddof=1))
                    assert bank and sd > 0
                    banks[addr] = {"sd": sd, "complete_normal": len(values), "scores": bank}
                for k in range(0, n - 1, 2):
                    i = k + offset
                    path = loss[i : i + 2].reshape(-1)
                    ok = bool(np.isfinite(path).all())
                    if year < 2023:
                        if ok and strict[k : k + 2].all() and not stop[i : i + 2].any():
                            values.append(path)
                            first = native(path)
                            if first:
                                bank.append(first[1])
                        continue
                    left = d0 + timedelta(days=k)
                    right = left + timedelta(days=2)
                    dt = left.date().isoformat()
                    q = days.setdefault(dt, group(dt, [], {}, [], []))
                    if ok:
                        q["complete"].append(addr)
                        first = native(path)
                        if first:
                            t, s = first
                            p = Fraction(1 + sum(v >= s for v in bank), len(bank) + 1)
                            q["cards"].append(card(addr, t, s, sd, p))
                    found = {ev: start for ev, start, end in log[addr] if left < end and right > start}
                    assert bool(found) == bool(stop[i : i + 2].any()), (addr, dt, found)
                    if found:
                        q["targets"][addr] = list(found)
                        if ok and first and left + timedelta(hours=t) < min(found.values()):
                            q["early"].append(addr)
    a.close()
    status.close()
    return banks, list(days.values())


def restrict(q, farm):
    return group(
        q["date"],
        [r for r in q["cards"] if r["id"].startswith(farm)],
        {a: e for a, e in q["targets"].items() if a.startswith(farm)},
        [a for a in q["complete"] if a.startswith(farm)],
        [a for a in q["early"] if a.startswith(farm)],
    )


def check_e275():
    raw = source(275, "summary.json").read_bytes()
    assert sha(raw) == "672ebcc14bf65755e7ab39fc20b1bea4486d90fb447a789af7827d57c9c92e5d"
    a = json.loads(raw)
    z = a["zema"]
    assert len(z) == 96 and all(not r["native"] for r in z if r["source"] != "CUSUM")
    cases = {}
    for level in (100, 20, 3):
        subset = [r for r in z if r["source"] == "CUSUM" and r["cooling"] == level]
        assert len(subset) == 8 and all(len(r["ticks"]) == 40 for r in subset)
        cases[level] = {
            k: [min(vals), max(vals)]
            for k in ("native", "opened", "median_s")
            if (vals := [r[k] for r in subset if r[k] is not None])
        }
    return {
        "zema": cases,
        "paired": a["model"]["total"]["open"],
        "nyiso": {k: r["pass_transfer"] for k, r in a["field"]["summaries"].items()},
    }


def pilot():
    candidates = [card("A", 30, 100.0, 10.0, "1/10"), card("B", 35, 120.0, 30.0, "1/20")]
    qs = [
        group("one", candidates, {"B": ["b"]}, ["A", "B"], []),
        group("tie", [candidates[0], dict(candidates[0], id="B")], {"B": ["b"]}, ["A", "B"], []),
        group("empty", [], {}, [], []),
    ]
    r = assess(qs)
    assert r["used"] == 2 and [r["rules"][m]["hits"] for m in B] == [0.5, 1.5, 0.5, 1.5]
    assert r["rules"]["rank"]["unique_hits"] == 1
    assert native(np.zeros(48)) is None
    for x in (np.arange(48.0), np.arange(48.0)[::-1], np.repeat([0.0, 100.0], 24)):
        t, s = native(x)
        assert t == 30
        mu = u = d = lo = hi = 0.0
        for n, v in enumerate(x[:t], 1):
            mu += (1.0 / n) * (v - mu)
            u = 0.9999 * u + (v - mu) - 0.005
            d = 0.9999 * d + (v - mu) + 0.005
            lo = min(lo, u)
            hi = max(hi, d)
        assert abs(s - max(u - lo, hi - d)) < 1e-9
    print("pilot ok", flush=True)


def encode(x):
    return (json.dumps(x, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def main(verify):
    if not __debug__:
        raise RuntimeError("assertions required")
    pilot()
    banks, blocks = wind()
    hv = audit_hvac()
    years = {str(y): assess([q for q in blocks if q["date"].startswith(str(y))]) for y in (2023, 2024)}
    verdict = (
        "undefined"
        if not all(x["target_competition"] for x in years.values())
        else ("pass" if all(v["net"] > 0 for x in years.values() for v in x["rank_vs"].values()) else "fail")
    )
    summary = {
        "years": years,
        "wind": assess(blocks),
        "farms": {f: assess([restrict(q, f) for q in blocks]) for f in FARMS},
        "hvac": {k: assess(qs, True) for k, qs in hv.items()},
        "e275": check_e275(),
        "verdict": verdict,
        "versions": [river.__version__, np.__version__],
    }
    outputs = {"summary.json": encode(summary), "banks.json": encode(banks)}
    for title, qs in [("wind", blocks), *hv.items()]:
        for q in qs:
            q["winners"] = {m: choose(q["cards"], m) for m in B + (["milford"] if title != "wind" else [])}
        outputs[title + ".jsonl"] = b"".join(encode(q).replace(b"\n", b"") + b"\n" for q in qs)
    for p in [HERE / "run.py", HERE / "README.md", ROOT / "docs/research/architecture-720/priority.md"]:
        FILES[p.relative_to(ROOT).as_posix()] = sha(p.read_bytes())
    outputs["manifest.json"] = encode({"inputs": FILES, "outputs": {f: sha(b) for f, b in outputs.items()}})
    if not verify:
        OUT.mkdir(exist_ok=True)
    for name, b in outputs.items():
        path = OUT / name
        if verify or path.exists():
            if path.read_bytes() != b:
                raise ValueError(name)
        else:
            path.write_bytes(b)
    print("verified" if verify else "written", len(outputs), verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    main(parser.parse_args().verify)
