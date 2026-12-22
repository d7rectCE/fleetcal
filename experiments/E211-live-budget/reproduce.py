"""Reproduce E211 from code/. The only writable data are this experiment's outputs."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import platform
import sys
import time
from datetime import datetime
from fractions import Fraction
from pathlib import Path

import matplotlib
import numba
import numpy as np
import river
import scipy
from numba import njit
from river import drift
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = HERE / "results"
REPORT = HERE / "report"
E200 = HERE.parent / "E200-immediate-risk" / "reproduce.py"
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from fleetcal.risk import RiskMonitor, _log_bound, _stakes

spec = importlib.util.spec_from_file_location("e211_e200", E200)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
ph_flags = previous.ph_flags

H = 720
STEP = 24
T = 3
CHANGE = 145
TARGET = 0.05
BASE = 0.15
SEEDS = (211016, 211116)
SIZES = (10, 100)
LOCAL_N = 40_000
PARK_N = 1200
TAIL = 0.05 / 36
METHODS = ("ph", "scan", "fixed", "period", "raw_ph", "mean", "oracle", "split")
SCENARIOS = ("iid", "local-dependent", "park-null", "park-mixed")


def round_down(probability):
    value = float(probability)
    if Fraction.from_float(value) > probability:
        value = math.nextafter(value, 0)
    return value


def limits(k):
    harmonic = sum(Fraction(1, j) for j in range(1, 2 + k * (T - 1)))
    cap = Fraction.from_float(TARGET) / k
    slope = cap / (T * harmonic)
    adaptive = [round_down(min(cap, slope * j)) for j in range(1, math.ceil(cap / slope) + 1)]
    return np.array([*adaptive, round_down(cap / T)])


def inputs(k):
    a, b = _stakes(H, H)
    return np.log1p(-a), np.log1p(b), _log_bound(H, np.arange(1, H + 1), a, b, 0), limits(k)


def make_tables(ref_log, live_log, bounds, levels):
    mass = (H // STEP) * len(ref_log) * len(live_log)
    tables = [previous.boundaries(ref_log, live_log, bounds, math.log(mass / q)) for q in levels]
    return np.array(tables)


def onset(k, mixed):
    shifts = np.full(k, T * H + 1, dtype=np.int16)
    if mixed:
        shifts[: 3 * k // 10] = CHANGE
        shifts[3 * k // 10 : k // 2] = H + CHANGE
        shifts[k // 2 : 7 * k // 10] = 2 * H + CHANGE
    return shifts


def generate(rng, n, shifts, dependent, periods):
    k = len(shifts)
    if dependent:
        signs = 2 * rng.integers(0, 2, (n, 1, H // 2), dtype=np.int16) - 1
        ref_offsets = np.repeat(signs, 2, axis=-1)
        ref_offsets[:, :, 1::2] *= -1
        ref_p = BASE + 0.08 * ref_offsets
        shock = 2 * rng.integers(0, 2, (n, 1, periods * H), dtype=np.int16) - 1
        live_offsets = 0.10 * shock
    else:
        ref_p = BASE
        live_offsets = 0
    live_p = BASE + live_offsets + 0.30 * (np.arange(1, periods * H + 1) >= shifts[:, None])
    ref = rng.random((n, k, H)) < ref_p
    live = rng.random((n, k, periods * H)) < live_p
    return ref, live


def check_generator():
    # With one common uniform between all possible pre/post probabilities.
    class Fixture:
        @staticmethod
        def integers(low, high, size, dtype):
            return np.ones(size, dtype=dtype)

        @staticmethod
        def random(size):
            return np.full(size, 0.30)

    shifts = onset(10, True)
    ref, live = generate(Fixture(), 1, shifts, True, T)
    assert not ref.any()
    np.testing.assert_array_equal(live[0], np.arange(1, T * H + 1) >= shifts[:, None])
    np.testing.assert_array_equal(shifts, [145] * 3 + [865] * 2 + [1585] * 2 + [2161] * 3)
    ref, live = generate(np.random.default_rng(413), 2048, np.array([H + 1, H + 1]), True, 1)
    assert abs(ref.mean() - BASE) < 0.003 and abs(live.mean() - BASE) < 0.003
    assert np.cov(ref[0:2048, 0, ::2].ravel(), ref[0:2048, 0, 1::2].ravel())[0, 1] < -0.004
    assert np.cov(live[:, 0].ravel(), live[:, 1].ravel())[0, 1] > 0.008


@njit
def prefix_counts(y):
    prefix = np.empty(H + 1, np.int16)
    prefix[0] = 0
    for t in range(H):
        prefix[t + 1] = prefix[t] + y[t]
    return prefix


@njit
def crossing(prefix, threshold, flags, gated):
    for t in range(1, H + 1):
        if gated and not flags[t - 1]:
            continue
        for s in range(0, t, STEP):
            if prefix[t] - prefix[s] >= threshold[t - s]:
                return t
    return 0


@njit
def witness(r, prefix, t, ref_log, live_log, bounds):
    if not t:
        return 0
    winner = 0
    best = -math.inf
    for s in range(0, t, STEP):
        length = t - s
        count = prefix[t] - prefix[s]
        peak = -math.inf
        for i in range(len(ref_log)):
            for j in range(len(live_log)):
                val = r * ref_log[i] + count * live_log[j] - bounds[length - 1, i, j]
                peak = max(peak, val)
        total = 0.0
        for i in range(len(ref_log)):
            for j in range(len(live_log)):
                val = r * ref_log[i] + count * live_log[j] - bounds[length - 1, i, j]
                total += math.exp(val - peak)
        score = peak + math.log(total)
        if score > best:
            best = score
            winner = s + 1
    return winner


@njit
def local_paths(ref, live, cap):
    times = np.zeros(len(ref), np.int16)
    flags = np.empty(0, np.bool_)
    for path in range(len(ref)):
        r = int(ref[path, 0].sum())
        times[path] = crossing(prefix_counts(live[path, 0]), cap[r], flags, False)
    return times


@njit
def prefix_baselines(r, prefix, q_mean, q_oracle, q_split):
    mean = oracle = split = 0
    mean_limit = 0.5 * math.log(H / q_mean)
    oracle_limit = math.log(1 / q_oracle)
    oracle_hit, oracle_miss = math.log(3 - 2 * BASE), math.log(1 - 2 * BASE)
    u = min(1.0, r / H + math.sqrt(math.log(2 / q_split) / (2 * H)))
    split_limit = math.log(2 / q_split)
    split_hit, split_cost = math.log(3), math.log1p(2 * u)
    for t in range(1, H + 1):
        count = prefix[t]
        if not mean and count / t - r / H >= math.sqrt((1 / H + 1 / t) * mean_limit):
            mean = t
        if not oracle and count * oracle_hit + (t - count) * oracle_miss >= oracle_limit:
            oracle = t
        if not split and count * split_hit - t * split_cost >= split_limit:
            split = t
        if mean and oracle and split:
            break
    return mean, oracle, split


@njit
def fleet(ref, live, ref_log, live_log, bounds, levels, tables):
    n, k, _ = ref.shape
    out = np.zeros((n, len(METHODS), T, k, 2), np.int16)
    cap = len(levels) - 2
    for park in range(n):
        totals = np.zeros(len(METHODS), np.int32)
        counts = ref[park].sum(axis=1)
        for period in range(T):
            added = np.zeros(len(METHODS), np.int32)
            for address in range(k):
                r = int(counts[address])
                y = live[park, address, period * H : (period + 1) * H]
                prefix = prefix_counts(y)
                flags = ph_flags(y)
                ph = crossing(prefix, tables[min(cap, totals[0]), r], flags, True)
                scan = crossing(prefix, tables[min(cap, totals[1]), r], flags, False)
                fixed = crossing(prefix, tables[-1, r], flags, False)
                period_only = crossing(prefix, tables[cap, r], flags, False)
                raw_ph = 0
                for t in range(H):
                    if flags[t]:
                        raw_ph = t + 1
                        break
                mean, oracle, split = prefix_baselines(
                    r, prefix, levels[min(cap, totals[5])], levels[min(cap, totals[6])], levels[min(cap, totals[7])]
                )
                assert not scan or (period_only and period_only <= scan)
                assert not fixed or (period_only and period_only <= fixed)
                for method, t in enumerate((ph, scan, fixed, period_only, raw_ph, mean, oracle, split)):
                    if t:
                        added[method] += 1
                        out[park, method, period, address, 0] = t
                        if method < 4:
                            out[park, method, period, address, 1] = witness(r, prefix, t, ref_log, live_log, bounds)
                        else:
                            out[park, method, period, address, 1] = t if method == 4 else 1
            totals += added
    return out


def cp(count, n):
    return (
        float(beta.ppf(TAIL, count, n - count + 1)) if count else 0.0,
        float(beta.isf(TAIL, count + 1, n - count)) if count < n else 1.0,
    )


def summarize_local(times):
    n = len(times)
    hits = int(np.count_nonzero(times))
    return {"n": n, "hits": hits, "rate": hits / n, "bounds": cp(hits, n)}


def summarize_park(data, k, mixed):
    shifts = onset(k, mixed)
    levels = limits(k)
    n = len(data)
    summary = {}
    for method, name in enumerate(METHODS):
        ticks = data[:, method, :, :, 0]
        starts = data[:, method, :, :, 1]
        issued = ticks > 0
        assert np.array_equal(starts > 0, issued) and np.all(starts <= ticks)
        if method < 4:
            assert np.all((starts[issued] - 1) % STEP == 0)
        shifted_ticks = np.arange(T)[:, None] * H
        # Report truth of the whole claimed interval by its number of shifted observations.
        overlap = np.maximum(0, ticks + shifted_ticks - np.maximum(starts + shifted_ticks, shifts) + 1)
        bad = issued & (overlap == 0)
        good = issued & (overlap > 0)
        violations = bad.sum(axis=2)
        releases = issued.sum(axis=2)
        fdp_close = violations.cumsum(axis=1) / np.maximum(1, releases.cumsum(axis=1))
        max_fdp = np.zeros(n)
        prior = np.c_[np.zeros(n, dtype=np.int64), releases.cumsum(axis=1)[:, :-1]]
        for park in range(n):
            r = v = 0
            for period in range(T):
                addresses = np.flatnonzero(issued[park, period])
                addresses = addresses[np.argsort(ticks[park, period, addresses], kind="stable")]
                for address in addresses:
                    r += 1
                    v += int(bad[park, period, address])
                    max_fdp[park] = max(max_fdp[park], v / r)
                assert fdp_close[park, period] == v / max(1, r)
            assert v == violations[park].sum() and r == releases[park].sum()
        any_false = int(np.count_nonzero(violations.sum(axis=1)))
        assert np.count_nonzero(max_fdp) == any_false
        row = {
            "n": n,
            "releases": releases.sum(axis=0).tolist(),
            "true_releases": good.sum(axis=(0, 2)).tolist(),
            "false_releases": violations.sum(axis=0).tolist(),
            "ev": violations.mean(axis=0).tolist(),
            "fdr_close": fdp_close.mean(axis=0).tolist(),
            "supfdr": float(max_fdp.mean()),
            "peak_supfdp": float(max_fdp.max()),
            "any_false": any_false,
            "any_false_bounds": cp(any_false, n),
        }
        if method in (0, 1, 5, 6, 7):
            assigned = levels[np.minimum(len(levels) - 2, prior)]
            row["level_mean"] = assigned.mean(axis=0).tolist()
            row["level_min"] = assigned.min(axis=0).tolist()
            row["level_max"] = assigned.max(axis=0).tolist()
            row["level_increased"] = (assigned > assigned[:, :1]).sum(axis=0).tolist()
        if mixed:
            first = (0, 3 * k // 10, k // 2)
            last = (3 * k // 10, k // 2, 7 * k // 10)
            sentinel = [int(good[:, period, address].sum()) for period, address in enumerate(first)]
            row["sentinel_hits"] = sentinel
            row["sentinel_bounds"] = [cp(value, n) for value in sentinel]
            row["onset_rate_end"] = [float(good[:, p, a:b].mean()) for p, (a, b) in enumerate(zip(first, last))]
            row["onset_rate_192"] = [
                float((good[:, p, a:b] & (ticks[:, p, a:b] <= CHANGE + 191)).mean())
                for p, (a, b) in enumerate(zip(first, last))
            ]
        summary[name] = row
    return summary


def public_check(ref, live, mode, names, expected=None, tables=None):
    from fleetcal.live import LiveFleet

    makers = {"adwin": drift.ADWIN, "ddm": drift.binary.DDM}
    makers["ph"] = lambda: drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    k, m = ref.shape
    horizon = live.shape[-1] // T
    harmonic = sum(Fraction(1, j) for j in range(1, 2 + k * (T - 1)))
    cap = Fraction.from_float(TARGET) / k
    addresses = tuple(f"a{i}" for i in range(k))
    reference = {address: ref[i].astype(int).tolist() for i, address in enumerate(addresses)}
    monitor = LiveFleet(reference, periods=T, horizon=horizon, mode=mode, detectors=names)
    total = checks = 0
    flagged = {name: 0 for name in names}
    seen = np.zeros((T, k, 2), np.int16)
    arrivals = []
    for period in range(T):
        bound = min(cap, cap * (1 + total) / (T * harmonic))
        # LiveFleet deliberately rounds the harmonic number up before rounding the level down.
        upper = round_down(bound)
        detectors = [{name: makers[name]() for name in names} for _ in addresses]
        risk = RiskMonitor(reference, horizon=horizon, stride=STEP, mode=mode)
        if tables is not None:
            retained = min(len(tables) - 2, total)
            path = live[:, period * horizon : (period + 1) * horizon]
            prefixes = np.c_[np.zeros(k, dtype=np.int16), np.cumsum(path, axis=1, dtype=np.int16)]
            reference_counts = ref.sum(axis=1)
            fast_flags = np.array([ph_flags(row) for row in path])
        for tick in range(1, horizon + 1):
            for i, address in enumerate(addresses):
                loss = int(live[i, period * horizon + tick - 1])
                active = []
                for name, detector in detectors[i].items():
                    detector.update(loss)
                    if detector.drift_detected:
                        active.append(name)
                        flagged[name] += 1
                direct = risk.update(address, loss, flag=bool(active), tick=tick)
                row = monitor.update(address, loss, period=period + 1, tick=tick)
                assert (row.address, row.period, row.tick, row.loss) == (address, period + 1, tick, loss)
                assert math.nextafter(upper, 0) <= row.level <= upper
                assert row.flags == tuple(active)
                assert (row.last_flag, row.eligible, row.start) == (direct.last_flag, direct.eligible, direct.start)
                assert row.reference_mean == direct.reference_mean and row.window_mean == direct.window_mean
                assert row.p_value == row.risk_p_value == direct.p_value and row.fleet_p_value == direct.fleet_p_value
                if tables is not None:
                    assert ("ph" in active) == fast_flags[i, tick - 1]
                    starts = np.arange(0, tick, STEP)
                    counts = prefixes[i, tick] - prefixes[i, starts]
                    fast_pass = np.any(counts >= tables[retained, reference_counts[i], tick - starts])
                    assert fast_pass == (direct.p_value <= row.level)
                should_issue = not seen[period, i, 0] and direct.eligible and (direct.p_value <= row.level)
                assert row.alert == should_issue
                if should_issue:
                    seen[period, i] = tick, row.start
                    total += 1
                    arrivals.append([period + 1, tick, i, row.start])
                assert row.first_alert == (seen[period, i, 0] or None)
                assert monitor.cumulative_alerts == total
                assert monitor.complete == (period == T - 1 and tick == horizon and i == k - 1)
                checks += 1
                if period == 0 and tick == 1 and i == 0:
                    try:
                        monitor.update(address, loss, period=2, tick=1)
                    except ValueError:
                        pass
                    else:
                        raise AssertionError("next period opened early")
    try:
        monitor.update(addresses[0], 0, period=T + 1, tick=1)
    except ValueError:
        pass
    else:
        raise AssertionError("plan renewed after completion")
    if expected is not None:
        np.testing.assert_array_equal(seen, expected)
    return {"updates": checks, "flags": flagged, "alerts": total, "arrivals": arrivals, "reference_length": m}


def forced_check():
    horizon = 144
    ref = np.zeros((2, H), dtype=np.bool_)
    live = np.zeros((2, T * horizon), dtype=np.bool_)
    live[0].reshape(T, horizon)[:, 36:] = True
    live[1].reshape(T, horizon)[:, 65:] = True
    check = public_check(ref, live, "flags", ("adwin", "ddm", "ph"))
    assert all(check["flags"].values()) and check["alerts"] > 0
    return check


def verify_local_path(ref, live, cap_table, q):
    path = live[0, 0]
    r = int(ref[0, 0].sum())
    prefix = prefix_counts(path)
    direct = RiskMonitor({"x": ref[0, 0].astype(int)}, mode="standalone", alpha=q)
    first = 0
    for tick, loss in enumerate(path, 1):
        row = direct.update("x", int(loss), tick=tick)
        starts = np.arange(0, tick, STEP)
        crossed = np.any(prefix[tick] - prefix[starts] >= cap_table[r, tick - starts])
        assert crossed == (row.p_value <= q)
        if row.alert:
            assert not first
            first = tick
    assert first == local_paths(ref[:1], live[:1], cap_table)[0]


def check_order():
    synthetic = np.zeros((1, len(METHODS), T, 10, 2), dtype=np.int16)
    synthetic[0, :, 0, 3] = 145, 1  # Same tick as a detection, higher address: FD second.
    synthetic[0, :, 0, 0] = 145, 1
    synthetic[0, :, 1, 9] = 1, 1
    synthetic[0, :, 1, 1] = 2, 1
    row = summarize_park(synthetic, 10, True)["scan"]
    assert row["supfdr"] == 2 / 3 and row["fdr_close"] == [0.5, 0.5, 0.5]
    assert row["false_releases"] == [1, 1, 0] and row["true_releases"] == [1, 1, 0]
    assert row["level_increased"] == [0, 1, 1]
    assert np.all(np.diff(limits(10)[:-1]) > 0)


def digest(path):
    data = path.read_bytes()
    if path.suffix in (".py", ".md"):
        data = data.replace(b"\r\n", b"\n")
    if path == HERE / "README.md":
        data = data.split("\n## Итог".encode())[0].rstrip()
    return hashlib.sha256(data).hexdigest()


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def write_array(path, data):
    temporary = path.with_suffix(".tmp")
    with temporary.open("wb") as stream:
        np.save(stream, data, allow_pickle=False)
    temporary.replace(path)


def versions():
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "numba": numba.__version__,
        "river": river.__version__,
        "matplotlib": matplotlib.__version__,
    }


def sources():
    return [
        HERE / "README.md",
        Path(__file__).resolve(),
        HERE / "reporting.py",
        E200,
        ROOT / "fleetcal/risk.py",
        ROOT / "fleetcal/live.py",
        ROOT / "fleetcal/online.py",
        ROOT / "fleetcal/incidents.py",
    ]


def fingerprints(paths):
    return {path.relative_to(ROOT).as_posix(): digest(path) for path in paths}


def key_for(seed, k, scenario):
    return f"{seed}-k{k}-{scenario}"


def one_cell(seed, k, scenario, size, support, tables):
    case = SCENARIOS.index(scenario)
    rng = np.random.default_rng(np.random.SeedSequence([seed, k, case]))
    local = case < 2
    shifts = np.array([H + 1]) if local else onset(k, case == 3)
    blocks = []
    for offset in range(0, size, 256 if local else 8):
        batch = min(256 if local else 8, size - offset)
        ref, live = generate(rng, batch, shifts, case != 0, 1 if local else T)
        if local:
            cap = tables[-2]
            if not offset:
                verify_local_path(ref, live, cap, support[-1][-2])
            blocks.append(local_paths(ref, live, cap))
        else:
            blocks.append(fleet(ref, live, *support, tables))
    return np.concatenate(blocks)


def pilot():
    check_generator()
    check_order()
    assert river.__version__ == "0.26.1"
    begin = time.perf_counter()
    support = inputs(10)
    tables = make_tables(*support)
    checks = {"forced": forced_check()}
    for scenario in ("iid", "local-dependent", "park-mixed"):
        result = one_cell(211991, 10, scenario, 6, support, tables)
        print("pilot", scenario, result.shape, flush=True)
    ref, live = generate(np.random.default_rng(211992), 1, onset(10, True), True, T)
    fast = fleet(ref, live, *support, tables)[0]
    for method, mode in enumerate(("flags", "standalone")):
        checks[mode] = public_check(ref[0], live[0], mode, ("ph",), fast[method], tables)
    RESULTS.mkdir(exist_ok=True)
    write_json(RESULTS / "pilot.json", {"checks": checks, "seconds": time.perf_counter() - begin})
    print("pilot passed", {mode: row["updates"] for mode, row in checks.items()}, flush=True)


def full():
    check_generator()
    check_order()
    assert river.__version__ == "0.26.1"
    if not (RESULTS / "pilot.json").is_file():
        raise SystemExit("Run --pilot successfully before full.")
    if (RESULTS / "status.json").exists():
        raise SystemExit("Full output already exists. Use --verify for a completed run.")
    start = time.perf_counter()
    status_path = RESULTS / "status.json"
    status = {
        "state": "running",
        "started": datetime.now().astimezone().isoformat(),
        "sources": fingerprints(sources()),
        "versions": versions(),
        "files": {},
        "public": {},
        "cell_seconds": {},
    }
    summary = {}
    write_json(status_path, status)
    try:
        for k in SIZES:
            support = inputs(k)
            tables = make_tables(*support)
            # Independent path and actual River updates, including K=100.
            ref, live = generate(np.random.default_rng(211993 + k), 1, onset(k, True), True, T)
            all_detectors = public_check(ref[0], live[0], "flags", ("adwin", "ddm", "ph"))
            status["public"][str(k)] = all_detectors
            print("River all detectors", k, all_detectors["updates"], all_detectors["flags"], flush=True)
            for seed in SEEDS:
                for case, scenario in enumerate(SCENARIOS):
                    begin_cell = time.perf_counter()
                    ident = key_for(seed, k, scenario)
                    data = one_cell(seed, k, scenario, LOCAL_N if case < 2 else PARK_N, support, tables)
                    summary[ident] = summarize_local(data) if case < 2 else summarize_park(data, k, case == 3)
                    path = RESULTS / (ident + ".npy")
                    write_array(path, data)
                    status["files"].update(fingerprints([path]))
                    status["cell_seconds"][ident] = time.perf_counter() - begin_cell
                    write_json(status_path, status)
                    print(ident, status["cell_seconds"][ident], flush=True)
        from reporting import report

        assert fingerprints(sources()) == status["sources"], "an input changed during computation"
        write_json(RESULTS / "summary.json", summary)
        report(summary, status, REPORT)
        status["files"].update(fingerprints([RESULTS / "summary.json", RESULTS / "pilot.json", *REPORT.iterdir()]))
    except BaseException as error:
        status.update(state="failed", error=repr(error))
        raise
    else:
        status["state"] = "complete"
    finally:
        status["finished"] = datetime.now().astimezone().isoformat()
        status["seconds"] = time.perf_counter() - start
        write_json(status_path, status)


def verify():
    check_generator()
    check_order()
    status = json.loads((RESULTS / "status.json").read_text(encoding="utf-8"))
    assert status["state"] == "complete"
    assert fingerprints(sources()) == status["sources"]
    assert fingerprints([ROOT / file for file in status["files"]]) == status["files"]
    expected = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
    regenerated = {}
    for k in SIZES:
        for seed in SEEDS:
            for case, scenario in enumerate(SCENARIOS):
                ident = key_for(seed, k, scenario)
                data = np.load(RESULTS / (ident + ".npy"), allow_pickle=False)
                if case < 2:
                    assert data.shape == (LOCAL_N,) and np.all((0 <= data) & (data <= H))
                    regenerated[ident] = summarize_local(data)
                else:
                    assert data.shape == (PARK_N, len(METHODS), T, k, 2)
                    assert np.all((0 <= data) & (data <= H))
                    regenerated[ident] = summarize_park(data, k, case == 3)
    assert json.dumps(regenerated) == json.dumps(expected), "saved numbers differ from replay"
    pilot_check = json.loads((RESULTS / "pilot.json").read_text(encoding="utf-8"))
    assert forced_check() == pilot_check["checks"]["forced"]
    print(
        f"verified {len(regenerated)} cells, SHA256 for {len(status['files'])} artifacts, and the forced River replay"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--pilot", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        pilot()
    elif args.verify:
        verify()
    else:
        full()
