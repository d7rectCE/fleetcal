"""E265. Fixed pairing with E263, no pointwise data published."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E263-small-sdwpf"
sys.path[:0] = [str(HERE.parent / "E264-block-evidence"), str(OLD)]
from field import batches, pilot, src, stale
from study import compare_api, first, flags_for, peers, save, tally


def load(file):
    return json.loads(file.read_bytes())


def original():
    os.environ["UV_OFFLINE"] = "1"
    assert src.FILE.exists()
    errors, _ = src.data()
    cuts = [pd.Timestamp(z["cut"]) for z in load(src.HERE / "results/periods.json")]
    rows = load(OLD / "results/rows.json")
    delays = {k: stale(errors[k]) for k in list(errors)[:100]}
    x = np.zeros((len(rows), 1440), np.uint8)
    day = x.copy()
    lens = np.array([r["n"] for r in rows])
    for i, r in enumerate(rows):
        cut = cuts[r["period"]]
        k = r["address"]
        series = errors[k]
        head = series[series.index < cut].tail(720)
        tail = series[(series.index >= cut) & (series.index < cut + pd.Timedelta(days=15))].head(720)
        assert len(tail) == lens[i] and head.sum() == r["history"]
        x[i, :720] = head
        x[i, 720 : 720 + len(tail)] = tail
        day[i, 720 : 720 + len(tail)] = delays[k].reindex(tail.index).fillna(tail)
    own = tally(x)
    others = np.repeat(own.reshape(-1, 20, 2, 4).sum(axis=1), 20, axis=0) - own
    digest = hashlib.sha256(x.tobytes() + others.sum(axis=1).tobytes()).hexdigest()
    assert digest == load(OLD / "results/summary.json")["input_sha256"]
    return rows, cuts, x, day, lens, own, others, digest


def describe(t, s):
    dt = t - s
    hit = (dt >= 0) & (dt < 192)
    return {
        "alerts": int((t > 0).sum()),
        "timely": int(hit.sum()),
        "early": int(((t > 0) & (t < s)).sum()),
        "late": int((dt >= 192).sum()),
        "none": int((t == 0).sum()),
        "delay_inclusive": float(dt[hit].mean() + 1) if hit.any() else None,
        "penalized": float(np.where(hit, dt + 1, 192).mean()),
    }, hit


def replay(verify):
    rows, cuts, x, day, lens, own, others, digest = original()
    policies = ["local", "protected"]
    n = len(rows)
    out = {p: {"archive": {}, "swap": {}} for p in policies}
    logs = {}
    for j, key in enumerate(["raw", "day", "flip1", "flip2"]):
        y = x.copy()
        if j == 1:
            y[:, 864:] = day[:, 864:]
        if j > 1:
            y[:, 864:] ^= (np.random.default_rng(26309 + j).integers(7, size=(n, 576)) < 3).astype(np.uint8)
        f = flags_for(y, True) & (np.arange(720)[None, :] < lens[:, None])
        count = np.array([y[i, 864 : 720 + min(336, lens[i])].sum() for i in range(n)])
        assert np.array_equal(count, [r[key][1] for r in rows])
        strong = (count >= 87) & (x[:, :720].sum(axis=1) <= 108) & (lens >= 336)
        for policy in policies:
            t = first(y, f, own, others if policy == "protected" else np.zeros_like(others), 1.25)
            assert np.all(t <= lens)
            assert np.array_equal(t[:100], compare_api(y[:100], f[:100], policy))
            summary, hit = describe(t, 145)
            logs[policy + "/" + key] = t
            raw = logs[policy + "/raw"]
            assert np.array_equal(np.where(t < 145, t, 0), np.where(raw < 145, raw, 0))
            summary.update(
                new=int(sum(hit & ~((raw >= 145) & (raw < 337)))),
                strong=int(strong.sum()),
                strong_hits=int(sum(strong & hit)),
                period_counts=(t > 0).reshape(-1, 100).sum(axis=1).tolist(),
            )
            out[policy]["archive"][key] = summary
            print(policy, key, summary["alerts"], summary["timely"], summary["strong_hits"], flush=True)
    labels = load(src.HERE / "results/labels.json")
    mapping = {(str(cuts[r["period"]]), r["address"]): i for i, r in enumerate(rows)}
    for policy in policies:
        success = 0
        strong = set()
        found = total = 0
        for label in labels:
            pos = mapping[label["period"], label["address"]]
            t = logs[policy + "/raw"][pos]
            ok = label["s"] <= t < label["s"] + 192
            success += int(ok)
            if label["strong"]:
                strong.add(label["period"])
                found += int(ok)
                total += 1
        out[policy]["natural"] = {
            "labels": len(labels),
            "timely": success,
            "strong": total,
            "strong_periods": len(strong),
            "strong_hits": found,
            "verdict": "open" if len(strong) < 5 else "pass" if found >= 0.8 * total else "fail",
        }
    for seed in [26331, 26332]:
        data = list(batches(seed, 2, n))
        y, s, model, flags = [np.concatenate(col) for col in zip(*data, strict=True)]
        assert np.array_equal(s, [r[f"{seed}-model"][0] for r in rows])
        rng = np.random.default_rng([seed, 2, 2])
        # Match the E260 uint16 draw boundaries, including the final partial batch.
        synthetic = np.concatenate(
            [peers(rng.integers(400, size=(len(part[0]), 19, 720), dtype=np.uint16) * 5, 0, 0, 19) for part in data]
        )
        assert np.array_equal(synthetic.sum(axis=1), model)
        for policy in policies:
            entry = {}
            for tag, h in [("model", synthetic), ("real", others)]:
                t = first(y, flags, tally(y), h if policy == "protected" else np.zeros_like(h), 1.25)
                logs[f"{policy}/{seed}/{tag}"] = t
                entry[tag], hit = describe(t, s)
                if tag == "model":
                    base = hit.copy()
                elif policy == "local":
                    assert np.array_equal(logs[f"{policy}/{seed}/model"], t)
            entry.update(lost=int((base & ~hit).sum()), gained=int((hit & ~base).sum()))
            out[policy]["swap"][str(seed)] = entry
            print(policy, seed, entry, flush=True)
    for policy in policies:
        out[policy]["swap_pass"] = all(z["real"]["timely"] >= 0.8 * n for z in out[policy]["swap"].values())
    save("ticks.npy", np.column_stack(list(logs.values())), verify, HERE)
    save("summary.json", {"n": n, "columns": list(logs), "input_sha256": digest, "policies": out}, verify, HERE)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    args = p.add_mutually_exclusive_group(required=True)
    args.add_argument("--main", action="store_true")
    args.add_argument("--verify", action="store_true")
    a = p.parse_args()
    pilot(True)
    replay(a.verify)
