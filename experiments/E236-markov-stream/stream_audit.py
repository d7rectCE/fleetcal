"""E236: direct checks with MarkovMonitor, event-by-event, and API cost measurement."""

import ctypes
import hashlib
import sys
import tracemalloc
from fractions import Fraction as F
from time import perf_counter

import numpy as np
from stream_core import (
    FILTERS,
    LAWS,
    LEVEL,
    MODES,
    _decide,
    _draw,
    api,
    check_generator,
    continuous,
    e,
    event_flags,
    generate,
    planned,
    stop,
)


def peak_rss():
    """Lifetime peak resident set of this process, in bytes."""
    if sys.platform == "win32":
        from ctypes import wintypes as w

        class Memory(ctypes.Structure):
            _fields_ = [("cb", w.DWORD), ("faults", w.DWORD), ("peak", ctypes.c_size_t), ("more", ctypes.c_size_t * 7)]

        info = Memory()
        info.cb = ctypes.sizeof(info)
        handle = ctypes.windll.kernel32.GetCurrentProcess
        handle.restype = w.HANDLE
        fn = ctypes.windll.psapi.GetProcessMemoryInfo
        fn.argtypes = (w.HANDLE, ctypes.POINTER(Memory), w.DWORD)
        if not fn(handle(), ctypes.byref(info), info.cb):
            raise ctypes.WinError()
        return int(info.peak)
    import resource

    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * (1 if sys.platform == "darwin" else 1024)


def warmup():
    # Deterministic paths only. No stream used by the experiment.
    paths = np.array([[0, 0, 0, 1] * 360, [0] * 1440, [0] * 864 + [1, 0] * 288], np.uint8)
    _draw(np.zeros((1, 1440), np.int64), 0, np.zeros(1, np.int64))
    off, t = e.histories(paths)
    for mode in ("planned", "continuous", "continuous_01"):
        hit, _, _ = planned(paths) if mode == "planned" else continuous(paths, mode, 1)
        _decide(off, t, hit, mode == "planned")
    peak_rss()


def check_api(x, offsets, ticks, mode, hits, probes, decisions, rows, pilot):
    worst = 0.0
    fixed_count = 0
    for i in range(rows):
        stop()
        flag_list = event_flags(offsets, ticks, i)
        standalone = api({"x": x[i, :720]}, mode)
        gated = api({"x": x[i, :720]}, mode, True) if pilot else None
        first = [0] * 7
        seen = set()
        for t, (bit, flags) in enumerate(zip(x[i, 720:], flag_list, strict=True), 1):
            row = standalone.update("x", t, str(t), int(bit), flags)
            if 145 <= t <= 336:
                seen.update(flags)
            if mode == "planned":
                e.check((row.p_fixed is not None) == (t == 336), "fixed date")
                fixed_count += int(row.p_fixed is not None)
                allowed = seen
                passed = t == 336 and row.p_fixed <= LEVEL
            else:
                e.check(row.p_fixed is None, "unexpected planned output")
                allowed = flags
                passed = row.p_now <= LEVEL
                err = float(abs(F.from_float(float(probes[i, t - 1])) / row.p_now - 1))
                worst = max(worst, err)
                e.check(err < 1e-9, f"p_now error {err} on row {i} tick {t}")
            e.check(bool(hits[i, t - 1]) == passed, f"threshold on row {i} tick {t}")
            for j, name in enumerate(FILTERS):
                if passed and not first[j] and (j == 0 or (j == 1 and allowed) or name in allowed):
                    first[j] = t
            e.check(row.alert == (first[0] == t) and row.alerted == bool(first[0]), "standalone status")
            if gated is not None:
                other = gated.update("x", t, str(t), int(bit), flags)
                e.check(other.p_now == row.p_now and other.p_fixed == row.p_fixed, "gating alters evidence")
                e.check(other.alert == (first[1] == t) and other.alerted == bool(first[1]), "OR status")
        standalone.close()
        if gated is not None:
            gated.close()
        e.check(first == decisions[i].tolist(), "first qualifying tick")
    return {"ticks": rows * 720, "fixed": fixed_count, "checked_require_flag": pilot, "max_relative_error": worst}


def compute(seed, law, n):
    stop()
    pilot = n == 2
    start = perf_counter()
    x, s, h, dates = generate(seed, law, n)
    offsets, ticks = e.histories(x)
    fast = perf_counter() - start
    reference = 2 if pilot else 8
    audit_rows = 2 if pilot else 1
    e.check_reference(x, offsets, ticks, reference)
    check_generator(seed, law, x[:audit_rows], s[:audit_rows])
    masks = []
    decisions = []
    modes = {}
    original = None
    for mode in MODES[law]:
        stop()
        then = perf_counter()
        hits, probes, meta = planned(x) if mode == "planned" else continuous(x, mode, audit_rows)
        if mode == "continuous":
            original = hits
        elif mode == "continuous_01":
            e.check(not np.any(hits & ~original), "nonmonotone tolerance")
        first = _decide(offsets, ticks, hits, mode == "planned")
        e.check(np.all((first[:, 1:] == 0) | (first[:, 0:1] > 0)), "non-nested whole-period events")
        e.check(np.all((first[:, 2:] == 0) | ((first[:, 1:2] > 0) & (first[:, 1:2] <= first[:, 2:]))), "broken OR")
        masks.append(np.packbits(hits, axis=1))
        decisions.append(first)
        fast += perf_counter() - then
        meta["audit"] = check_api(x, offsets, ticks, mode, hits, probes, first, audit_rows, pilot)
        modes[mode] = meta
    data = {
        "bits": np.packbits(x, axis=1),
        "onset": s,
        "offsets": offsets,
        "tick": ticks,
        "cross": np.stack(masks),
        "first": np.stack(decisions),
    }
    info = {
        "seed": seed,
        "law": LAWS[law],
        "n": n,
        "draw_sha256": h,
        "date_draw_sha256": dates,
        "flags": len(ticks),
        "direct_flags_rows": reference,
        "direct_draw_rows": audit_rows,
        "modes": modes,
    }
    return data, info, {"core_seconds": fast, "total_seconds": perf_counter() - start, "process_peak_bytes": peak_rss()}


def bank_trial(data, mode, measure):
    """The first 100 F paths only. No generator, detector replay or I/O inside timing."""
    stop()
    x = np.unpackbits(data["bits"][:100], axis=1)
    names = [f"адрес-{i}" for i in range(100)]
    refs = {a: x[i, :720] for i, a in enumerate(names)}
    flags = [event_flags(data["offsets"], data["tick"], i) for i in range(100)]
    mode_index = MODES[2].index(mode)
    hits = np.unpackbits(data["cross"][mode_index, :100], axis=1)
    first = data["first"][mode_index, :100, 1]
    result = np.zeros((100, 720), np.uint8)
    mask = np.zeros_like(result)
    if measure:
        tracemalloc.start()
    start = perf_counter()
    monitor = api(refs, mode, True)
    init = perf_counter() - start
    e.check(monitor.threshold == LEVEL, "bank threshold")
    timed = perf_counter()
    closing = None
    for t in range(1, 721):
        if t % 30 == 0:
            stop()
        if t == 336:
            begin = perf_counter()
        for i, name in enumerate(names):
            row = monitor.update(name, t, str(t), int(x[i, 719 + t]), flags[i][t - 1])
            result[i, t - 1] = row.alert
            value = row.p_fixed if mode == "planned" else row.p_now
            mask[i, t - 1] = value is not None and value <= LEVEL
        if t == 336:
            closing = perf_counter() - begin
    updates = perf_counter() - timed
    monitor.close()
    wall = perf_counter() - start
    peak = None
    if measure:
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    e.check(np.array_equal(result, first[:, None] == np.arange(1, 721)), "100-address OR decisions")
    e.check(np.array_equal(mask, hits), "100-address threshold decisions")
    audit = {
        "mode": mode,
        "facts": 72000,
        "alerts": int(result.sum()),
        "flags": sum(len(f) for r in flags for f in r),
        "trace_sha256": hashlib.sha256(result.tobytes() + mask.tobytes()).hexdigest(),
    }
    return {
        "audit": audit,
        "wall_seconds": wall,
        "init_seconds": init,
        "updates_seconds": updates,
        "microseconds_per_fact": updates * 1e6 / 72000,
        "tick336_seconds": closing,
        "python_peak_bytes": peak,
    }
