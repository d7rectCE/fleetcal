"""Frozen replay of measured forecast loss, without fitting new detector parameters."""

import argparse
import hashlib
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import river
from river import drift
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from fleetcal.mae_tolerance import MAETolerance


def folder(i):
    return next(HERE.parent.glob(f"E{i}-*"))


def load(i):
    return runpy.run_path(str(folder(i) / "replay.py"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def first(mask):
    return np.where(mask.any(axis=-1), mask.argmax(axis=-1) + 1, 0)


def bound(h, n, level=0.05):
    return 1.0 if h == n else float(beta.ppf(1 - level, h + 1, n - h))


def model():
    data = {}
    for prefix in ("", "alt_"):
        z = [np.load(folder(148) / f"results/cohort-{c}.npz") for c in range(2)]

        def col(key, z=z, prefix=prefix):
            return np.concatenate([a[prefix + key] for a in z])

        x = col("query_mae")
        n = len(x)
        assert x.shape == (1000 if prefix else 16000, 30)
        native = x > col("upper")[:, None]
        policies = {"native": native, "E148": native & (x > col("bank_flags_max").max(axis=1)[:, None])}
        for delta in [0, 0.25] if prefix else [0]:
            threshold = col("bank_mae_mean_max") + delta
            allowed = x.cumsum(axis=1) > 30 * threshold[:, None]
            closed = np.zeros_like(allowed)
            closed[:, -1] = x.mean(axis=1) > threshold
            assert np.array_equal(allowed.any(axis=1), closed.any(axis=1))
            for key, mask in [("early", allowed), ("flag", allowed & native), ("close", closed)]:
                policies[f"{key}_{delta}"] = mask
        for key, mask in policies.items():
            ticks = first(mask) * 24
            if key.startswith("flag") or key == "E148":
                assert not (mask & ~native).any()
            item = data.setdefault(key, {})
            if prefix:
                good = ticks[ticks > 360]
                count = len(good)
                item.update(
                    hits=count,
                    before=int(((ticks > 0) & (ticks <= 360)).sum()),
                    missed=int((ticks == 0).sum()),
                    median_hours=float(np.median(good) - 361) if count else None,
                    interval=[1 - bound(n - count, n, 0.025), bound(count, n, 0.025)],
                )
            else:
                h = int((ticks > 0).sum())
                item.update(false=h, EV=10 * h / n, upper=10 * bound(h, n))
        for a in z:
            a.close()
    assert data["native"]["false"] == 3656 and data["E148"]["false"] == 65
    assert data["close_0"]["hits"] == 899 and data["close_0"]["false"] == 47
    for name in ["flag_0", "early_0", "close_0", "E148"]:
        item = data[name]
        ref = data["native"]
        review_saved = 0.99 * (ref["EV"] - item["EV"]) / 10 + 0.01 * (item["missed"] - ref["missed"]) / 1000
        lost = 0.01 * (ref["hits"] - item["hits"]) / 1000
        item["review_saved_per_address"] = review_saved
        item["extra_missed_per_address"] = lost
        item["miss_review_ratio_break_even"] = review_saved / lost if lost > 0 else None
    return data


def detectors(row, center, scale):
    ph, ad, dd = drift.PageHinkley(), drift.ADWIN(), drift.binary.DDM()
    flags = []
    s = 0.0
    for value in row:
        ph.update(float(value))
        ad.update(float(value))
        dd.update(int(value > 1))
        s = max(0.0, s + (value - center) / scale - 0.25)
        flags.append([ph.drift_detected, ad.drift_detected, dd.drift_detected, s > 5])
        if s > 5:
            s = 0.0
    return np.asarray(flags, dtype=bool).T


def hydraulic():
    src = load(69)
    _, rows, v = src["load"]()
    saved = np.load(folder(69) / "results/paths.npz")
    np.testing.assert_array_equal(rows, saved["source_rows"])
    out = []
    for seed in [76901, 76902]:
        fit, idx = saved[f"fit_{seed}"], saved[f"targets_{seed}"]
        y = np.abs(v - saved[f"forecasts_{seed}"][:, None, None, None, :])
        np.testing.assert_allclose(y[:, :, :, idx].mean(axis=-1), saved[f"mae_{seed}"])
        for m in range(2):
            train = y[m, 0, 0, fit]
            center, scale = train.mean(), train.std()
            assert scale > 0
            bank = y[m, 0, 0, idx].mean(axis=-1)
            for rep in [0, 1]:
                base = y[m, rep, 0, idx].mean(axis=-1)
                for lev, cooling in enumerate([100, 3, 20]):
                    x = y[m, rep, lev, idx]
                    flags = np.array([detectors(r, center, scale) for r in x])
                    targets = x.mean(axis=-1) >= np.maximum(1.5 * base, base + 1)
                    if lev:
                        assert targets.all()
                    for delta in (0, 1):
                        allowed = np.zeros_like(x, dtype=bool)
                        for j, path in enumerate(x):
                            b = np.delete(bank, j)
                            rule = MAETolerance({"reference": b}, horizon=60, minimum=10, quota="1/40", tolerance=delta)
                            allowed[j] = [rule.update(t, flag=True)["confirmed"] for t in path]
                            assert bool(allowed[j].any()) == bool(path.mean() > b.max() + delta)
                        if delta == 0:
                            np.testing.assert_array_equal(
                                allowed.any(axis=1), saved[f"end_alarms_{seed}"][m, rep, lev] > 0
                            )
                        for i, key in enumerate(["PH", "ADWIN", "DDM", "CUSUM", "close", "early"]):
                            f = (
                                flags[:, i]
                                if i < 4
                                else np.broadcast_to(np.arange(60) == 59 if i == 4 else np.arange(60) >= 9, x.shape)
                            )
                            raw = first(f)
                            action = first(allowed & f)
                            assert np.all(f[action > 0, action[action > 0] - 1])
                            out.append(
                                {
                                    "seed": seed,
                                    "sensor": m + 1,
                                    "repeat": rep,
                                    "cooling": cooling,
                                    "delta": delta,
                                    "source": key,
                                    "opportunities": int((raw > 0).sum()) if i < 4 else None,
                                    "at_first": int(((raw > 0) & (raw == action)).sum()) if i < 4 else None,
                                    "accepted": int((action > 0).sum()),
                                    "median_s": float(np.median(action[action > 0])) if action.any() else None,
                                    "ticks": action.tolist(),
                                    "raw_ticks": raw.tolist() if i < 4 else None,
                                }
                            )
    return out


def daily(bank, x, k, delta):
    assert np.isfinite(bank).all() and (bank >= 0).all()
    rank = (len(bank) + 1) // (20 * k)
    if not rank:
        raise ValueError("unreachable threshold")
    cut = np.sort(bank)[-rank] + delta
    counts = np.cumsum(np.isfinite(x), axis=-1)
    sums = np.nancumsum(x, axis=-1)
    assert x.shape[-1] == 24 and not np.isinf(x).any() and np.nanmin(x) >= 0
    ready = counts >= 18
    allowed = ready & (sums > (counts + np.arange(23, -1, -1)) * cut)
    closed = ready[:, -1] & (np.nansum(x, axis=1) > counts[:, -1] * cut)
    assert np.array_equal(allowed.any(axis=1), closed)
    return first(allowed)


def wind():
    src = load(115)
    reports = src["read_reports"]()
    status = json.loads((folder(107) / "results/summary.json").read_text("utf8"))["farms"]
    result = {}
    with np.load(folder(88) / "results/paths.npz") as data, np.load(folder(107) / "results/status.npz") as flags:
        for farm, info in status.items():
            members = info["members"]
            cal, x, _, healthy, forced = src["E108"]["restore"](farm, members, data, flags)
            src["E108"]["validate_roles"](cal, healthy, forced, info, True)
            events = src["event_rows"](farm, reports, "through_2022", (2023, 2024))
            fit = cal.year <= 2022
            test = ~fit
            k = len(members)
            for delta in [0, 0.05]:
                tick = np.zeros(healthy.shape, dtype=int)
                support = []
                for i in range(k):
                    bank = np.nanmean(x[i, fit & healthy[i]], axis=1)
                    support.append(len(bank))
                    tick[i, test] = daily(bank, x[i, test], k, delta)
                alarm = src["E88"]["hours_to_alarms"]({"x": tick}, cal)["x"]
                targets = [
                    e
                    for e in events
                    if e["kind"] == "forced" and e["target"] and not e["excluded"] and not e["outside_archive"]
                ]
                elapsed = [src["E113"]["first_delay"](alarm[members.index(e["turbine"])], e) for e in targets]
                ok = test & healthy.all(axis=0)
                mixed = test & forced.any(axis=0) & healthy.any(axis=0)
                result[f"{farm}_{delta}"] = {
                    "support": support,
                    "max_full_history_720": int(fit.sum() // 30),
                    "normal": [int((tick[:, ok] > 0).sum()), int(ok.sum())],
                    "mixed": [int(((tick[:, mixed] > 0) & healthy[:, mixed]).sum()), int(mixed.sum())],
                    "targets": len(elapsed),
                    "hits": sum(t is not None for t in elapsed),
                    "delays": elapsed,
                    "total": int((tick > 0).sum()),
                    "unavailable": int((np.isfinite(x[:, test]).sum(axis=2) < 18).sum()),
                }
    return result


def care():
    src = load(117)
    result = {}
    for site in src["SITES"]:
        cases, tables = src["E96"]["archive"](site, "raw")
        totals = np.zeros((2, 3), dtype=int)
        days = skipped = partial = short = short_normal = 0
        short_address = np.zeros(2, dtype=int)
        sizes = []
        for source, meta, hourly, flags, _, _ in src["E95"]["site_inputs"](site):
            c = cases[meta.event_id]
            if not c["available"]:
                skipped += 1
                continue
            table = tables[meta.event_id]
            frame, split, _onset, _ = hourly
            end = source["FIT_HOURS"]
            res, pairs = source["residuals"](frame, end)
            losses = np.abs(res["context"][:, :2])
            ref = src["E104"]["reference_rows"](split, end, losses, flags)
            assert end <= ref.min() <= ref.max() < split and pairs == c["fit_pairs"] and len(ref) == c["bank"]
            assert table.start.tolist() == frame.index[split::24].tolist()
            sizes.append(len(ref))
            x = src["E104"]["test_days"](losses, split)
            full = table.calendar_hours.eq(24).to_numpy()
            np.testing.assert_array_equal(np.isfinite(x).all(axis=2).sum(axis=1), table.paired_hours.to_numpy())
            ok = full & table.label.eq("normal").to_numpy() & table.paired_hours.ge(18).to_numpy()
            days += int(ok.sum())
            partial += int((~full).sum())
            under = full & table.paired_hours.lt(18).to_numpy()
            short += int(under.sum())
            short_normal += int((under & table.label.eq("normal").to_numpy()).sum())
            short_address += (np.isfinite(x[full]).sum(axis=1) < 18).sum(axis=0)
            for j in range(2):
                ticks = np.zeros(len(x), dtype=int)
                if full.any():
                    ticks[full] = daily(np.nanmean(losses[ref, j], axis=1), x[full, :, j], 2, 0)
                totals[j, 0] += int((ticks[ok] > 0).sum())
                if c["targets"][j] is True:
                    totals[j, 1] += 1
                    delay = np.asarray((table.start - pd.Timestamp(c["onset"])) / src["HOUR"]) + ticks
                    totals[j, 2] += int(((ticks > 0) & (delay > 0) & (delay <= 24)).any())
        result[site] = {
            "normal_days": days,
            "short_paired_full_days": short,
            "short_paired_normal_days": short_normal,
            "short_address_full_days": short_address.tolist(),
            "skipped_episodes": skipped,
            "excluded_partial_days": partial,
            "episodes": len(sizes),
            "support": [min(sizes), max(sizes)],
            "power": totals[0].tolist(),
            "oil": totals[1].tolist(),
        }
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    files = [HERE / "run.py", HERE / "README.md", ROOT / "fleetcal/mae_tolerance.py"]
    for i in [69, 88, 107, 108, 110, 111, 112, 113, 114, 115, 117, 148, 104, 75, 94, 95, 96, 13, 36, 37, "05J"]:
        d = folder(i)
        files += list(d.glob("*.py"))
        if i in (69, 88, 107, 110, 111, 114, 148, 96, 75, 94):
            files += [x for x in (d / "results").iterdir() if x.suffix in {".npz", ".csv", ".json"}]
    files += [folder("05J") / "input/hydraulics.zip"]
    files += list((folder("05J") / "input/care").glob("Wind Farm [AB]/**/*.csv"))
    files += list((folder(13) / "input").glob("*.*"))
    hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(files) if p.is_file()}
    result = {"input_sha256": hashes, "river": river.__version__, "numpy": np.__version__, "pandas": pd.__version__}
    for key, fn in [("model", model), ("hydraulic", hydraulic), ("wind", wind), ("care", care)]:
        result[key] = fn()
        print(key, "checked", flush=True)
    artifact = HERE / "results/summary.json"
    payload = json.dumps(result, sort_keys=True, allow_nan=False, indent=2) + "\n"
    if args.verify:
        assert artifact.read_text("utf8") == payload
        print("Verified", sha(artifact))
    else:
        artifact.parent.mkdir(exist_ok=True)
        artifact.write_bytes(payload.encode())
        print(sha(artifact))


if __name__ == "__main__":
    main()
