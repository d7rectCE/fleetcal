"""E267: chronological grouping, independent diagnostic window, paired replay."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results"
OLD = HERE.parent / "E263-small-sdwpf"
sys.path[:0] = [str(CODE), str(OLD)]
import field as old

from fleetcal.group_audit import assess


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(name, data, verify):
    path = OUT / name
    OUT.mkdir(exist_ok=True)
    raw = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    if verify or path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"{name} mismatch")
    else:
        with path.open("xb") as f:
            f.write(raw)


def pilot(verify):
    res = {}
    u = np.random.default_rng(26701).random((100, 3000))
    for label, x in [
        ("independent", u < 0.5),
        ("different", u < np.where(np.arange(100)[:, None] % 2, 0.2, 0.8)),
        ("shared", np.repeat(u[:1] < 0.5, 100, axis=0)),
    ]:
        a = assess({str(i): row.astype(int) for i, row in enumerate(x)}, 1500)
        ids = a["plans"]["id"]
        res[label] = {
            "id_rejected": ids["rejected_groups"],
            "edges": a["conflicts"]["edges"],
            "clique": a["conflicts"]["clique"],
            "status": a["status"],
        }
        if label == "independent":
            assert not ids["rejected_groups"]
        elif label == "different":
            assert all(t["heterogeneity"]["reject"] for t in ids["tests"])
        else:
            assert len(a["conflicts"]["clique"]) == 6 and a["conflicts"]["edges"] == 4950
    write("pilot.json", res, verify)
    print(res, flush=True)


def evaluate(x, dates, flags, n, bank, cal):
    r = old.select(x, flags, bank, old.WEIGHTS, old.PARAM, old.LOG)[:, 0]
    b = old.index(r)
    ok = (b >= 0) & (np.array(cal["tail"])[b] <= 0.0005) & (r[:, 0] <= n)
    tick = np.where(ok, r[:, 0], 0).astype(int)
    return tick, (tick >= dates) & (tick < dates + 192)


def main(verify):
    os.environ["UV_OFFLINE"] = "1"
    if not old.src.FILE.exists():
        raise FileNotFoundError(old.src.FILE)
    base = old.OLD
    calpath = HERE.parent / "E262-small-stress/results/cal-0.json"
    files = [
        base / "run.py",
        base / "extract.py",
        base / "results/periods.json",
        old.src.FILE,
        calpath,
        OLD / "field.py",
        OLD / "results/rows.json",
        CODE / "fleetcal/group_audit.py",
        HERE / "README.md",
        HERE / "run.py",
    ]
    for folder in ["E234-flag-ceiling", "E249-deadline-mixture", "E250-stopping-bound", "E260-small-deadline"]:
        files.extend(sorted((HERE.parent / folder).glob("*.py")))
    hashes = {str(f.relative_to(CODE).as_posix()): digest(f) for f in files}
    cal = json.loads(calpath.read_bytes())
    assert cal["seed"] == 26221
    errors, meta = old.src.data()
    cuts = [pd.Timestamp(d["cut"]) for d in json.loads((base / "results/periods.json").read_bytes())]
    assert len(cuts) == 23 and all(t == cuts[0] + pd.Timedelta(days=15 * i) for i, t in enumerate(cuts))
    names = list(errors)[:100]
    ix = pd.date_range(cuts[0], cuts[10], freq="10min", inclusive="left")
    assert len(ix) == 150 * 144
    series = {k: errors[k].reindex(ix, fill_value=-1).to_numpy() for k in names}
    a = assess(series, 6 * 15 * 144)
    write("audit.json", a, verify)
    print("screen", a["status"], "missing", a["insufficient"], "edges", a["conflicts"]["edges"], flush=True)
    ref_rows = json.loads((OLD / "results/rows.json").read_bytes())[1100:]
    assert len(ref_rows) == 1200
    x = np.zeros((1200, 1440), np.uint8)
    n = np.zeros(1200, int)
    first = []
    for i, r in enumerate(ref_rows):
        k = names[i % 100]
        assert r["period"] == 11 + i // 100 and r["address"] == k
        cut = cuts[r["period"]]
        b = errors[k]
        ref = b[b.index < cut].tail(720)
        ctl = b[(b.index >= cut) & (b.index < cut + pd.Timedelta(days=15))].head(720)
        assert len(ref) == 720 and ix[-1] < ref.index[0] <= ref.index[-1] < ctl.index[0]
        assert int(ref.sum()) == r["history"] and len(ctl) == r["n"]
        first.append(ref.index[0])
        x[i, :720] = ref.values
        x[i, 720 : 720 + len(ctl)] = ctl.values
        n[i] = len(ctl)
    cnt = np.array([np.bincount(2 * row[:719] + row[1:720], minlength=4) for row in x]).reshape(12, 100, 4)
    off, ticks = old.e.histories(x)
    flags = old.mask(off, ticks) & (np.arange(720)[None, :] < n[:, None])
    banks = {}
    report = {
        "md5": meta["md5"],
        "first_history": str(min(first)),
        "last_screen": str(ix[-1]),
        "n": len(n),
        "complete": int((n == 720).sum()),
        "raw": {},
        "paired": {},
    }
    logs = [{"period": r["period"], "address": r["address"], "n": r["n"]} for r in ref_rows]
    for key, p in a["plans"].items():
        bank = np.zeros_like(cnt)
        for group in p["groups"]:
            ids = [names.index(k) for k in group]
            bank[:, ids] = cnt[:, ids].sum(axis=1, keepdims=True) - cnt[:, ids]
        assert (bank.sum(axis=-1) == 19 * 719).all()
        banks[key] = bank.reshape(-1, 4)
        t, _ = evaluate(x, np.full(len(x), 145), flags, n, banks[key], cal)
        if key == "id":
            assert t.tolist() == [r["raw"][0] for r in ref_rows]
        report["raw"][key] = int((t > 0).sum())
        for row, v in zip(logs, t, strict=True):
            row[key] = int(v)
    for seed in [26331, 26332]:
        data = list(old.batches(seed, 2, 2300))
        paths, dates, model, flags = [np.concatenate(col)[1100:].copy() for col in zip(*data, strict=True)]
        entry = {}
        for key, bank in {"model": model, **banks}.items():
            t, hit = evaluate(paths, dates, flags, np.full(len(n), 720), bank, cal)
            if key in ("model", "id"):
                col = f"{seed}-" + ("real" if key == "id" else "model")
                assert [(int(s), int(v)) for s, v in zip(dates, t, strict=True)] == [
                    tuple(r[col][:2]) for r in ref_rows
                ]
            if key == "id":
                base_hits = hit.copy()
            entry[key] = {
                "timely": int(hit.sum()),
                "early": int(((t > 0) & (t < dates)).sum()),
                "late": int((t >= dates + 192).sum()),
                "none": int((t == 0).sum()),
            }
            if key != "model":
                entry[key].update(gained=int((~base_hits & hit).sum()), lost=int((base_hits & ~hit).sum()))
            for row, s, v in zip(logs, dates, t, strict=True):
                row.setdefault(str(seed), {"s": int(s)})[key] = int(v)
        report["paired"][str(seed)] = entry
        print(seed, {k: v["timely"] for k, v in entry.items()}, flush=True)
    report["transfer_pass"] = all(e["joint"]["timely"] >= 0.8 * len(n) for e in report["paired"].values())
    write("rows.json", logs, verify)
    write("summary.json", report, verify)
    write(
        "manifest.json",
        {
            "status": "complete",
            "inputs": hashes,
            "versions": [sys.version.split()[0], np.__version__, scipy.__version__, pd.__version__],
            "outputs": {f: digest(OUT / f) for f in ["pilot.json", "rows.json", "audit.json", "summary.json"]},
        },
        verify,
    )
    print("verified" if verify else "complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group(required=True)
    for arg in ("main", "pilot", "verify"):
        args.add_argument("--" + arg, action="store_true")
    options = parser.parse_args()
    pilot(options.verify)
    if not options.pilot:
        main(options.verify)
