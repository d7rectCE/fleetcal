"""Chronological 100-meter fleets with fully observed eligibility masks."""

import argparse
import hashlib
import json
import platform
import sys
from collections import Counter
from fractions import Fraction
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from river.drift import PageHinkley
from scipy.stats import hypergeom

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
from fleetcal.detectors import SLIDEMEAN, WINMEAN, DetectorSpec, path_max
from fleetcal.online import DualBudgetMonitor
from fleetcal.panel import PanelCalibration
from fleetcal.run_scan import InterleavedRunCalibration

SRC = HERE.parent / "E04E-calendar-seasonality/input/electricity_cleaned.csv"
DIGEST = "b01056f4ceec1992ce019297e674d6d6ecd0240e50a2aaeb6f958c65efdc282d"
H, K, FIT, B = 720, 100, 1704, 19
STARTS = (1, 2, 349, 361, 697)
RULES = ("sliding", "ph", "scanned")
SEEDS = (193014, 193114)


def check(test, msg):
    if not test:
        raise AssertionError(msg)


def sha(path):
    if path == SRC:
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()
    s = path.read_bytes()
    if path.suffix in (".py", ".md", ".json"):
        s = s.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        s = s.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(s).hexdigest()


def encode(d):
    return (json.dumps(d, sort_keys=True, allow_nan=False, ensure_ascii=False) + "\n").encode()


def read():
    check(sha(SRC) == DIGEST, "BDG2 input")
    df = pd.read_csv(SRC, index_col=0)
    check(
        pd.DatetimeIndex(pd.to_datetime(df.index)).equals(pd.date_range("2016-01-01", periods=17544, freq="h")), "time"
    )
    check(df.columns.is_unique and FIT + 22 * H == len(df), "timeline")
    # Only the first 1704 hours enter eligibility and fit.
    t = df.iloc[:FIT].to_numpy(dtype=float)
    t = np.log1p(np.where(np.isfinite(t) & (t >= 0), t, np.nan))
    eligible = np.isfinite(t).mean(axis=0) >= 0.95
    idx = np.flatnonzero(eligible)
    x = t[:, idx]
    ok = (np.nanmedian(x, axis=0) > 0) & (np.nanstd(x, axis=0) > 0)
    ok &= np.stack([np.isfinite(x[j::168]).sum(axis=0) for j in range(168)]).min(axis=0) >= 5
    cols = sorted(df.columns[idx[ok]].tolist())
    check(len(cols) >= K, "no eligible fleet")
    x = np.log1p(df[cols].where((df[cols] >= 0) & np.isfinite(df[cols])).to_numpy(dtype=float))
    f = np.stack([np.nanmedian(x[j:FIT:168], axis=0) for j in range(168)])
    check(np.isfinite(f).all(), "weekly")
    residual = x - f[np.arange(len(x)) % 168]
    scale = np.maximum(0.10, 1.4826 * np.nanmedian(np.abs(residual[:FIT]), axis=0))
    check(np.isfinite(scale).all(), "scale")
    return cols, (residual[FIT:] / scale).reshape(22, H, -1), scale


def sliding(x):
    # Return NaN until a complete eligible window exists.
    out = np.full(x.shape, np.nan)
    w = np.lib.stride_tricks.sliding_window_view(x, 12, axis=0)
    out[11:] = np.mean(w, axis=-1)
    return out


def ph(x):
    # Vectorized path for the exact upper detector, including reset after a flag.
    out = np.full(x.shape, np.nan)
    n = np.zeros(x.shape[1], int)
    mean = np.zeros(x.shape[1])
    s = np.zeros(x.shape[1])
    low = np.full(x.shape[1], np.inf)
    for i, raw in enumerate(x):
        valid = np.isfinite(raw)
        n += 1
        val = np.where(valid, np.abs(raw), 0.0)
        mean += (val - mean) / n
        s = 0.9999 * s + (val - mean) - 0.005
        low = np.minimum(low, s)
        z = s - low
        emit = valid & (n >= 10) & (z > 8)
        out[i, emit] = z[emit]
        reset = emit | ~valid
        n[reset] = 0
        mean[reset] = 0.0
        s[reset] = 0.0
        low[reset] = np.inf
    return out


def river(x):
    args = {"min_instances": 10, "delta": 0.005, "alpha": 0.9999, "threshold": 8.0, "mode": "up"}
    det = PageHinkley(**args)
    result = np.full(len(x), np.nan)
    for i, v in enumerate(x):
        if not np.isfinite(v):
            det = PageHinkley(**args)
            continue
        det.update(float(abs(v)))
        if det.drift_detected:
            result[i] = float(det._sum_increase - det._min_increase)
    return result


def score(x):
    return {"sliding": sliding(x), "ph": ph(x), "scanned": (x[0::2] + x[1::2]) / 2}


def max_score(x):
    return np.where(np.isfinite(x), x, -np.inf).max(axis=0)


def clean(x):
    a = x.astype(object)
    a[~np.isfinite(x)] = None
    return a.tolist()


def rule(data, threshold):
    # Zero-based hour and address. The sentinel equals the period length.
    eligible = data > threshold
    if not eligible.any():
        return H, -1
    t = int(np.argmax(eligible.any(axis=1)))
    return t, int(np.nanargmax(data[t]))


def grant(data, threshold):
    mask = data > threshold
    return np.where(mask.any(axis=0), mask.argmax(axis=0), H)


def combined(base, alt, threshold):
    # Column j is the replacement path when only address j has changed.
    first, chosen = rule(base, threshold)
    t = np.full(K, first)
    if first != H:
        other = base.copy()
        other[:, chosen] = np.nan
        t[chosen] = rule(other, threshold)[0]
    own = grant(alt, threshold)
    own_wins = own < t
    for j in np.flatnonzero((own == t) & (t < H)):
        row = base[t[j]].copy()
        row[j] = alt[t[j], j]
        own_wins[j] = np.nanargmax(row) == j
    return np.minimum(t, own), own_wins


def runs(scores, cut):
    good = np.isfinite(scores) & (scores > cut)
    vals = np.zeros_like(good, dtype=np.int16)
    vals[:2] = good[:2]
    for i in range(2, len(good)):
        vals[i] = (vals[i - 2] + 1) * good[i]
    return vals.max(axis=0)


def audit_original(name, bank, original, labels):
    ref = np.stack([max_score(a) for a in bank])
    cut = float(ref.max())
    cal = PanelCalibration(labels, clean(ref), horizon=H, max_alerts=1)
    check(cut == cal.rule.threshold, "panel threshold")
    allmax = [float(a.max()) for a in ref]
    observed = []
    for path in original:
        monitor = cal.monitor()
        for row in clean(path):
            monitor.observe(row)
        log = monitor.result()
        t, j = rule(path, cut)
        proposals = log["proposals"]
        check(
            (not proposals and t == H)
            or (len(proposals) == 1 and proposals[0]["tick"] == t + 1 and proposals[0]["address"] == labels[j]),
            "monitor",
        )
        mx = float(max_score(path).max())
        check(log["fleet"]["rank"] == 1 + int(np.sum(ref.max(axis=1) >= mx)), "closed rank")
        observed.append(
            {
                "decision": proposals,
                "rank": log["fleet"]["rank"],
                "active": int(np.isfinite(path).any(axis=0).sum()),
                "events": int(np.isfinite(path).sum()),
                "maximum": mx if np.isfinite(mx) else None,
            }
        )
    pool = np.array([*allmax, float(max_score(original[0]).max())])
    rank = (pool[:, None] >= pool[None, :]).sum(axis=0)
    check((rank <= 1).sum() <= 1, "finite rank")
    return {
        "threshold": cut if np.isfinite(cut) else None,
        "original": observed,
        "uniform_ranks": rank.tolist(),
        "scores": [x if np.isfinite(x) else None for x in allmax],
    }, cut


def smoke():
    rng = np.random.default_rng(193013)
    x = rng.standard_normal((H, K))
    x[0:120, 0] = np.nan
    x[32:110, 1] = np.nan
    x[300:324, :] += 5
    v = score(x)
    for j in (0, 1, 2):
        np.testing.assert_allclose(v["ph"][:, j], river(x[:, j]), atol=1e-10, rtol=0, equal_nan=True)
    for spec, key in ((SLIDEMEAN, "sliding"), (WINMEAN, "scanned")):
        a = path_max(x[:, 2:6].T, [DetectorSpec(spec, 12 if spec == SLIDEMEAN else 2)])[:, 0]
        np.testing.assert_allclose(a, max_score(v[key][:, 2:6]), rtol=0, atol=1e-12)
    blank = np.full_like(x, np.nan)
    for a, b in [(v["sliding"], v["ph"]), (blank, blank), (x.copy(), x.copy())]:
        if np.isfinite(a[0, 2]) and np.isfinite(b[0, 2]):
            a[0, :] = 9
            b[0, :] = 9
        t, win = combined(a, b, 1.0)
        for j in range(K):
            c = a.copy()
            c[:, j] = b[:, j]
            r, k = rule(c, 1.0)
            check(t[j] == r and win[j] == (j == k), "direct")
    print("E193 smoke OK", flush=True)


def inspect(a):
    s = {}
    n = len(a)
    for seed in SEEDS:
        ix = np.random.default_rng(seed).choice(n, n // 2, replace=False)
        found = int(np.sum(np.array(a)[ix]))
        m = np.arange(n + 1)
        valid = m[(hypergeom.cdf(found, n, m, len(ix)) >= 0.025) & (hypergeom.sf(found - 1, n, m, len(ix)) >= 0.025)]
        s[str(seed)] = {"sample": len(ix), "found": found, "range": [int(valid.min()), int(valid.max())]}
    return s


def fleet(x, labels):
    observed = np.isfinite(x)
    paths = [score(v) for v in x]
    for i, raw in enumerate(x):
        # Direct library replay across all original addresses, including gaps.
        for j in range(K):
            np.testing.assert_allclose(paths[i]["ph"][:, j], river(raw[:, j]), rtol=0, atol=1e-10, equal_nan=True)
    meta = {
        "labels": labels,
        "sites": dict(Counter(name.split("_")[0] for name in labels)),
        "bank_observed": observed[:B].mean(axis=1).tolist(),
        "hours": observed[B:].sum(axis=1).tolist(),
        "measure": observed[B:].mean(axis=(1, 2)).tolist(),
        "no_data": (~observed[B:].any(axis=1)).sum(axis=1).tolist(),
    }
    cuts = {}
    for key in ("sliding", "ph"):
        meta[key], cuts[key] = audit_original(key, [p[key] for p in paths[:B]], [p[key] for p in paths[B:]], labels)
    ref = np.stack([p["scanned"] for p in paths[:B]])
    bank = InterleavedRunCalibration(labels, (clean(q) for q in ref), stride=2)
    cut = np.where(np.isfinite(ref), ref, -np.inf).max(axis=0)
    tails = [bank.tail_at_length(i) for i in range(181)]
    need = next(i for i, v in enumerate(tails) if v <= Fraction(1, 2000))
    plan = DualBudgetMonitor(labels, 3)
    meta["scanned"] = {"need": need, "original": []}
    logs = []
    for k in range(3):
        base = paths[B + k]
        query = base["scanned"]
        emp = bank.evaluate(clean(query))
        lengths = runs(query, cut)
        check(all(emp[a].longest == lengths[j] and emp[a].p_value is None for j, a in enumerate(labels)), "rank scan")
        stepped = plan.close(k + 1, {a: emp[a].tail for a in labels})
        meta["scanned"]["original"].append(
            {
                "run": lengths.tolist(),
                "count": int((lengths >= need).sum()),
                "active": int(np.isfinite(query).any(axis=0).sum()),
                "stepped": sum(int(d.alert) for d in stepped),
            }
        )
        for start, shift in product(STARTS, (2, 5)):
            a = start - 1
            changed = x[B + k].copy()
            changed[a : a + 24] += shift
            v = score(changed)
            row = {
                "period": k + 1,
                "start": start,
                "shift": shift,
                "complete": np.isfinite(changed[a : a + 24]).all(axis=0).tolist(),
            }
            for j in (0, 49, 99):
                np.testing.assert_allclose(v["ph"][:, j], river(changed[:, j]), rtol=0, atol=1e-10, equal_nan=True)
            for key in ("sliding", "ph"):
                t, own = combined(base[key], v[key], cuts[key])
                for j in (0, 49, 99):
                    direct = base[key].copy()
                    direct[:, j] = v[key][:, j]
                    q, w = rule(direct, cuts[key])
                    check(t[j] == q and own[j] == (j == w), "substitution")
                row[key] = {
                    "time": np.where(t == H, 0, t + 1).tolist(),
                    "own": own.tolist(),
                    "window": np.isfinite(v[key][a : a + 24]).any(axis=0).tolist(),
                }
            more = runs(v["scanned"], cut)
            row["scanned"] = {
                "run": more.tolist(),
                "already": (lengths >= need).tolist(),
                "window": np.isfinite(v["scanned"][(a + 1) // 2 : (a + 24) // 2]).any(axis=0).tolist(),
            }
            logs.append(row)
    return meta, logs


def metrics(logs, shift, start, key, need):
    rows = [row for row in logs if row["shift"] == shift and row["start"] == start]
    active = np.array([r[key]["window"] for r in rows])
    result = {
        "n": int(active.size),
        "any_eligible": int(active.sum()),
        "complete": int(sum(sum(r["complete"]) for r in rows)),
    }
    if key == "scanned":
        decisions = np.array([r[key]["run"] for r in rows]) >= need
        prior = np.array([r[key]["already"] for r in rows])
        result.update(found=int(decisions.sum()), already=int(prior.sum()), extra=int((decisions & ~prior).sum()))
    else:
        t = np.array([r[key]["time"] for r in rows])
        own = np.array([r[key]["own"] for r in rows])
        timely = own & (t >= start) & (t < start + 24)
        delay = t[timely] - start + 1
        result.update(
            found=int(timely.sum()),
            before=int(((t > 0) & (t < start)).sum()),
            wrong=int(((t > 0) & ~own).sum()),
            by_close=int((own & (t >= start)).sum()),
            median=int(np.median(delay) * 2) / 2 if len(delay) else None,
        )
    return result


def compute():
    names, x, scales = read()
    total = len(names) // K
    data = {
        "eligible": len(names),
        "remainder": names[total * K :],
        "fleets": [],
        "iid_upper_zero_of_three": 1 - 0.05 ** (1 / 3),
    }
    logs = []
    for f in range(total):
        sl = slice(K * f, K * f + K)
        info, log = fleet(x[:, :, sl], names[sl])
        info["scale"] = scales[sl].tolist()
        info["metrics"] = {
            key: {str(s): [metrics(log, s, a, key, info["scanned"]["need"]) for a in STARTS] for s in (2, 5)}
            for key in RULES
        }
        info["coverage_ok"] = (
            min(info["measure"]) >= 0.9 and min(row["active"] for row in info["sliding"]["original"]) == K
        )
        info["load_ok"] = all(not r["decision"] for r in info["sliding"]["original"])
        info["pulse_ok"] = min(v["found"] for v in info["metrics"]["sliding"]["5"]) >= 240
        data["fleets"].append(info)
        logs.append(log)
        print(f + 1, total, info["coverage_ok"], info["load_ok"], info["pulse_ok"], flush=True)
    alert = [int(bool(x["decision"])) for p in data["fleets"] for x in p["sliding"]["original"]]
    data["inspection"] = inspect(alert)
    data["passed"] = len(logs) >= 2 and all(r["coverage_ok"] and r["load_ok"] and r["pulse_ok"] for r in data["fleets"])
    return data, logs


def figure(data):
    fig = Figure(figsize=(10.5, 5.3), layout="constrained")
    ax = fig.subplots()
    for key, color, label in zip(
        RULES,
        ("#087662", "#a44f28", "#354978"),
        ("Скользящее среднее", "Page–Hinkley", "Поиск серий, закрытие"),
        strict=True,
    ):
        values = [np.mean([r["found"] / r["n"] for r in x["metrics"][key]["5"]]) for x in data["fleets"]]
        ax.plot(np.arange(1, len(values) + 1), np.array(values) * 100, "o-", lw=2, color=color, label=label)
    ax.axhline(80, color="#605779", ls=":", lw=1)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set(
        ylim=(-2, 103),
        ylabel="Доля адресов с решением, %",
        xlabel="Парк из ста моделей",
        xticks=range(1, len(values) + 1),
    )
    ax.set_title("Импульс +5 на 24 часа  ·  среднее по пяти началам и трём периодам")
    ax.legend(loc="best", frameon=False)
    fig.savefig(HERE / "report/fleets.png", dpi=140)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for opt in ("smoke", "run", "verify"):
        group.add_argument("--" + opt, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    data, logs = compute()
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
        *[CODE / "fleetcal" / (n + ".py") for n in ("panel", "phases", "online", "run_scan", "detectors", "fleet")],
    ]
    manifest = {
        "state": "complete",
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "scipy", "matplotlib", "fleetcal", "river", "pandas")},
        "input": DIGEST,
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in sources},
        "artifacts": {p.relative_to(HERE).as_posix(): sha(p) for p in [*files, HERE / "report/fleets.png"]},
    }
    status = res / "status.json"
    if args.run:
        status.write_bytes(encode(manifest))
    check(json.loads(status.read_bytes()) == manifest, "hash")
    print("E193", "verified" if args.verify else "complete", data["passed"])


if __name__ == "__main__":
    main()
