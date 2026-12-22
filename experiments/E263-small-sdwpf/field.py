"""Paired replay and substitution of peer histories, without fitting to SDWPF."""

import argparse
import hashlib
import importlib.util
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E253-sdwpf"
OUT = HERE / "results"
sys.path.insert(0, str(HERE.parent / "E260-small-deadline"))
from calibration import index
from kernel import batches, e, mask, mle, scores, select
from locked import LOG, PARAM, WEIGHTS

from fleetcal.small_deadline import SmallDeadlineMonitor

spec = importlib.util.spec_from_file_location("sdwpf", OLD / "run.py")
src = importlib.util.module_from_spec(spec)
spec.loader.exec_module(src)


def save(name, obj, verify):
    f = OUT / name
    blob = (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()
    if verify:
        assert f.read_bytes() == blob, name
    else:
        OUT.mkdir(exist_ok=True)
        with f.open("xb") as dest:
            dest.write(blob)


def stale(b):
    h = b.astype(float)
    y = h.copy()
    for j in range(1, 24):
        y += h.shift(freq=f"{j}h").reindex(h.index)
    return y % 2


@njit
def gates(x, flags, bank, s, n, weights, log, params):
    steps = np.zeros((len(x), 4), np.uint8)
    for i, path in enumerate(x):
        z = scores(path, 720, 192, weights[0])
        v = bank[i].copy()
        for j in range(1, 720 + min(n[i], s[i] + 191)):
            v[2 * path[j - 1] + path[j]] += 1
            t = j - 720
            if t < s[i] - 1 or not flags[i, t]:
                continue
            steps[i, 0] = 1
            n0, n1 = v[0] + v[1], v[2] + v[3]
            if not n0 or not n1 or n1 > 0.3 * (n0 + n1) or not (0.03 <= v[1] / n0 <= 0.10 and 0.50 <= v[3] / n1 <= 0.8):
                continue
            steps[i, 1] = 1
            prof = mle(v[0], v[1], 0.06) + mle(v[2], v[3], 0.66)
            if prof - math.log(z[t, 0]) > math.log(params[0, 4]):
                continue
            steps[i, 2] = 1
            linear = 0.0
            for k in range(4):
                linear += log[k] * v[k]
            if z[t, 2] * math.exp(-linear - params[0, 2] * prof) >= params[0, 3]:
                steps[i, 3] = 1
    return steps


def evaluate(x, bank, s, n, flags, cal):
    r = select(x, flags, bank, WEIGHTS, PARAM, LOG)[:, 0]
    funnel = gates(x, flags, bank, s, n, WEIGHTS, LOG, PARAM)
    b = index(r)
    accept = (b >= 0) & (np.array(cal["tail"])[b] <= 0.0005) & (r[:, 0] <= n)
    t = np.where(accept, r[:, 0], 0).astype(int)
    ok = (t >= s) & (t < s + 192)
    assert np.all(funnel[ok, 3])
    return t, ok, funnel


def pilot(verify=False):
    ix = pd.date_range("2021-01-01", periods=180, freq="10min")
    y = pd.Series(np.arange(len(ix)) % 7 < 3, index=ix, dtype=int)
    b = (y != y.shift(6)).astype(int).iloc[6:]
    test = stale(b)
    assert np.array_equal(test.iloc[-36:], (y != y.shift(144)).iloc[-36:])
    assert np.isnan(stale(b.drop(ix[102])).loc[ix[150]])
    x, s, bank, flags = next(batches(26301, 2, 60))
    t, hits, f = evaluate(x, bank, s, np.full(60, 720), flags, {"tail": [0.0004] * 16})
    assert np.all(f[:, :-1] >= f[:, 1:])
    assert np.all(t[hits] >= s[hits])
    src.tiny()
    save("pilot.json", [int(hits.sum()), f.sum(axis=0).tolist()], verify)
    print("pilot", hits.sum(), f.sum(axis=0), flush=True)


def aggregate(t, ok, f, s):
    return {
        "alerts": int((t > 0).sum()),
        "timely": int(ok.sum()),
        "early": int(((t > 0) & (t < s)).sum()),
        "late": int((t >= s + 192).sum()),
        "none": int((t == 0).sum()),
        "funnel": f.sum(axis=0).tolist(),
    }


def run(verify):
    os.environ["UV_OFFLINE"] = "1"
    assert src.FILE.exists()
    cal = json.loads((HERE.parent / "E262-small-stress/results/cal-0.json").read_bytes())
    assert cal["seed"] == 26221
    errors, meta = src.data()
    periods = json.loads((OLD / "results/periods.json").read_bytes())
    names = list(errors)[:100]
    groups = [names[k : k + 20] for k in range(0, 100, 20)]
    lag = {key: stale(errors[key]) for key in names}
    rows = []
    profiles = []
    controls = []
    for p, item in enumerate(periods):
        cut = pd.Timestamp(item["cut"])
        ref = {k: errors[k].loc[errors[k].index < cut].tail(720) for k in names}
        for g, group in enumerate(groups):
            sub = {k: ref[k] for k in group}
            corr = pd.DataFrame(sub).corr(min_periods=2).to_numpy()[np.triu_indices(len(group), 1)]
            d = {"pairs": int(np.isfinite(corr).sum()), "correlation": float(np.nanmean(corr))}
            cnt = np.array([np.bincount(v.values[:-1] * 2 + v.values[1:], minlength=4) for v in sub.values()])
            nn = cnt.reshape(-1, 2, 2)
            rates = nn[:, :, 1] / np.maximum(nn.sum(axis=2), 1)
            rates[nn.sum(axis=2) == 0] = np.nan
            d["transition_quartiles"] = np.nanquantile(rates, [0.25, 0.5, 0.75], axis=0).tolist()
            profiles.append({"period": p, "group": g, **d, "counts": cnt.sum(axis=0).tolist()})
            for k, own in zip(group, cnt, strict=True):
                b = errors[k]
                ctl = b[(b.index >= cut) & (b.index < cut + pd.Timedelta(days=15))].head(720)
                previous = item["rows"][k]
                assert int(ref[k].sum()) == previous["history_ones"] and len(ctl) == previous["observations"]
                assert ref[k].index[-1] < ctl.index[0]
                delayed = lag[k].reindex(ctl.index)
                raw = ctl.to_numpy()
                row = {
                    "period": p,
                    "address": k,
                    "n": len(ctl),
                    "history": int(ref[k].sum()),
                    "missing_lags": int(delayed.iloc[144:336].isna().sum()),
                }
                controls.append((ref[k].values, raw, delayed.fillna(ctl).to_numpy(), cnt.sum(axis=0) - own))
                rows.append(row)
    count = len(rows)
    n = np.array([r["n"] for r in rows])
    s = np.full(count, 145)
    x = np.zeros((count, 1440), np.uint8)
    delayed = np.zeros((count, 720), np.uint8)
    bank = np.empty((count, 4), int)
    for i, (ref, raw, change, b) in enumerate(controls):
        x[i, :720] = ref
        x[i, 720 : 720 + len(raw)] = raw
        delayed[i, : len(change)] = change
        bank[i] = b
    report = {
        "source_md5": meta["md5"],
        "n": count,
        "full": int(sum(n == 720)),
        "full_window": int(sum(n >= 336)),
        "groups": len(profiles),
        "mean_corr": float(np.mean([d["correlation"] for d in profiles])),
        "missing_lags": sum(r["missing_lags"] for r in rows),
        "window_ticks": int(np.clip(n - 144, 0, 192).sum()),
        "cal_seed": cal["seed"],
        "archive": {},
        "swap": {},
    }
    for j, tag in enumerate(["raw", "day", "flip1", "flip2"]):
        y = x.copy()
        if j == 1:
            y[:, 864:] = delayed[:, 144:]
        if j >= 2:
            flip = np.random.default_rng(26309 + j).integers(7, size=(count, 576)) < 3
            y[:, 864:] ^= flip.astype(np.uint8)
        off, ticks = e.histories(y)
        flags = mask(off, ticks) & (np.arange(720)[None, :] < n[:, None])
        t, hits, f = evaluate(y, bank, s, n, flags, cal)
        if not j:
            raw_hits = hits.copy()
        assert np.all(t <= n)
        strong = np.zeros(count, bool)
        num = 0
        for i, row in enumerate(rows):
            errors_in = int(y[i, 864 : 720 + min(n[i], 336)].sum())
            num += errors_in
            strong[i] = row["history"] <= 108 and errors_in >= 87 and n[i] >= 336
            row[tag] = [int(t[i]), errors_in, *f[i].tolist()]
        mon = SmallDeadlineMonitor({k: y[h, :720] for h, k in enumerate(names)}, groups, cal)
        for h, k in enumerate(groups[0]):
            log = [mon.update(k, l + 1, int(bit)) for l, bit in enumerate(y[h, 720 : 720 + n[h]])]
            assert [v.tick for v in log if v.alert] == ([t[h]] if t[h] else [])
            assert np.array_equal([bool(v.flags) for v in log], flags[h, : n[h]])
        report["archive"][tag] = {
            **aggregate(t, hits, f, s),
            "strong": int(strong.sum()),
            "strong_hits": int(sum(strong & hits)),
            "new": int(sum(hits & ~raw_hits)),
            "errors": num,
        }
        print(tag, report["archive"][tag], flush=True)
    labels = json.loads((OLD / "results/labels.json").read_bytes())
    by_cut = {p["cut"]: i for i, p in enumerate(periods)}
    mapping = {(r["period"], r["address"]): r for r in rows}
    statuses = []
    for label in labels:
        row = mapping[by_cut[label["period"]], label["address"]]
        s0 = label["s"]
        h = by_cut[label["period"]] * 100 + names.index(label["address"])
        assert int(x[h, 719 + s0 : 720 + min(s0 + 191, n[h])].sum()) == label["errors"]
        status = src.verdict(row["raw"][0] or None, s0)
        statuses.append((label["period"], label["strong"], status))
    strong = [r for r in statuses if r[1]]
    report["natural"] = {
        "labels": len(labels),
        "success": sum(r[2] == "success" for r in statuses),
        "strong": len(strong),
        "strong_periods": len({r[0] for r in strong}),
        "strong_hits": sum(r[2] == "success" for r in strong),
    }
    report["natural"]["verdict"] = (
        "open"
        if report["natural"]["strong_periods"] < 5
        else ("pass" if report["natural"]["strong_hits"] >= 0.8 * len(strong) else "fail")
    )
    for seed in [26331, 26332]:
        data = list(batches(seed, 2, count))
        path, dates, model, flags = [np.concatenate(col) for col in zip(*data, strict=True)]
        entry = {}
        for tag, hist in [("model", model), ("real", bank)]:
            t, hit, f = evaluate(path, hist, dates, np.full(count, 720), flags, cal)
            entry[tag] = aggregate(t, hit, f, dates)
            if tag == "model":
                base = hit.copy()
            for i, row in enumerate(rows):
                row[f"{seed}-{tag}"] = [int(dates[i]), int(t[i]), *f[i].tolist()]
        entry.update(lost=int((base & ~hit).sum()), gained=int((hit & ~base).sum()))
        report["swap"][str(seed)] = entry
        print(seed, entry, flush=True)
    report["swap_pass"] = all(a["real"]["timely"] >= count * 0.8 for a in report["swap"].values())
    report["input_sha256"] = hashlib.sha256(x.tobytes() + bank.tobytes()).hexdigest()
    for name, obj in [("profiles", profiles), ("rows", rows), ("summary", report)]:
        save(name + ".json", obj, verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    for tag in ("pilot", "main", "verify", "archive"):
        g.add_argument("--" + tag, action="store_true")
    a = p.parse_args()
    if not a.archive:
        pilot(a.verify)
    if not a.pilot:
        run(a.verify)
