"""Frozen experiments E284–E286. No command modifies any earlier run."""

import argparse
import hashlib
import io
import json
import sys
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

import numba as nb
import numpy as np
from river import drift
from scipy.signal import lfilter
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
sys.path.insert(0, str(ROOT))
from fleetcal.river_score import _native
from fleetcal.score_loss import ScoreLoss, detector

NAMES = ("PH", "S", "M", "F", "J")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(folder, j, rows, pilot):
    if pilot:
        print("pilot", folder.name, len(rows), flush=True)
        return
    out = folder / "results"
    out.mkdir(exist_ok=True)
    data = "".join(json.dumps(r, allow_nan=False, ensure_ascii=False) + "\n" for r in rows).encode()
    (out / "cases.jsonl").write_bytes(data)
    files = [Path(__file__), ROOT / "fleetcal/score_loss.py", ROOT / "fleetcal/river_score.py"]
    j["hashes"] = {f.relative_to(ROOT).as_posix(): sha(f.read_bytes()) for f in files}
    j["hashes"]["cases.jsonl"] = sha(data)
    (out / "summary.json").write_text(
        json.dumps(j, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8"
    )
    print(folder.name, j["decision"], flush=True)


@nb.njit
def batch(x, scale, delta, score_cut, mean_cut, onset):
    n, h = x.shape
    times = np.full((n, 6), h + 1, np.int32)
    bank = np.empty((n, 2))
    for i in range(n):
        low = np.inf
        high = -np.inf
        total = mu = up = 0.0
        count = 0
        for t in range(h):
            raw = x[i, t]
            total += raw
            v = raw / scale
            count += 1
            mu += (1.0 / count) * (v - mu)
            up = 0.9999 * up + (v - mu) - 0.005
            low = min(low, up)
            if count >= 10:
                score = up - low
                high = max(high, score)
                if score > 8.0:
                    times[i, 0] = min(times[i, 0], t + 1)
                    if score > score_cut:
                        times[i, 1] = min(times[i, 1], t + 1)
                    if t + 1 >= onset:
                        times[i, 5] = min(times[i, 5], t + 1)
                    count = 0
                    low = np.inf
                    mu = up = 0.0
            if total / h - delta > mean_cut:
                times[i, 2] = min(times[i, 2], t + 1)
        times[i, 3] = max(times[i, 0], times[i, 2])
        times[i, 4] = max(times[i, 1], times[i, 2])
        bank[i, 0] = high
        bank[i, 1] = total / h
    return times, bank


def generate(rng, n, phi=0.6, at=1, factor=1.0, extra=0.0):
    z = rng.standard_normal((n, 720))
    z[:, 1:] *= np.sqrt(1 - phi**2)
    x = np.abs(lfilter([1.0], [1.0, -phi], z, axis=1))
    x[:, at - 1 :] *= factor
    x += extra
    return x


def verify_native(x, scale, cut, t, mx):
    log = []
    for i, series in enumerate(x):
        flags = []
        ph = detector()
        first = rare = len(series) + 1
        high = -np.inf
        for j, v in enumerate(series, 1):
            ph.update(float(v) / scale)
            val = _native(ph, 0)
            high = max(high, val)
            if ph.drift_detected:
                flags.append({"time": j, "score": float(val)})
                first = min(first, j)
                if val > cut:
                    rare = min(rare, j)
        assert (first, rare) == tuple(t[i, :2])
        assert abs(high - mx[i, 0]) < 1e-10
        log.append(flags)
    return log


def cp(y, n, a=0.025):
    return [float(beta.ppf(a, y, n - y + 1)) if y else 0.0, float(beta.isf(a, y + 1, n - y)) if y < n else 1.0]


def med(x):
    return float(np.median(x)) if len(x) else None


def synthetic(pilot):
    cases = [
        ("null", 0.6, 1, 1.0, 0.0),
        ("boundary", 0.6, 1, 1.0, 0.1),
        ("stress", 0.95, 1, 1.0, 0.0),
        ("start", 0.6, 1, 2.0, 0.0),
        ("middle", 0.6, 361, 2.0, 0.0),
        ("late", 0.6, 649, 2.0, 0.0),
        ("small", 0.6, 361, 1.25, 0.0),
    ]
    out = {}
    criteria = []
    rows = []
    for seed in [28401, 28402]:
        rng = np.random.default_rng(seed)
        ref = generate(rng, 199 if pilot else 19999)
        t, b = batch(ref, 1.0, 0.1, np.inf, np.inf, 1)
        verify_native(ref[:10], 1.0, np.inf, t, b)
        cs, cm = np.sort(b, axis=0)[-3]
        z = {"thresholds": [cs, cm]}
        out[seed] = z
        for name, phi, start, factor, extra in cases:
            if pilot and name not in ("null", "middle", "stress"):
                continue
            n = 24 if pilot else 40000 if factor == 1 else 4000
            x = generate(rng, n, phi, start, factor, extra)
            times, b = batch(x, 1.0, 0.1, cs, cm, start)
            verify_native(x[:10], 1.0, cs, times, b)
            assert np.array_equal(times[:, 2] <= 720, b[:, 1] - 0.1 > cm)
            assert np.all(times[:, 4] >= times[:, 3])
            assert np.all(times[:, 3] >= times[:, 2])
            assert np.array_equal(times[:, 1] <= 720, b[:, 0] > max(8, cs))
            stats = {}
            for i, key in enumerate(NAMES):
                u = times[:, i]
                seen = (u >= start) & (u <= 720)
                y = int(seen.sum())
                if factor == 1:
                    stats[key] = {
                        "n": n,
                        "issued": y,
                        "EV": 100 * y / n,
                        "ci": [v * 100 for v in cp(y, n)],
                        "upper": 100 * cp(y, n, 0.05 / 8)[1],
                    }
                else:
                    stats[key] = {
                        "n": n,
                        "early": int((u < start).sum()),
                        "hits": y,
                        "by192": int((seen & (u < start + 192)).sum()) if start + 191 <= 720 else None,
                        "delay": med(u[seen] - start),
                        "lower": cp(y, n, 0.05 / 8)[0],
                        "with_new_flag": int((seen & (times[:, 5] <= u)).sum()),
                    }
            if name in ("null", "boundary"):
                criteria.append(stats["M"]["upper"] <= 0.05)
            if name == "middle":
                loss = int(((times[:, 3] >= start) & (times[:, 3] <= 720) & (times[:, 4] > 720)).sum())
                stats["lost"] = {"n": loss, "lower": cp(loss, n, 0.05 / 8)[0]}
                criteria.extend([stats["F"]["lower"] >= 0.8, stats["lost"]["lower"] > 0.1])
            z[name] = stats
            rows.append(
                {"seed": seed, "case": name, "order": [*NAMES, "first_new_PH"], "missing": 721, "times": times.tolist()}
            )
            del x
    save(HERE, {"seeds": out, "criteria": criteria, "decision": all(criteria)}, rows, pilot)


def cycles(pilot):
    file = EXP / "E05J-real-score-transfer/input/hydraulics.zip"
    checksum = sha(file.read_bytes())
    assert checksum == "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
    out = {}
    decisions = {}
    rows = []
    with ZipFile(file) as archive:
        profile = np.loadtxt(io.BytesIO(archive.read("profile.txt")), dtype=int)
        for label, col, codes, channels, width, delta in [
            ("cooler", 0, [100, 20, 3], ["TS1", "TS2"], 1, 1.0),
            ("pump", 2, [0, 1, 2], ["FS1"], 10, 0.0),
        ]:
            normal, weak, strong = [np.flatnonzero((profile[:, 4] == 0) & (profile[:, col] == code)) for code in codes]
            fit, bank, audit = normal[:60], normal[60:185], normal[185:]
            if label == "pump":
                weak = weak[weak > bank[-1]]
                strong = strong[strong > bank[-1]]
            assert (
                len(bank) == 125
                and len(audit) == 304
                and len(weak) == len(strong) == (480 if label == "cooler" else 280)
            )
            assert len(np.unique(np.r_[fit, bank, audit, weak, strong])) == len(fit) + 125 + 304 + len(weak) + len(
                strong
            )
            groups = {"normal": audit, "weak": weak, "strong": strong}
            if pilot:
                groups = {k: v[:4] for k, v in groups.items()}
            indices = np.concatenate(list(groups.values()))
            clock = []
            raw_flags = {int(idx): {} for idx in indices}
            config = {}
            for name in channels:
                a = np.loadtxt(io.BytesIO(archive.read(name + ".txt"))).reshape(2205, 60, width).mean(axis=-1)
                loss = np.abs(a - np.median(a[fit], axis=0))
                scale = float(max(0.1, np.median(loss[fit])))
                mon = ScoreLoss(loss[bank], streams=len(channels), delta=delta, scale=scale)
                r = 126 // (20 * len(channels))
                cs, cm = mon.scores[-r], mon.means[-r]
                config[name] = [scale, cs, cm]
                t, b = batch(loss[indices], scale, delta, cs, cm, 1)
                logs = verify_native(loss[indices], scale, cs, t, b)
                for idx, flags in zip(indices, logs, strict=True):
                    raw_flags[int(idx)][name] = flags
                assert np.array_equal(t[:, 2] <= 60, b[:, 1] - delta > cm)
                observed = [mon.update(v) for v in loss[indices[0]]]
                assert (observed[-1]["first_review"] or 61) == t[0, 3]
                clock.append(t[:, :5])
            t = np.min(clock, axis=0)
            stats = {}
            j = 0
            for state, ids in groups.items():
                group = t[j : j + len(ids)]
                j += len(ids)
                sub = {}
                for ii, method in enumerate(NAMES):
                    u = group[:, ii]
                    sub[method] = {
                        "n": len(ids),
                        "at30": int((u <= 30).sum()),
                        "at60": int((u <= 60).sum()),
                        "median": med(u[u <= 60]),
                    }
                sub["mae_without_F"] = int(((group[:, 2] <= 60) & (group[:, 3] > 60)).sum())
                stats[state] = sub
                rows.extend(
                    {
                        "component": label,
                        "state": state,
                        "index": int(idx),
                        "flags": raw_flags[int(idx)],
                        "times": dict(zip(NAMES, row.tolist(), strict=True)),
                    }
                    for idx, row in zip(ids, group, strict=True)
                )
            if not pilot:
                assert [v["PH"]["at60"] for v in stats.values()] == (
                    [57, 480, 475] if label == "cooler" else [304, 280, 280]
                )
            count = stats["normal"]["F"]["at60"]
            decisions[label] = (
                count <= 15
                and 2 * count <= stats["normal"]["PH"]["at60"]
                and all(10 * stats[k]["F"]["at60"] >= 9 * stats[k]["PH"]["at60"] > 0 for k in ("weak", "strong"))
                and stats["strong"]["F"]["at60"] >= 0.6 * len(strong)
            )
            out[label] = {"thresholds": config, "groups": stats}
    save(
        EXP / "E285-cycle-transfer",
        {"cases": out, "archive_sha": checksum, "decision": decisions, "missing": 61},
        rows,
        pilot,
    )


def first(x):
    ph = drift.PageHinkley()
    for i, loss in enumerate(x, 1):
        ph.update(float(loss))
        if ph.drift_detected:
            return i, _native(ph, 0)
    return None


RULES = ("fifo", "score", "scaled", "rank", "recent", "L", "C")


def priority(prefix, bank):
    assert prefix.shape == (36,)
    if not np.all(np.isfinite(prefix)):
        return None
    recent = float(prefix[-6:].mean())
    level = recent / bank["limit"]
    flag = first(prefix)
    if not flag:
        return {"all": level}
    time, score = flag
    scores = bank["scores"]
    p = Fraction(1 + sum(s >= score for s in scores), 1 + len(scores))
    return {
        "fifo": -time,
        "score": score,
        "scaled": score / bank["sd"],
        "rank": -float(p),
        "recent": recent,
        "L": level,
        "C": float(level * (1 - np.log(float(p)))),
        "all": level,
    }


def select(cards, method):
    choices = {k: v[method] for k, v in cards.items() if method in v}
    if not choices:
        return []
    return sorted(k for k, v in choices.items() if v == max(choices.values()))


def interval(left, right, truth):
    low = high = Fraction()
    for addr in set(left) | set(right):
        weight = (Fraction(1, len(left)) if addr in left else 0) - (Fraction(1, len(right)) if addr in right else 0)
        if truth[addr] is None:
            low += min(weight, 0)
            high += max(weight, 0)
        else:
            low += weight * truth[addr]
            high += weight * truth[addr]
    return low, high


def assess(rows):
    used = [r for r in rows if r["winners"]["C"]]

    def bounds(m, b, seq):
        v = [interval(r["winners"][m], r["winners"].get(b, []), r["truth"]) for r in seq]
        return [float(sum(x)) for x in zip(*v, strict=True)] if v else [0.0, 0.0]

    return {
        "blocks": len(rows),
        "used": len(used),
        "without_flags": sum(bool(r["winners"]["all"]) and not r["winners"]["C"] for r in rows),
        "complete_prefixes_on_used_dates": sum(len(r["cards"]) for r in used),
        "n_candidates": sum("C" in v for r in used for v in r["cards"].values()),
        "hits": {k: bounds(k, "", used) for k in (*RULES, "all")},
        "C_minus": {k: bounds("C", k, used) for k in RULES[:-1]},
        "L_minus_scaled": bounds("L", "scaled", used),
        "all_minus_L": bounds("all", "L", used),
        "all_on_extra": bounds("all", "", [r for r in rows if not r["winners"]["C"]]),
    }


def wind(pilot):
    folder = EXP / "E88-scada-loss-daily/results"
    hashes = {k: sha((folder / k).read_bytes()) for k in ("paths.npz", "summary.json")}
    meta = json.loads((folder / "summary.json").read_bytes())
    paths = {}
    with np.load(folder / "paths.npz", allow_pickle=False) as a:
        for farm in ("Kelmarsh", "Penmanshiel"):
            for j, unit in enumerate(meta["farms"][farm]["members"]):
                loss = a[farm + "_losses"][j] * 100.0
                assert loss.shape == (1827, 24)
                paths[f"{farm}-{unit}"] = loss
    assert len(paths) == 11

    def pairs(year):
        start = date(year, 1, 1)
        for k in range(0, (date(year + 1, 1, 1) - start).days - 1, 2):
            day = start + timedelta(days=k)
            i = (day - date(2020, 1, 1)).days
            yield day.isoformat(), {addr: v[i : i + 2].reshape(48) for addr, v in paths.items()}

    train = [x for year in range(2020, 2023) for _, x in pairs(year)]
    bank = {}
    for addr in paths:
        ref = np.stack([row[addr] for row in train if np.isfinite(row[addr]).all()])
        limit = float(np.sort(ref[:, 36:].mean(axis=1))[(9 * len(ref) + 9) // 10 - 1])
        scores = [f[1] for x in ref if (f := first(x[:36]))]
        sd = float(ref.std(ddof=1))
        assert sd > 0 and limit > 0 and scores
        bank[addr] = {"sd": sd, "limit": limit, "scores": scores, "n": len(ref)}
    rows = []
    years = {}
    for year in [2023, 2024]:
        annual = []
        for day, paths_today in pairs(year):
            cards = {addr: v for addr, x in paths_today.items() if (v := priority(x[:36].copy(), bank[addr]))}
            winners = {key: select(cards, key) for key in (*RULES, "all")}
            truth = {}
            for addr in cards:
                future = paths_today[addr][36:]
                truth[addr] = bool(future.mean() > bank[addr]["limit"]) if np.isfinite(future).all() else None
            annual.append({"day": day, "winners": winners, "truth": truth, "cards": cards})
            if pilot and len(annual) == 5:
                break
        years[year] = assess(annual)
        rows += annual
    deltas = [pair for y in years.values() for pair in y["C_minus"].values()]
    decision = (
        "reject" if any(hi <= 0 for _, hi in deltas) else "pass" if all(lo > 0 for lo, _ in deltas) else "unresolved"
    )
    save(
        EXP / "E286-forward-priority",
        {"years": years, "reference": bank, "inputs": hashes, "decision": decision},
        rows,
        pilot,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    synthetic(args.pilot)
    cycles(args.pilot)
    wind(args.pilot)
