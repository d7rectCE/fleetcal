"""E268. Frozen error transforms before E260. Run from code/."""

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

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results"
PREV = HERE.parent / "E267-group-audit"
sys.path[:0] = [str(CODE), str(PREV), str(HERE.parent / "E263-small-sdwpf")]
import field as old

from fleetcal.error_transform import MODES, ErrorTransform, background
from fleetcal.group_audit import _average, _evidence, _features, _kt, _mle
from fleetcal.small_deadline import SmallDeadlineMonitor

spec = importlib.util.spec_from_file_location("e267_grouped", PREV / "run.py")
grouped = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grouped)

SEEDS = (26811, 26812)
GROUPS = np.arange(100).reshape(5, 20)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(name, data, verify):
    OUT.mkdir(exist_ok=True)
    file = OUT / name
    raw = (json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()
    if verify or file.exists():
        if file.read_bytes() != raw:
            raise ValueError(f"{name} mismatch")
    else:
        with file.open("xb") as f:
            f.write(raw)


def pilot(verify):
    records = []
    for p in (0.02, 0.15, 0.76):
        for threshold in (0.15, 0.06, 0.66):
            value = p * min(1, threshold / p) + (1 - p) * max(0, (threshold - p) / (1 - p))
            assert abs(value - threshold) < 1e-14
            records.append([p, threshold, value])
        rng = np.random.default_rng(26801)
        x = (rng.random(3600) < p).astype(int)
        x[::103] = -1
        e = rng.random(3600)
        v = rng.random(3600)
        for tag in MODES:
            fit = ErrorTransform.fit(x[:1440], e[:1440], tag)
            z = fit.transform(x[1440:], e[1440:], v[1440:], history=x[1434:1440])
            assert np.array_equal(
                z[:336], fit.transform(x[1440:1776], e[1440:1776], v[1440:1776], history=x[1434:1440])
            )
            assert (z[x[1440:] < 0] == -1).all()
            if tag == "disjoint":
                assert not ((z[6:] >= 0) & (z[:-6] >= 0)).any()
    assert translate(np.array([0, 1, 2]), np.tile(np.arange(1, 721) * 2, (3, 1))).tolist() == [0, 2, 4]
    save("pilot.json", records, verify)
    print("pilot ok", flush=True)


def translate(t, clock):
    return np.where(t > 0, clock[np.arange(len(t)), t - 1], 0)


def diagnose(x):
    _, r, floor, bad, code, c = _features(x)
    peer, lag = _evidence(x, code)
    np.fill_diagonal(peer, -np.inf)
    group = np.array([_kt(c[g]).sum() - _mle(c[g].sum(axis=0)).sum() for g in GROUPS])

    def reject(v, n):
        return v > math.log(8 * 2 * 3 * n / 0.05) + 1e-8

    conflicts = reject(np.maximum(peer, peer.T), 9900)
    return {
        "abs_corr": _average(r, GROUPS),
        "floor": floor,
        "incomplete": np.flatnonzero(bad).tolist(),
        "lag": int(reject(lag, 100).sum()),
        "pairs": int(conflicts.sum() // 2),
        "groups": int(reject(group, 5).sum()),
        "max_log": [float(v.max()) for v in (lag, peer, group)],
    }


def data():
    os.environ["UV_OFFLINE"] = "1"
    if not old.src.FILE.exists():
        raise FileNotFoundError(old.src.FILE)
    errors, _ = old.src.data()
    cuts = [pd.Timestamp(d["cut"]) for d in json.loads((old.OLD / "results/periods.json").read_bytes())]
    grid = pd.date_range(cuts[0], cuts[-1] + pd.Timedelta(days=15), freq="10min", inclusive="left")
    base = np.array([v.reindex(grid, fill_value=-1).to_numpy() for v in errors.values()])
    ext = background(base[100:])
    x = base[:100]
    cal = json.loads((HERE.parent / "E262-small-stress/results/cal-0.json").read_bytes())
    assert cal["seed"] == 26221
    rows = json.loads((old.OUT / "rows.json").read_bytes())[1100:]
    frames = []
    for j, dt in enumerate(cuts[11:]):
        cut = grid.get_loc(dt)
        for i, k in enumerate(list(errors)[:100]):
            r = rows[len(frames)]
            ix = np.flatnonzero(x[i, :cut] >= 0)
            half = ix[ix % 12 < 6][-720:]
            ctl = np.flatnonzero(x[i, cut : cut + 2160] >= 0)[:720] + cut
            assert len(half) == 720 and len(ctl) == 720 and half[0] >= 10 * 2160 + 6
            assert r["address"] == k and r["period"] == j + 11 and r["history"] == int(x[i, ix[-720:]].sum())
            frames.append((i, int(ix[-720]), int(half[0]), ctl))
    shifted = np.array(
        [old.stale(errors[k]).reindex(grid).fillna(-1).to_numpy(dtype=np.int8) for k in list(errors)[:100]]
    )
    return x, ext, cal, frames, shifted, rows


def samples(seed, x, ext, frames, shifted):
    rng = np.random.default_rng(seed)
    audit_draws = rng.random((100, 4 * 2160))
    flip = np.random.default_rng(seed - 500).integers(7, size=(2300, 576))[1100:] < 3
    draws = []
    for i, _, start, ctl in frames:
        draws.append(rng.random(ctl[-1] + 1 - start))
    paths, dates, model, flags = [
        np.concatenate(col)[1100:].copy() for col in zip(*list(old.batches(seed - 480, 2, 2300)), strict=True)
    ]
    return audit_draws, flip, draws, (paths, dates, model, flags)


def build(tag, x, ext, frames, shifted, randoms):
    end = 6 * 2160
    stop = 10 * 2160
    fit = [ErrorTransform.fit(row[:end], ext[:end], tag) for row in x]
    audit_draws, flip, draws, _ = randoms
    audit = np.stack(
        [
            m.transform(row[end:stop], ext[end:stop], v, history=row[end - 6 : end])
            for m, row, v in zip(fit, x, audit_draws, strict=True)
        ]
    )
    if tag == "disjoint":
        audit = audit[:, np.arange(audit.shape[1]) % 12 < 6]
    diagnostic = diagnose(audit)
    paths = {k: np.zeros((1200, 1440), np.uint8) for k in ("original", "flip", "day")}
    clock = np.zeros((1200, 720), int)
    before = np.zeros((1200, 3), int)
    for h, (i, start, first, ctl) in enumerate(frames):
        if tag == "disjoint":
            start = first
        sl = slice(start, ctl[-1] + 1)
        source = x[i, sl]
        idx = ctl[144:] - start
        changed = source.copy()
        changed[idx] ^= flip[h].astype(np.int8)
        alt = source.copy()
        delayed = shifted[i, ctl[144:]]
        alt[idx] = np.where(delayed >= 0, delayed, source[idx])
        keep = ctl % 12 < 6 if tag == "disjoint" else np.ones(720, bool)
        n = int(keep.sum())
        clock[h, :n] = np.flatnonzero(keep) + 1
        for j, (key, bits) in enumerate(zip(paths, (source, changed, alt), strict=True)):
            before[h, j] = int(bits[idx[:192]].sum())
            y = fit[i].transform(
                bits, ext[sl], draws[h][start - first :], offset=start, history=x[i, start - 6 : start]
            )
            valid = y[y >= 0]
            assert len(valid) == 720 + n
            paths[key][h, : 720 + n] = valid
    common = 720 + np.min((clock > 0).sum(axis=1))
    assert common > 720
    for v in paths.values():
        np.testing.assert_array_equal(v[:, :720], paths["original"][:, :720])
        same = (clock > 0) & (clock < 145)
        assert np.array_equal(v[:, 720:][same], paths["original"][:, 720:][same])
    if tag == "noise":
        assert all(np.array_equal(v, paths["original"]) for v in paths.values())
    counts = np.array([np.bincount(2 * r[:719] + r[1:720], minlength=4) for r in paths["original"]])
    bank = counts.reshape(60, 20, 4).sum(axis=1).repeat(20, axis=0) - counts
    assert np.all(bank.sum(axis=1) == 19 * 719)
    return diagnostic, paths, bank, clock, before


def timing(t, s):
    return {
        "alerts": int((t > 0).sum()),
        "timely": int(((t >= s) & (t < s + 192)).sum()),
        "early": int(((t > 0) & (t < s)).sum()),
        "late": int((t >= s + 192).sum()),
        "none": int((t == 0).sum()),
    }


def evaluate(tag, seed, inputs, randoms, baseline):
    x, ext, cal, frames, shifted, rows = inputs
    diag, paths, bank, clock, before = build(tag, x, ext, frames, shifted, randoms)
    n = (clock > 0).sum(axis=1)
    window = (clock >= 145) & (clock <= 336)
    test, dates, _, flags = randoms[-1]
    sub, success = grouped.evaluate(test, dates, flags, np.full(1200, 720), bank, cal)
    if tag == "raw":
        assert sub.tolist() == [r[str(seed - 480)]["id"] for r in baseline]
    result = {
        "tag": tag,
        "seed": seed,
        "audit": diag,
        "substitution": timing(sub, dates),
        "window_count": int(window.sum()),
        "archive": {},
    }
    log = {"u_date": dates.tolist(), "u_first": sub.tolist(), "n": n.tolist(), "window": window.sum(axis=1).tolist()}
    for j, (key, y) in enumerate(paths.items()):
        off, ticks = old.e.histories(y)
        flags = old.mask(off, ticks) & (np.arange(720)[None, :] < n[:, None])
        t, _ = grouped.evaluate(y, np.full(1200, 145), flags, n, bank, cal)
        # One complete group for the first cut, through the public package.
        if key == "original":
            histories = {str(k): row[:720] for k, row in enumerate(y[:100])}
            monitor = SmallDeadlineMonitor(histories, [[str(k) for k in g] for g in GROUPS], cal)
            for k in GROUPS[0]:
                decisions = [monitor.update(str(k), h, int(b)) for h, b in enumerate(y[k, 720 : 720 + n[k]], 1)]
                assert [z.tick for z in decisions if z.alert] == ([int(t[k])] if t[k] else [])
                assert [bool(z.flags) for z in decisions] == flags[k, : n[k]].tolist()
        u = translate(t, clock)
        hit = (u >= 145) & (u <= 336)
        if key == "original":
            reference = hit.copy()
        after = (y[:, 720:] * window).sum(axis=1)
        if tag == "raw":
            col = ["raw", f"flip{seed - 26810}", "day"][j]
            assert u.tolist() == [r[col][0] for r in rows] and after.tolist() == [r[col][1] for r in rows]
        result["archive"][key] = {
            **timing(u, 145),
            "new": int((hit & ~reference).sum()),
            "lost": int((~hit & reference).sum()),
            "input_rate": float(before[:, j].sum() / (1200 * 192)),
            "output_rate": float(after.sum() / window.sum()),
        }
        log[key] = {
            "first": u.tolist(),
            "first_retained": t.tolist(),
            "before": before[:, j].tolist(),
            "after": after.tolist(),
            "sha256": hashlib.sha256(y.tobytes()).hexdigest(),
        }
    diag_ok = not diag["incomplete"] and not any(diag[k] for k in ("pairs", "lag", "groups"))
    result["decision"] = (
        "fail"
        if min(int(success.sum()), result["archive"]["flip"]["new"]) < 960
        or any(diag[k] for k in ("pairs", "lag", "groups"))
        else "pass"
        if diag_ok
        else "open"
    )
    return result, log


def run(verify):
    source = json.loads((PREV / "results/manifest.json").read_bytes())
    inputs = dict(source["inputs"])
    for f in [
        HERE / "run.py",
        HERE / "README.md",
        PREV / "run.py",
        PREV / "results/rows.json",
        CODE / "fleetcal/error_transform.py",
        CODE / "fleetcal/small_deadline.py",
        CODE / "fleetcal/deadline.py",
    ]:
        inputs[f.relative_to(CODE).as_posix()] = sha(f)
    for f, h in inputs.items():
        assert sha(CODE / f) == h, f
    data0 = data()
    x, ext, _, frames, shifted, _ = data0
    base = json.loads((PREV / "results/rows.json").read_bytes())
    summary = []
    files = ["pilot.json"]
    for seed in SEEDS:
        randoms = samples(seed, x, ext, frames, shifted)
        for tag in MODES:
            name = f"{tag}-{seed}.json"
            result, log = evaluate(tag, seed, data0, randoms, base)
            save(name, {"result": result, "log": log}, verify)
            files.append(name)
            summary.append(result)
            a = result["audit"]
            print(
                seed,
                tag,
                a["lag"],
                a["pairs"],
                result["substitution"]["timely"],
                result["archive"]["original"]["alerts"],
                result["archive"]["flip"]["new"],
                result["archive"]["day"]["new"],
                flush=True,
            )
    save("summary.json", summary, verify)
    files.append("summary.json")
    save("manifest.json", {"status": "complete", "inputs": inputs, "outputs": {f: sha(OUT / f) for f in files}}, verify)
    print("verified" if verify else "complete", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group(required=True)
    for what in ("pilot", "main", "verify"):
        group.add_argument("--" + what, action="store_true")
    args = p.parse_args()
    pilot(args.verify)
    if not args.pilot:
        run(args.verify)
