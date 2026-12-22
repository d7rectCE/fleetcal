"""Symmetric relative records. Replay all roles, times and single-column changes."""

import argparse
import importlib.util
import json
import platform
import sys
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
from fleetcal.relative import RelativeRecordCalibration

E193 = HERE.parent / "E193-building-fleets"
spec = importlib.util.spec_from_file_location("e193", E193 / "reproduce.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
check, sha, encode, clean = old.check, old.sha, old.encode, old.clean
H, K, B, starts = old.H, old.K, old.B, old.STARTS
old.SEEDS = (194014, 194114)
inputs = {
    "electricity": (old.SRC, old.DIGEST),
    "chilledwater": (
        old.SRC.with_name("chilledwater_cleaned.csv"),
        "8211aaf210379af50cbf7af87579d12414c3500d3e3f4dea725761c93a172bcd",
    ),
}
rules = ("sliding", "ph")
names = [str(j) for j in range(K)]


def transform(path):
    return 1 + np.maximum(0, np.where(np.isfinite(path), path, 0.0))


def literal(rows):
    a = transform(rows)
    t = np.stack([r / np.delete(a, i, axis=0).max(axis=0) for i, r in enumerate(a)])
    return t


def rank(rows):
    t = literal(rows)
    r = 1 + (t[:-1].max(axis=1)[:, None] >= t[-1]).sum(axis=0)
    return np.where(rows[-1] > 0, r, len(rows))


def other(a):
    s = np.sort(a, axis=1)
    return np.where(a == s[:, -1:], s[:, -2:-1], s[:, -1:])


def outcomes(bank, base, alt):
    """For 19 historical panels, crossing requires strictly beating every role.

    Each column is replaced separately. The largest historical ratio at
    address j is its historical maximum over max(runner-up, live value).
    """
    check(bank.shape == (19, K), "bank")
    second, top = np.sort(transform(bank), axis=0)[-2:]
    x, y = [np.maximum.accumulate(transform(a), axis=0) for a in (base, alt)]
    t1, t2 = x / top, y / top
    b1, b2 = top / np.maximum(second, x), top / np.maximum(second, y)
    crossed = np.maximum(other(t1), t2) > np.maximum(other(b1), b2)
    first = np.where(crossed.any(axis=0), crossed.argmax(axis=0), H)
    jj = np.flatnonzero(first < H)
    winner = np.full(K, -1)
    record = np.full(K, H)
    best = t1[first[jj]].copy()
    best[np.arange(len(jj)), jj] = t2[first[jj], jj]
    winner[jj] = best.argmax(axis=1)
    for j in jj:
        w = winner[j]
        p = alt if w == j else base
        record[j] = np.nanargmax(p[: first[j] + 1, w])
        check(p[record[j], w] > 0, "eligible")
    return first, winner, record


def replay(bank, path, expected, *, full):
    cal = RelativeRecordCalibration(names, clean(bank), horizon=H)
    m = cal.monitor()
    hits = []
    previous = np.full(K, 20)
    # Independent prefix calculations use separate direct ratios for
    # every historical role. Compare all 100 prefix ranks in full mode.
    if full:
        x = np.maximum.accumulate(transform(path), axis=0)
        ref = transform(bank)
        cur = x / ref.max(axis=0)
        tallies = np.ones((H, K), int)
        for i, row in enumerate(ref):
            h = (row / np.maximum(x, np.delete(ref, i, axis=0).max(axis=0))).max(axis=1)
            tallies += h[:, None] >= cur
        tallies[x <= 1] = 20
        check(np.all(np.diff(tallies, axis=0) <= 0), "prefix order")
        yes = (tallies == 1).any(axis=1)
        if yes.any():
            u = int(yes.argmax())
            w = int(cur[u].argmax())
            rec = int(np.nanargmax(path[: u + 1, w]))
            check((u, w, rec) == expected, "literal time")
        else:
            check(expected == (H, -1, H), "literal absence")
    for i, row in enumerate(clean(path)):
        event = m.observe(row)
        if event:
            check(
                event.adjusted.p_value is None
                and event.original_score == path[event.record_tick - 1, int(event.address)],
                "score",
            )
            hits.append((event.decision_tick - 1, int(event.address), event.record_tick - 1))
        if i == H - 1 or (full and i in {0, expected[0] - 1, expected[0], H // 2}):
            rr = np.array([int(t.tail * 20) for t in m.evidence().values()])
            if full:
                check(np.array_equal(rr, tallies[i]) and np.all(rr <= previous), "calibrator")
            previous = rr
    check(hits == ([] if expected[0] == H else [expected]), "proposal")
    check(np.array_equal(previous, rank(np.vstack([bank, old.max_score(path)]))), "closed rank")
    return previous


def smoke():
    rng = np.random.default_rng(194013)
    bank = np.zeros((19, K))
    bank[0, 1] = 99
    empty = np.full((H, K), np.nan)
    path = empty.copy()
    path[0, 0] = 9
    path[1, 1] = 9
    path[2, 1] = 10
    for p, expected in [(empty, (H, -1, H)), (path, (2, 0, 0))]:
        a = outcomes(bank, p, p)
        check(all((r == v).all() for r, v in zip(a, expected, strict=True)), "smoke")
        replay(bank, p, expected, full=True)
    b = rng.integers(0, 20, (19, K))
    x = rng.integers(-2, 21, (H, K)).astype(float)
    x[:45] = np.nan
    y = x.copy()
    y[1:20] = 50
    data = outcomes(b, x, y)
    for j in (0, 49, 99):
        c = x.copy()
        c[:, j] = y[:, j]
        replay(b, c, tuple(r[j] for r in data), full=True)
    print("E194 smoke OK", flush=True)


def synthetic(seed):
    rng = np.random.default_rng(seed)
    scales = np.geomspace(1, 100, K)
    x = (rng.exponential(size=(20, H, 1)) + rng.exponential(size=(20, H, K)) - 2) / np.sqrt(2)
    x *= np.sqrt(1 - 0.9**2)
    for i in range(1, H):
        x[:, i] += 0.9 * x[:, i - 1]
    x *= rng.lognormal(0, 0.35, (20, 1, 1)) * scales
    p = np.stack([old.sliding(v) for v in x])
    block = np.stack([old.max_score(r) for r in p])
    info = {}
    for start in (0, 1, 349, 697):
        rows = []
        for i in range(20):
            bank = np.delete(block, i, axis=0)
            q = p[i].copy()
            if start:
                v = x[i, :, :1].copy()
                v[start - 1 : start + 23] += 10 * scales[0]
                q[:, 0] = old.sliding(v)[:, 0]
            direct = tuple(int(r[0]) for r in outcomes(bank, q, q))
            rr = replay(bank, q, direct, full=True)
            j = int(bool(start))
            health = int(rr[j:].min())
            check(health >= rank(np.vstack([bank, old.max_score(q)])[:, j:]).min(), "domination")
            t, w, rec = direct
            rows.append(
                {
                    "role": i + 1,
                    "global": int(rr.min()),
                    "healthy": health,
                    "winner": w + 1,
                    "hour": (t + 1) % (H + 1),
                    "record": (rec + 1) % (H + 1),
                    "hit": bool(start and w == 0 and start <= t + 1 < start + 24),
                }
            )
        for k in range(1, 21):
            check(sum(r["healthy"] <= k for r in rows) <= k, "healthy grid")
        info[str(start)] = {"details": rows, "found": sum(r["hit"] for r in rows)}
        print(seed, start, info[str(start)]["found"], flush=True)
    return info


def packet(t, w, rec):
    return {"hour": ((t + 1) % (H + 1)).tolist(), "winner": (w + 1).tolist(), "record": ((rec + 1) % (H + 1)).tolist()}


def original(paths):
    hist = np.stack([old.max_score(r) for r in paths])
    bank = hist[:B]
    cut = float(bank.max())
    adjusted = [int(rank(np.vstack([np.delete(hist[:20], i, axis=0), hist[i]])).min()) for i in range(20)]
    check(all(sum(q <= k for q in adjusted) <= k for k in range(1, 21)), "finite grid")
    data = {"uniform": adjusted, "original": []}
    for path in paths[B:]:
        t, j = old.rule(path, cut)
        decision = tuple(int(r[0]) for r in outcomes(bank, path, path))
        rr = replay(bank, path, decision, full=True)
        a, b, c = decision
        data["original"].append(
            {
                "pooled": [(t + 1) % (H + 1), j + 1],
                "relative": [(a + 1) % (H + 1), b + 1, (c + 1) % (H + 1)],
                "rank": int(rr.min()),
                "eligible": int(np.isfinite(path).any(axis=0).sum()),
            }
        )
    return data, bank, cut


def fleet(x, labels, archive):
    paths = [old.score(v) for v in x]
    for i, raw in enumerate(x):
        for j in (0, 49, 99):
            np.testing.assert_allclose(paths[i]["ph"][:, j], old.river(raw[:, j]), rtol=0, atol=1e-10, equal_nan=True)
    observed = np.isfinite(x[B:])
    meta = {"labels": labels, "cover": observed.mean(axis=(1, 2)).tolist(), "hours": observed.sum(axis=(1, 2)).tolist()}
    bank = {}
    cut = {}
    for key in rules:
        meta[key], bank[key], cut[key] = original([p[key] for p in paths])
    logs = []
    for k, start, shift in product(range(3), starts, (2, 5)):
        a = start - 1
        z = x[B + k].copy()
        z[a : a + 24] += shift
        alt = old.score(z)
        row = {
            "period": k + 1,
            "start": start,
            "shift": shift,
            "complete": np.isfinite(z[a : a + 24]).all(axis=0).tolist(),
        }
        for key in rules:
            p = paths[B + k][key]
            v = alt[key]
            t, own = old.combined(p, v, cut[key])
            prev = {"time": ((t + 1) % (H + 1)).tolist(), "own": own.tolist()}
            if archive is not None:
                saved = archive[len(logs)]
                check(
                    all(saved[h] == row[h] for h in ("period", "start", "shift", "complete"))
                    and all(saved[key][h] == prev[h] for h in prev),
                    "E193",
                )
            results = outcomes(bank[key], p, v)
            # Monitor one predetermined counterfactual per configuration.
            j = (0, 49, 99)[k]
            if key == "ph":
                np.testing.assert_allclose(v[:, j], old.river(z[:, j]), rtol=0, atol=1e-10, equal_nan=True)
            test = p.copy()
            test[:, j] = v[:, j]
            replay(bank[key], test, tuple(r[j] for r in results), full=False)
            row[key] = {"relative": packet(*results), "pooled": prev}
        logs.append(row)
    meta["coverage_ok"] = min(meta["cover"]) >= 0.9 and min(d["eligible"] for d in meta["sliding"]["original"]) == K
    for key in rules:
        d = meta[key]
        for mode in ("relative", "pooled"):
            d[mode] = {"load": sum(int(r[mode][0] > 0) for r in d["original"])}
            for shift in (2, 5):
                d[mode][str(shift)] = [
                    metrics(d["original"], [r for r in logs if r["start"] == s and r["shift"] == shift], key, mode, s)
                    for s in starts
                ]
    ref = meta["sliding"]["relative"]
    meta["passed"] = meta["coverage_ok"] and ref["load"] == 0 and min(d["found"] for d in ref["5"]) >= 240
    return meta, logs


def metrics(originals, rows, key, mode, start):
    chosen = [r[key][mode] for r in rows]
    if mode == "relative":
        t = np.array([v["hour"] for v in chosen])
        own = np.array([v["winner"] for v in chosen]) == np.arange(1, K + 1)
        rec = np.array([v["record"] for v in chosen])
    else:
        t = np.array([v["time"] for v in chosen])
        own = np.array([v["own"] for v in chosen])
        rec = t
    old_t = np.array([d[mode][0] for d in originals])[:, None]
    old_own = np.array([d[mode][1] for d in originals])[:, None] == np.arange(1, K + 1)
    prior = old_own & (old_t >= start) & (old_t < start + 24)
    timely = own & (t >= start) & (t < start + 24)
    return {
        "n": t.size,
        "found": int(timely.sum()),
        "extra": int((timely & ~prior).sum()),
        "delayed_record": int((t > rec).sum()),
        "delayed_hit": int(((t > rec) & timely).sum()),
        "old_record_hit": int(((rec < start) & timely).sum()),
        "max_gap": int((t - rec).max()),
        "eligible_hits": int((timely & np.array([r["complete"] for r in rows])).sum()),
        "delay": (t[timely] - start + 1).tolist(),
    }


def real(source):
    old.SRC, old.DIGEST = inputs[source]
    try:
        labels, x, scale = old.read()
    except AssertionError as e:
        if str(e) != "no eligible fleet":
            raise
        return {"fleets": [], "passed": False, "reason": str(e)}, []
    n = len(labels) // K
    res = {"fleets": [], "eligible": len(labels), "remainder": labels[K * n :]}
    logs = []
    archive = json.loads((E193 / "results/decisions.json").read_bytes()) if source == "electricity" else None
    if archive is not None:
        check(n == len(archive) == 10, "parks")
    for f in range(n):
        sl = slice(f * K, (f + 1) * K)
        info, log = fleet(x[:, :, sl], labels[sl], None if archive is None else archive[f])
        info["scale"] = scale[sl].tolist()
        res["fleets"].append(info)
        logs.append(log)
        print(
            source,
            f + 1,
            n,
            info["coverage_ok"],
            info["sliding"]["relative"]["load"],
            sum(r["found"] for r in info["sliding"]["relative"]["5"]),
            flush=True,
        )
    res["inspection"] = old.inspect(
        [int(r["relative"][0] > 0) for f in res["fleets"] for r in f["sliding"]["original"]]
    )
    res["passed"] = all(f["passed"] for f in res["fleets"])
    return res, logs


def figure(data):
    fig = Figure(figsize=(10.5, 5.6), layout="constrained")
    axes = fig.subplots(1, 2, sharey=True)
    for ax, source, title in zip(axes, inputs, ("Электричество", "Охлаждённая вода"), strict=True):
        fs = data[source]["fleets"]
        for key, mode, label, color, m in (
            ("sliding", "pooled", "Среднее, общий порог", "#c56a39", "o"),
            ("sliding", "relative", "Среднее, относительный рекорд", "#006e66", "D"),
            ("ph", "relative", "Page–Hinkley, относительный рекорд", "#3a5089", "x"),
        ):
            values = [sum(r["found"] for r in p[key][mode]["5"]) / 15 for p in fs]
            ax.scatter(np.arange(1, len(fs) + 1), values, color=color, marker=m, label=label, s=55)
        if not fs:
            ax.text(0.5, 0.4, "Нет полного парка", ha="center", transform=ax.transAxes)
        ax.axhline(80, ls=":", color="#605779")
        ax.spines[["top", "right"]].set_visible(False)
        ax.set(ylim=(-4, 103), title=title, xlabel="Парк из ста моделей", xticks=range(1, len(fs) + 1))
    axes[0].set_ylabel("Верный адрес за 24 часа, %")
    axes[0].legend(frameon=False, loc="center left")
    fig.suptitle("Импульс +5  ·  среднее по пяти началам и трём периодам")
    fig.savefig(HERE / "report/records.png", dpi=145)


def main():
    parser = argparse.ArgumentParser()
    g = parser.add_mutually_exclusive_group(required=True)
    for opt in ("smoke", "run", "verify"):
        g.add_argument("--" + opt, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    syn = {str(seed): synthetic(seed) for seed in old.SEEDS}
    data = {"synthetic": syn, "active": all(s[str(i)]["found"] > 0 for s in syn.values() for i in (1, 349, 697))}
    logs = {}
    for source in inputs:
        data[source], logs[source] = real(source)
    sets = [{label for f in data[s]["fleets"] for label in f["labels"]} for s in inputs]
    data["overlap"] = sorted(sets[0] & sets[1])
    data["passed"] = data["active"] and all(data[s]["passed"] for s in inputs)
    res = HERE / "results"
    files = {res / "summary.json": encode(data), res / "decisions.json": encode(logs)}
    if args.run:
        res.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        for file, content in files.items():
            file.write_bytes(content)
        figure(data)
    for file, content in files.items():
        check(file.read_bytes().replace(b"\r\n", b"\n") == content, "replay")
    sources = [
        HERE / "README.md",
        Path(__file__),
        E193 / "reproduce.py",
        E193 / "results/decisions.json",
        *[
            CODE / "fleetcal" / (n + ".py")
            for n in ("panel", "relative", "fleet", "run_scan", "online", "detectors", "phases")
        ],
    ]
    manifest = {
        "state": "complete",
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "scipy", "matplotlib", "fleetcal", "river", "pandas")},
        "inputs": {p.name: digest for p, digest in inputs.values()},
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in sources},
        "artifacts": {p.relative_to(HERE).as_posix(): sha(p) for p in [*files, HERE / "report/records.png"]},
    }
    status = res / "status.json"
    if args.run:
        status.write_bytes(encode(manifest))
    check(json.loads(status.read_bytes()) == manifest, "hash")
    print("E194", "verified" if args.verify else "complete", data["active"], data["passed"])


if __name__ == "__main__":
    main()
