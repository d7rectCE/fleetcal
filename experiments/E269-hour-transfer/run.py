"""E269. Frozen selection of seasonal history and checks of E260."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results"
PRE = HERE.parent / "E268-preprocess"
sys.path[:0] = [str(HERE), str(CODE), str(HERE.parent / "E263-small-sdwpf")]
import field as old
import sources

from fleetcal.error_transform import ErrorTransform, background
from fleetcal.hour_match import MODES, choose, fit_tables, freeze, predict

SEEDS = 26811, 26812
HOURS = ("s145", "00", "06", "12", "18")
SETS = ("sdwpf", "bdg2", "dwd")


def save(name, obj, verify):
    OUT.mkdir(exist_ok=True)
    file = OUT / name
    data = (json.dumps(obj, indent=1, allow_nan=False, ensure_ascii=False) + "\n").encode()
    if verify or file.exists():
        if file.read_bytes() != data:
            raise ValueError(f"{name} mismatch")
    else:
        with file.open("xb") as f:
            f.write(data)


def encode(x, p, v):
    u = np.where(x == 1, p * v, p + (1 - p) * v)
    observed = x >= 0
    z = u[observed]
    reset = (z < 0.06) | (z >= 0.66)
    reset[0] = True
    state = z < 0.06
    state[0] = z[0] < 0.15
    return state[np.maximum.accumulate(np.where(reset, np.arange(z.size), 0))].astype(np.uint8)


def pilot(verify):
    daily = np.full((60, 24, 4), 0.2)
    daily[:46, 0, 1] = 0.1
    daily[46:, 0, 1] = 0.3
    daily[:45, 1, 1] = 0.1
    daily[45:, 1, 1] = 0.3
    chosen = choose(daily, MODES[:4])
    assert [r["selected"] for r in chosen[:3]] == ["hour", "full", "full"]
    rng = np.random.default_rng(26901)
    x = rng.integers(-1, 2, 2500, dtype=np.int8)
    e = rng.random(2500)
    h = np.arange(len(x)) % 24
    v = rng.random(1500)
    tables = fit_tables(x[:1000], e[:1000], h[:1000])
    model = ErrorTransform.fit(x[:1000], e[:1000])
    assert np.array_equal(tables["full"][0, 0], model.probabilities)
    p = predict(tables["full"], x[1000:], e[1000:], h[1000:] // 2, h[1000:], x[994:1000])
    z = encode(x[1000:], p, v)
    y = model.transform(x[1000:], e[1000:], v, history=x[994:1000])
    assert np.array_equal(z, y[y >= 0])
    save("pilot.json", {"selected": [r["selected"] for r in chosen[:3]], "checked": len(z)}, verify)
    print("pilot ok", flush=True)


def fit(data):
    all_x, grid, names, begin, start, width, f, digests = data
    x = all_x[:100]
    ext = background(all_x[100:])
    end = begin + 90 * 24 * f
    stop = end + 60 * 24 * f
    assert stop < start
    hour = grid.hour.to_numpy(dtype=np.int16)
    month = grid.month.to_numpy(dtype=np.int16) - 1
    annual = grid[0].year == 2020
    labels = MODES if annual else MODES[:4]
    if annual:
        n = grid.get_loc("2025-01-01 00:00")
        phase = grid[:n].dayofyear.to_numpy(dtype=int) - 1
        phase -= grid[:n].is_leap_year & (phase >= 59)
    vals = np.zeros((len(labels), 60, 24))
    seen = (x[:, end:stop] >= 0).reshape(100, 60, 24, f).sum(axis=(0, 3))
    assert np.array_equal(hour[end:stop], np.tile(np.arange(24).repeat(f), 60))
    tables = []
    for row in x:
        past = (row[:n], ext[:n], hour[:n], phase) if annual else None
        t = fit_tables(row[begin:end], ext[begin:end], hour[begin:end], past)
        tables.append(t)
        y = row[end:stop]
        for j, key in enumerate(labels):
            p = predict(t[key], y, ext[end:stop], month[end:stop], hour[end:stop], row[end - 6 : end])
            vals[j] += np.where(y >= 0, (y - p) ** 2, 0.0).reshape(60, 24, f).sum(axis=2)
    d = np.where(seen >= 90 * f, vals / np.maximum(seen, 1), np.nan)
    dec = choose(d.transpose(1, 2, 0), labels)
    for t in tables:
        t["adaptive"] = freeze(t, dec)
    frames = []
    brier = {key: np.zeros(24) for key in tables[0]}
    exposure = np.zeros(24, int)
    for g in range(12):
        cut = start + g * width
        assert cut + width <= len(grid)
        for i, k in enumerate(names[:100]):
            ref = np.flatnonzero(x[i, stop:cut] >= 0) + stop
            ctl = np.flatnonzero(x[i, cut : cut + width] >= 0)[:720] + cut
            if len(ctl):
                sl = slice(cut, ctl[-1] + 1)
                exposure += np.bincount(hour[ctl], minlength=24)
                for key, t in tables[i].items():
                    p = predict(t, x[i, sl], ext[sl], month[sl], hour[sl], x[i, cut - 6 : cut])
                    brier[key] += np.bincount(hour[ctl], weights=(x[i, ctl] - p[ctl - cut]) ** 2, minlength=24)
            target = [145] + [int(np.searchsorted(ctl, cut + 144 + h * f)) + 1 for h in range(0, 24, 6)]
            frames.append((i, int(ref[-720]) if len(ref) >= 720 else -1, ctl, target))
    eligible = np.repeat(np.array([a >= 0 for _, a, _, _ in frames]).reshape(-1, 20).all(axis=1), 20)
    nctl = np.array([len(c) for _, _, c, _ in frames])
    summary = {
        "sources": digests,
        "names": names,
        "selection": dec,
        "actual_start": str(grid[start]),
        "first_audit": str(grid[end]),
        "last_audit": str(grid[stop - 1]),
        "first_ref": str(grid[min(a for _, a, _, _ in frames if a >= 0)]),
        "cuts": [str(grid[start + i * width]) for i in range(12)],
        "eligible": int(eligible.sum()),
        "complete": int(((nctl == 720) & eligible).sum()),
        "nctl": nctl.tolist(),
        "available": eligible.tolist(),
        "hour_count": exposure.tolist(),
        "brier": {k: float(v.sum() / exposure.sum()) for k, v in brier.items()},
        "brier_by_hour": {k: (v / np.maximum(1, exposure)).tolist() for k, v in brier.items()},
    }
    return summary, (x, ext, month, hour, names[:100], frames, tables, eligible, nctl)


def inputs_for(fit_data, key, seed):
    x, ext, month, hour, names, frames, tables, eligible, _nctl = fit_data
    flip = np.random.default_rng(seed - 500).integers(7, size=(2300, 576))[1100:] < 3
    # For delayed starts truncate the common flip vector. For earlier starts
    # on incomplete streams, use a separate preassigned extension.
    extra = np.random.default_rng([seed, 269]).integers(7, size=(1200, 144)) < 3
    masks = np.hstack((flip, extra))
    paths = np.zeros((6, 1200, 1440), np.uint8)
    onset = np.array([s for _, _, _, s in frames]).T
    for h, (i, start, ctl, targets) in enumerate(frames):
        if not eligible[h]:
            continue
        model = tables[i][key]
        last = int(ctl[-1]) if len(ctl) else int(np.flatnonzero(x[i, start:] >= 0)[719] + start)
        sl = slice(start, last + 1)
        draws = np.random.default_rng([100 * seed + 11 + h // 100, sorted(names).index(names[i])]).random(
            last + 1 - start
        )
        for j, s in enumerate([len(ctl) + 1, *targets]):
            row = x[i, sl].copy()
            idx = ctl[s - 1 :] - start
            row[idx] ^= masks[h, : len(idx)].astype(np.int8)
            p = predict(model, row, ext[sl], month[sl], hour[sl], x[i, start - 6 : start])
            y = encode(row, p, draws)
            assert len(y) == 720 + len(ctl)
            paths[j, h, : len(y)] = y
            if j:
                assert np.array_equal(y[: 719 + s], paths[0, h, : min(len(y), 719 + s)])
    ref = paths[0, :, :720]
    cnt = np.array([np.bincount(2 * r[:-1] + r[1:], minlength=4) for r in ref])
    bank = cnt.reshape(60, 20, 4).sum(axis=1).repeat(20, axis=0) - cnt
    return paths, onset, bank


def scan(y, bank, n, s, cal, flags=None, gate=False):
    if flags is None:
        off, events = old.e.histories(y)
        flags = old.mask(off, events)
    flags = flags & (np.arange(720)[None, :] < n[:, None])
    result = old.select(y, flags, bank, old.WEIGHTS, old.PARAM, old.LOG)[:, 0]
    b = old.index(result)
    t = np.where((b >= 0) & (np.array(cal["tail"])[b] <= 0.0005), result[:, 0], 0).astype(int)
    assert (t <= n).all()
    hit = (t >= s) & (t < s + 192)
    stage = None
    if gate:
        stage = old.gates(y, flags, bank, s, n, old.WEIGHTS, old.LOG, old.PARAM)
        assert np.all(stage[hit].all(axis=1))
    return t, hit, stage


def measure(dataset, fit_data, key, seed, u, cal):
    _x, _ext, _month, _hour, _names, _frames, _tables, eligible, nctl = fit_data
    paths, onset, bank = inputs_for(fit_data, key, seed)
    n = nctl * eligible
    ref_first = scan(paths[0], bank, n, onset[0], cal)[0]
    result = {"r": int((ref_first > 0).sum()), "first": ref_first.tolist(), "events": {}}

    def block(v):
        return v.reshape(12, 100).sum(axis=1).tolist()

    for j, k in enumerate([*HOURS, "U"]):
        if k == "U":
            y, s, flags = u
            counts = 720 * eligible
        else:
            y, s, flags = paths[j + 1], onset[j], None
            counts = n
        t, hit, gate = scan(y, bank, counts, s, cal, flags, k in ("s145", "U"))
        new = hit & ~((ref_first >= s) & (ref_first < s + 192)) if k != "U" else hit
        r = {
            "s": s.tolist(),
            "first": t.tolist(),
            "hit": int(hit.sum()),
            "new": int(new.sum()),
            "by_cut": block(new),
            "lost": int(((ref_first >= s) & (ref_first < s + 192) & ~hit).sum()) if k != "U" else None,
            "complete": int((counts >= s + 191).sum()),
            "early": int(((t > 0) & (t < s)).sum()),
            "late": int((t >= s + 192).sum()),
            "none": int((t == 0).sum()),
        }
        if gate is not None:
            r["gates"] = [block(col) for col in gate.T]
            r["by_cut_hits"] = block(hit)
            r["gates_per_row"] = gate.sum(axis=1).tolist()
        result["events"][k] = r
    if dataset == "sdwpf" and key == "full":
        base = json.loads((PRE / "results" / f"stream-{seed}.json").read_bytes())["log"]
        assert result["first"] == base["original"]["first"]
        assert result["events"]["s145"]["first"] == base["flip"]["first"]
        assert result["events"]["U"]["first"] == base["u_first"]
    return result


def main(selected, verify):
    os.environ["UV_OFFLINE"] = "1"
    if not old.src.FILE.exists():
        raise FileNotFoundError(old.src.FILE)
    cal = json.loads((HERE.parent / "E262-small-stress/results/cal-0.json").read_bytes())
    assert cal["seed"] == 26221
    u = {}
    for seed in SEEDS:
        paths, dates, _, flags = [
            np.concatenate(col)[1100:].copy() for col in zip(*list(old.batches(seed - 480, 2, 2300)), strict=True)
        ]
        u[seed] = paths, dates, flags
    for dataset in selected:
        print(dataset, "reading", flush=True)
        data = {"sdwpf": lambda: sources.wind(old), "bdg2": sources.buildings, "dwd": sources.stations}[dataset]()
        summary, fit_data = fit(data)
        chosen = [(v["hour"], v["selected"]) for v in summary["selection"] if v["selected"] != "full"]
        print(dataset, "hours", chosen, "covered", summary["eligible"], "Brier", summary["brier"], flush=True)
        save(dataset + ".json", summary, verify)
        for seed in SEEDS:
            out = {}
            for key in ["full", "adaptive"]:
                if key == "adaptive" and not chosen:
                    out[key] = out["full"]
                else:
                    out[key] = measure(dataset, fit_data, key, seed, u[seed], cal)
                print(dataset, seed, key, out[key]["r"], [v["new"] for v in out[key]["events"].values()], flush=True)
            save(f"{dataset}-{seed}.json", out, verify)
    if tuple(selected) == SETS:
        files = [OUT / "pilot.json", *[OUT / f"{k}{suffix}.json" for k in SETS for suffix in ("", "-26811", "-26812")]]
        original = json.loads((PRE / "results/manifest.json").read_bytes())["inputs"]
        for k, v in original.items():
            assert sources.sha(CODE / k) == v, k
        for path in [
            HERE / "README.md",
            *sorted(HERE.glob("*.py")),
            CODE / "fleetcal/hour_match.py",
            PRE / "results/stream-26811.json",
            PRE / "results/stream-26812.json",
        ]:
            if path.name != "publish.py":
                original[path.relative_to(CODE).as_posix()] = sources.sha(path)
        save(
            "manifest.json",
            {"status": "complete", "inputs": original, "outputs": {f.name: sources.sha(f) for f in files}},
            verify,
        )
    print("verified" if verify else "complete", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    for k in ("pilot", "main", "verify"):
        g.add_argument("--" + k, action="store_true")
    p.add_argument("--only", choices=SETS)
    args = p.parse_args()
    pilot(args.verify)
    if not args.pilot:
        main([args.only] if args.only else SETS, args.verify)
