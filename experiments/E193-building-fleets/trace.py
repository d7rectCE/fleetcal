"""Reconstruct the original hourly availability and exact PH flags for E193."""

import argparse
import io
import json
from pathlib import Path

import numpy as np
from reproduce import HERE, SRC, check, encode, ph, read, sha

FILES = HERE / "results"


def collect():
    names, data, _ = read()
    summary = json.loads((FILES / "summary.json").read_bytes())
    event_index = []
    values = []
    valid = []
    for f, info in enumerate(summary["fleets"]):
        sl = slice(100 * f, 100 * (f + 1))
        check(names[sl] == info["labels"], "names")
        for t, x in enumerate(data[:, :, sl]):
            mask = np.isfinite(x)
            flags = ph(x)
            when, addr = np.where(np.isfinite(flags))
            check(mask[when, addr].all(), "flag on missing input")
            if t < 19:
                np.testing.assert_array_equal(mask.mean(axis=0), info["bank_observed"][t])
                top = float(np.nanmax(flags)) if len(when) else None
                check(top == info["ph"]["scores"][t], "historical maximum")
            else:
                check(mask.sum(axis=0).tolist() == info["hours"][t - 19], "test availability")
                row = info["ph"]["original"][t - 19]
                check(len(when) == row["events"], "flag count")
                check(len(set(addr)) == row["active"], "active")
                check((float(np.nanmax(flags)) if len(when) else None) == row["maximum"], "test maximum")
            valid.append(np.packbits(mask.T, axis=-1))
            index = np.stack((np.full_like(when, f), np.full_like(when, t), when, addr), axis=1)
            event_index.append(index.astype(np.uint16))
            values.append(flags[when, addr])
    buf = io.BytesIO()
    np.savez_compressed(
        buf,
        observed=np.stack(valid).reshape(-1, 22, 100, 90),
        indices=np.concatenate(event_index),
        scores=np.concatenate(values),
    )
    return buf.getvalue(), sum(map(len, values))


def main():
    parser = argparse.ArgumentParser()
    opts = parser.add_mutually_exclusive_group(required=True)
    opts.add_argument("--run", action="store_true")
    opts.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    payload, n = collect()
    dest = FILES / "original-trace.npz"
    status = FILES / "trace-manifest.json"
    if args.run:
        dest.write_bytes(payload)
    check(dest.read_bytes() == payload, "trace replay")
    record = {
        "state": "complete",
        "flags": n,
        "input": sha(SRC),
        "sha256": sha(dest),
        "trace": sha(Path(__file__)),
        "reproduce": sha(HERE / "reproduce.py"),
        "summary": sha(FILES / "summary.json"),
    }
    if args.run:
        status.write_bytes(encode(record))
    check(json.loads(status.read_bytes()) == record, "trace hashes")
    print("E193 trace", n)


if __name__ == "__main__":
    main()
