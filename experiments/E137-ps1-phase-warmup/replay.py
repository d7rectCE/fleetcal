"""Staged E137 PS1 phase-warmup random-role experiment."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import secrets
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import river
from river.drift import KSWIN, PageHinkley

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
ARCHIVE = HERE.parent / "E05J-real-score-transfer" / "input" / "hydraulics.zip"
ARCHIVE_SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
PROFILE_SHA = "867987ca884b2f0fd607ad3918329eba887d095af2befa21122cea518eaa584a"
ORD6_SHA = "2e228bff736851c190c4e0de325d4c15dfd4c12e2e9447e516f3c9d41232ace7"
FIT_CONTEXTS = [
    (100, 80, 90),
    (100, 73, 115),
    (100, 73, 100),
    (100, 100, 130),
    (20, 90, 90),
    (20, 90, 100),
    (100, 90, 115),
    (3, 80, 130),
]
PH_GRID = (50.0, 100.0, 200.0, 400.0, 800.0)
KS_GRID = (0.0005, 0.001, 0.005, 0.01, 0.05)
PH_KW = {"min_instances": 30, "delta": 0.005, "alpha": 0.9999, "mode": "up"}
M = RESULTS / "metadata-manifest.json"
P = RESULTS / "preregistration.json"
S = RESULTS / "toy-smoke.json"
F = RESULTS / "fit-freeze.json"
R = RESULTS / "randomization-receipt.json"
C = RESULTS / "randomized-result.json"
E = RESULTS / "role-enumeration.json"
U = RESULTS / "summary.json"


def cb(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def shab(x):
    return hashlib.sha256(x).hexdigest()


def shaf(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def readj(p):
    return json.loads(p.read_text(encoding="utf-8"))


def new(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    b = cb(x)
    with p.open("xb") as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    return shab(b)


def vers():
    return {"python": platform.python_version(), "numpy": np.__version__, "river": river.__version__}


def meta_objects():
    if shaf(ARCHIVE) != ARCHIVE_SHA:
        raise ValueError("archive hash")
    with ZipFile(ARCHIVE) as z:
        raw = z.read("profile.txt")
    if shab(raw) != PROFILE_SHA:
        raise ValueError("profile hash")
    a = np.loadtxt(io.BytesIO(raw), dtype=int)
    groups = {}
    for n, row in enumerate(a):
        c, v, pump, acc, stable = map(int, row)
        if stable == 0 and pump in (0, 1, 2):
            groups.setdefault((c, v, acc, pump), []).append(n)
    contexts = sorted({k[:3] for k in groups})
    if len(contexts) != 48:
        raise ValueError("48 contexts required")
    rows5 = {(c, p): groups[(*c, p)][4] for c in contexts for p in (0, 1, 2)}
    rows6 = {(c, p): groups[(*c, p)][5] for c in contexts for p in (0, 1, 2)}
    arr = [[*c, *[rows6[(c, p)] for p in (0, 1, 2)]] for c in contexts]
    if shab(cb(arr)) != ORD6_SHA:
        raise ValueError("ordinal-6 manifest hash")
    first = {groups[(*c, p)][0] for c in contexts for p in (0, 1, 2)}
    last = {groups[(*c, p)][-1] for c in contexts for p in (0, 1, 2)}
    ordinal6_rows = {value for row in arr for value in row[3:]}
    if ordinal6_rows & (first | last | set(rows5.values())):
        raise ValueError("ordinal reuse")
    tests = sorted(c for c in contexts if c not in FIT_CONTEXTS)
    fit_rows = [[*c, *[rows5[(c, p)] for p in (0, 1, 2)]] for c in FIT_CONTEXTS]
    manifest = {
        "schema": "fleetcal.e137.metadata.v1",
        "ordinal6_sha256": ORD6_SHA,
        "ordinal6": arr,
        "fit_ordinal5": fit_rows,
        "test_contexts": [list(c) for c in tests],
        "reuse_audit": {
            "first_fifth_last_intersection": 0,
            "known_prior_loaders": "first/last or E136 ordinal5 only",
            "status": "passed",
        },
    }
    prereg = {
        "schema": "fleetcal.e137.prereg.v1",
        "code_sha256": shaf(Path(__file__)),
        "metadata_sha256": shab(cb(manifest)),
        "archive_sha256": ARCHIVE_SHA,
        "versions": vers(),
        "gate": {"coverage": 8, "weak_native_by30": 2},
        "candidate": {
            "ph": PH_KW | {"threshold": 50},
            "eligible": [10, 60],
            "P0": "native upper PH strength",
            "P1": "z at same flag",
        },
        "baselines": {"ph": PH_GRID, "kswin": KS_GRID},
        "embargo": "ordinal6 only after fit ready and durable receipt; E136 ordinal5 confirmation never read",
    }
    return manifest, prereg


def frozen():
    m, p = meta_objects()
    if M.read_bytes() != cb(m) or P.read_bytes() != cb(p):
        raise ValueError("freeze mismatch")
    return m, p


def stage_metadata():
    m, p = meta_objects()
    return {"status": "frozen", "metadata": new(M, m), "prereg": new(P, p), "ordinal6": 144, "test_contexts": 40}


def rowmaps(m):
    r5 = {tuple(x[:3]): {p: x[3 + p] for p in (0, 1, 2)} for x in m["fit_ordinal5"]}
    r6 = {tuple(x[:3]): {p: x[3 + p] for p in (0, 1, 2)} for x in m["ordinal6"]}
    return r5, r6


def load_rows(indices):
    out = {}
    with ZipFile(ARCHIVE) as z, z.open("PS1.txt") as f:
        for n, line in enumerate(f):
            if n in indices:
                x = np.fromstring(line.decode("ascii"), sep=" ")
                if len(x) != 6000 or not np.isfinite(x).all():
                    raise ValueError(f"bad row {n}")
                out[n] = x.reshape(60, 100).mean(1)
                if len(out) == len(indices):
                    break
    if set(out) != set(indices):
        raise ValueError("missing rows")
    return out


def X(cs):
    return np.array([[1, c / 100, v / 100, a / 100] for c, v, a in cs])


def model(cs, y):
    x = X(cs)
    if np.linalg.matrix_rank(x) != 4:
        raise ValueError("rank")
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    r = y - x @ b
    q = np.quantile(r, [0.25, 0.75], method="linear")
    return b, max(1e-6, float(q[1] - q[0]))


def zp(c, y, b, s):
    return np.maximum(0, (X([c]) @ b)[0] - y) / s


def warm100(w):
    return np.tile(np.asarray(w), 2)[-100:]


def ksseed():
    return int.from_bytes(hashlib.sha256(b"fleetcal:E137:kswin\0" + shaf(M).encode()).digest()[:8], "big") % (2**32)


def events(z, w, kind="ph", parameter=50.0, seed=0):
    if kind == "ph":
        d = PageHinkley(threshold=float(parameter), **PH_KW)
    else:
        d = KSWIN(alpha=float(parameter), window_size=100, stat_size=30, seed=int(seed))
    for x in w:
        d.update(float(x))
    out = []
    for t, x in enumerate(z, 1):
        d.update(float(x))
        if d.drift_detected and t >= 10:
            p0 = float(d._sum_increase - d._min_increase) if kind == "ph" else None
            out.append({"t": t, "P0": p0, "P1": float(x)})
    return out


def manual_ph(v):
    n = 0
    mean = inc = 0.0
    low = float("inf")
    reset = True
    out = []
    for x in v:
        if reset:
            n = 0
            mean = inc = 0.0
            low = float("inf")
            reset = False
        n += 1
        mean += (x - mean) / n
        inc = 0.9999 * inc + (x - mean) - 0.005
        low = min(low, inc)
        flag = n >= 30 and inc - low > 50
        out.append((flag, inc - low))
        reset = flag
    return out


def stage_smoke():
    frozen()
    w = np.arange(60, dtype=float) / 100
    z = np.r_[np.zeros(19), np.full(41, 200.0)]
    ev = events(z, warm100(w))
    vals = np.r_[warm100(w), z]
    d = PageHinkley(threshold=50, **PH_KW)
    native = []
    for x in vals:
        d.update(float(x))
        native.append((bool(d.drift_detected), float(d._sum_increase - d._min_increase)))
    man = manual_ph(vals)
    if [x[0] for x in native] != [x[0] for x in man] or not np.allclose(
        [x[1] for x in native], [x[1] for x in man], atol=1e-12
    ):
        raise AssertionError("PH parity")
    if not ev or any(set(x) != {"t", "P0", "P1"} for x in ev):
        raise AssertionError("events")
    bank = np.arange(39.0)
    p2 = (1 + sum(bank >= 38)) / 40
    p3 = (1 + sum(bank >= 37)) / 40
    if p2 != 0.05 or p3 != 0.075 or R.exists():
        raise AssertionError("rank/embargo")
    x = {
        "status": "passed",
        "no_signal": True,
        "ph_updates": 160,
        "native_flags": len(ev),
        "first": ev[0]["t"],
        "ties": [p2, p3],
        "kswin_seed": ksseed(),
        "receipt_absent": True,
    }
    new(S, x)
    return x


def fit_warm(i, cs, healthy):
    curves = []
    for j in range(8):
        if j == i:
            continue
        keep = [k for k in range(8) if k not in (i, j)]
        b, s = model([cs[k] for k in keep], healthy[keep])
        curves.append(zp(cs[j], healthy[j], b, s))
    return np.median(curves, axis=0)


def final_warm(cs, healthy):
    curves = []
    for j in range(8):
        keep = [k for k in range(8) if k != j]
        b, s = model([cs[k] for k in keep], healthy[keep])
        curves.append(zp(cs[j], healthy[j], b, s))
    return np.median(curves, axis=0)


def stage_fit():
    m, p = frozen()
    if not S.exists():
        raise RuntimeError("smoke first")
    r5, _ = rowmaps(m)
    need = {r5[c][q] for c in FIT_CONTEXTS for q in (0, 1, 2)}
    raw = load_rows(need)
    paths = np.array([[raw[r5[c][q]] for q in (0, 1, 2)] for c in FIT_CONTEXTS])
    healthy = paths[:, 0]
    seed = ksseed()
    records = []
    for i, c in enumerate(FIT_CONTEXTS):
        keep = [k for k in range(8) if k != i]
        b, s = model([FIT_CONTEXTS[k] for k in keep], healthy[keep])
        w = fit_warm(i, FIT_CONTEXTS, healthy)
        for q in (0, 1, 2):
            z = zp(c, paths[i, q], b, s)
            for policy, warm in (("zero", np.zeros(100)), ("phase", warm100(w))):
                records.append({"fold": i, "pump": q, "policy": policy, "scale": s, "events": events(z, warm)})
    phase = [r for r in records if r["policy"] == "phase"]
    weak30 = sum(r["pump"] == 1 and any(e["t"] <= 30 for e in r["events"]) for r in phase)

    def base(kind, param):
        ss = []
        for i, c in enumerate(FIT_CONTEXTS):
            keep = [k for k in range(8) if k != i]
            b, s = model([FIT_CONTEXTS[k] for k in keep], healthy[keep])
            w = warm100(fit_warm(i, FIT_CONTEXTS, healthy))
            ss.append([events(zp(c, paths[i, q], b, s), w, kind, param, seed) for q in (0, 1, 2)])
        return {
            "parameter": param,
            "healthy": sum(bool(x[0]) for x in ss),
            "weak30": sum(any(e["t"] <= 30 for e in x[1]) for x in ss),
            "weak60": sum(bool(x[1]) for x in ss),
        }

    ph = [base("ph", x) for x in PH_GRID]
    ks = [base("kswin", x) for x in KS_GRID]
    eph = [x for x in ph if x["healthy"] == 0]
    eks = [x for x in ks if x["healthy"] == 0]
    sph = max(eph, key=lambda x: (x["weak30"], x["weak60"], x["parameter"]), default=None)
    sks = max(eks, key=lambda x: (x["weak30"], x["weak60"], -x["parameter"]), default=None)
    b, s = model(FIT_CONTEXTS, healthy)
    w = final_warm(FIT_CONTEXTS, healthy)
    status = "ready" if weak30 >= 2 else "stop_fit_gate"
    x = {
        "schema": "fleetcal.e137.fit.v1",
        "status": status,
        "code_sha256": p["code_sha256"],
        "prereg_sha256": shaf(P),
        "metadata_sha256": shaf(M),
        "archive_sha256": ARCHIVE_SHA,
        "versions": vers(),
        "rows_read": sorted(need),
        "confirmation_read": False,
        "coverage": 8,
        "weak_native_by30": weak30,
        "gate_required": 2,
        "profile_beta": b.tolist(),
        "profile_scale": s,
        "warm_curve": w.tolist(),
        "warm100": warm100(w).tolist(),
        "events": records,
        "ph_candidates": ph,
        "kswin_candidates": ks,
        "selected_ph": sph,
        "selected_kswin": sks,
        "kswin_seed": seed,
    }
    new(F, x)
    return x


def bindings():
    m, p = frozen()
    f = readj(F)
    if f["status"] != "ready" or shaf(Path(__file__)) != p["code_sha256"]:
        raise RuntimeError("not ready")
    return (
        m,
        f,
        {
            "code": shaf(Path(__file__)),
            "prereg": shaf(P),
            "metadata": shaf(M),
            "fit": shaf(F),
            "archive": shaf(ARCHIVE),
            "versions": vers(),
        },
    )


def stage_draw():
    _, _, b = bindings()
    if R.exists():
        x = readj(R)
        if x["bindings"] != b:
            raise RuntimeError("bad receipt")
        return {"status": "existing", "J": x["J"]}
    j = secrets.randbelow(40)
    x = {
        "schema": "fleetcal.e137.receipt.v1",
        "J": j,
        "bindings": b,
        "api": "secrets.randbelow",
        "python": sys.version,
        "os": os.name,
        "external_seed": False,
    }
    data = cb(x)
    fd = os.open(R, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)
    return {"status": "drawn", "J": j, "sha256": shab(data)}


def rank_result(ev, bank, key):
    run = None
    trace = []
    rel = None
    prel = None
    for e in ev:
        run = e[key] if run is None else max(run, e[key])
        p = (1 + sum(x is not None and x >= run for x in bank)) / 40
        trace.append({"t": e["t"], "score": e[key], "running": run, "p": p})
        if rel is None and p <= 0.05:
            rel = e["t"]
            prel = p
    return {
        "release": rel,
        "p_at_release": prel,
        "p_full": min((x["p"] for x in trace), default=1.0),
        "maximum": run,
        "trace": trace,
    }


def final_events(c, y, f):
    return events(zp(c, y, np.array(f["profile_beta"]), f["profile_scale"]), np.array(f["warm100"]))


def stage_confirm():
    m, f, b = bindings()
    if not R.exists() or C.exists():
        raise RuntimeError("receipt required / result exists")
    receipt = readj(R)
    tests = [tuple(x) for x in m["test_contexts"]]
    _, r6 = rowmaps(m)
    j = receipt["J"]
    need = {r6[c][0] for i, c in enumerate(tests) if i != j} | {r6[tests[j]][1]}
    raw = load_rows(need)
    banks = {"P0": [], "P1": []}
    for i, c in enumerate(tests):
        if i == j:
            continue
        ev = final_events(c, raw[r6[c][0]], f)
        for k, values in banks.items():
            values.append(max((e[k] for e in ev), default=None))
    ev = final_events(tests[j], raw[r6[tests[j]][1]], f)
    p0 = rank_result(ev, banks["P0"], "P0")
    p1 = rank_result(ev, banks["P1"], "P1")
    x = {
        "schema": "fleetcal.e137.randomized.v1",
        "bindings": b | {"receipt": shaf(R)},
        "J": j,
        "context": list(tests[j]),
        "rows_read": sorted(need),
        "healthy_J_read": False,
        "other_weak_read": False,
        "strong_read": False,
        "bank": banks,
        "events": ev,
        "P0": p0,
        "P1": p1,
        "primary": "P1",
        "formal": "GO" if p1["p_full"] <= 0.05 else "NO-GO",
    }
    new(C, x)
    return x


def stage_enumerate():
    m, f, b = bindings()
    if not C.exists() or E.exists():
        raise RuntimeError("sealed confirmation required")
    tests = [tuple(x) for x in m["test_contexts"]]
    _, r6 = rowmaps(m)
    need = {r6[c][q] for c in tests for q in (0, 1, 2)}
    raw = load_rows(need)
    all_ev = [[final_events(c, raw[r6[c][q]], f) for q in (0, 1, 2)] for c in tests]
    maxima = {k: [max((e[k] for e in row[0]), default=None) for row in all_ev] for k in ("P0", "P1")}
    rec = []
    for i, c in enumerate(tests):
        rr = {"role": i, "context": list(c)}
        for q, name in enumerate(("healthy", "weak", "strong")):
            rr[name] = {
                k: rank_result(all_ev[i][q], [x for n, x in enumerate(maxima[k]) if n != i], k) for k in ("P0", "P1")
            }
        rec.append(rr)
    sealed = readj(C)
    j = sealed["J"]
    if (
        rec[j]["weak"]["P1"]["p_full"] != sealed["P1"]["p_full"]
        or rec[j]["weak"]["P1"]["release"] != sealed["P1"]["release"]
    ):
        raise AssertionError("J mismatch")
    totals = {}
    for k in ("P0", "P1"):
        totals[k] = {
            s: {
                "by30": sum(r[s][k]["release"] is not None and r[s][k]["release"] <= 30 for r in rec),
                "by60": sum(r[s][k]["release"] is not None for r in rec),
            }
            for s in ("healthy", "weak", "strong")
        }
    utility = (
        totals["P1"]["healthy"]["by60"] <= min(2, totals["P0"]["healthy"]["by60"])
        and totals["P1"]["weak"]["by60"] >= totals["P0"]["weak"]["by60"]
        and totals["P1"]["weak"]["by30"] >= totals["P0"]["weak"]["by30"] + 8
    )
    x = {
        "schema": "fleetcal.e137.enumeration.v1",
        "bindings": b | {"randomized": shaf(C)},
        "coverage": {"P0": 40, "P1": 40},
        "totals": totals,
        "utility_go": utility,
        "J_reproduced": True,
        "records": rec,
        "practical_baselines": {
            "selected_ph": f["selected_ph"],
            "selected_kswin": f["selected_kswin"],
            "claim_allowed": f["selected_ph"] is not None and f["selected_kswin"] is not None,
        },
    }
    new(E, x)
    summary = {
        "formal_P1": sealed["formal"],
        "utility_P1_vs_P0": "GO" if utility else "NO-GO",
        "overall": "GO" if utility and sealed["formal"] == "GO" else "NO-GO",
        "J": j,
        "totals": totals,
        "future_operation": "NOT ESTABLISHED",
    }
    new(U, summary)
    return summary


def stage_verify():
    m, p = frozen()
    out = {
        "code": shaf(Path(__file__)) == p["code_sha256"],
        "ordinal6": m["ordinal6_sha256"] == ORD6_SHA,
        "read_only": True,
    }
    if F.exists():
        out |= {"fit_status": readj(F)["status"], "confirmation_read": readj(F)["confirmation_read"]}
    if C.exists():
        c = readj(C)
        out["P1_recomputed"] = rank_result(c["events"], c["bank"]["P1"], "P1") == c["P1"]
    if E.exists():
        out["J_reproduced"] = readj(E)["J_reproduced"]
    if not all(v for k, v in out.items() if k in ("code", "ordinal6", "P1_recomputed", "J_reproduced")):
        raise AssertionError(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    for n in ("metadata", "smoke", "fit", "draw", "confirm", "enumerate", "verify"):
        g.add_argument("--" + n, action="store_true")
    a = ap.parse_args()
    n = next(n for n in ("metadata", "smoke", "fit", "draw", "confirm", "enumerate", "verify") if getattr(a, n))
    print(json.dumps(globals()["stage_" + n](), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
