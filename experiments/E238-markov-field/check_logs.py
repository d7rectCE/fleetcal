"""Read-only cross-check from E233 markers, recorded E238 events and transition tables.

Uses no code from the field calculation. Reconstructs all p_fixed via the
step-07 terminal-class implementation, including the free split bit.
"""

import gzip
import json
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))

from tools.markov_terminal import terminal_rank_counts

D = ("adwin", "ddm", "ph", "cusum", "zmax")
RULES = ("standalone", "or", *D)


def require(ok):
    if not ok:
        raise ArithmeticError("journal mismatch")


def read(name):
    path = HERE / name
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes())


def flags(block):
    mask = {d: set() for d in D}
    for t, i, names, p in block["flags"]:
        require(block["p_now"][t - 1] == p and i == block["start"] + t - 1 and len(names) == len(set(names)))
        for d in names:
            mask[d].add(t)
    mask["or"] = set.union(*mask.values())
    require(len(mask["or"]) == len(block["flags"]))
    for d, values in mask.items():
        require(min(values, default=None) == block["raw_first"][d])
    mask["standalone"] = set(range(1, len(block["p_now"]) + 1))
    return mask


def plan(row):
    before, after = (row["profile"][n] for n in ("before", "after"))
    pre = before["transitions"]
    post = after["transitions"]
    start = before["errors"] - pre[1] - pre[3]
    require(sum(pre) == 863 and sum(post) == 192 and post[1] + post[3] == after["errors"])
    total = [a + b for a, b in zip(pre, post, strict=True)]
    p = terminal_rank_counts(start, total, post, (F(3, 50), F(33, 50)), (F(9, 50), F(39, 50))).p
    block = row["planned"]
    require(block["start"] == row["index"] - 144 and F(block["p_fixed"]) == p)
    mask = flags(block)
    for d in RULES:
        decision = 336 if p <= F(1, 2000) and max(mask[d], default=0) >= 145 else None
        require(block["alerts"][d] == decision)
    return block["alerts"]


def main():
    old = read("../E233-block-labels/results/details.json")
    s = read("report/summary.json")
    counts = Counter()
    for j, item in enumerate(read("results/manifest.json")["files"]):
        if (CODE / "docs/research/markov-selective/night/STOP").exists():
            raise InterruptedError
        name = item["name"]
        source = item["source"]
        truth = old[source][name]
        rows = read(f"results/windows-{j}.json.gz")
        blocks = read(f"results/continuous-{j}.json.gz")
        reference = s["by_file"][name]
        issues = {d: set() for d in RULES}
        all_cross = set()
        found = Counter()
        retrospective = Counter()
        for k, (b, previous) in enumerate(zip(blocks, truth["paths"], strict=True), 1):
            require(b["start"] == 720 * k == previous["start"] and len(b["p_now"]) == 720)
            mask = flags(b)
            for d in D[:3]:
                require(sorted(mask[d]) == previous["flags"][d])
            crossing = {i for i, v in enumerate(b["p_now"], 1) if Decimal(v) <= Decimal("0.0005")}
            require(sorted(crossing) == b["crossings"])
            all_cross.update(k * 720 + t - 1 for t in crossing)
            for d in RULES:
                tick = min(crossing & mask[d], default=None)
                require(b["alerts"][d] == tick)
                if tick is not None:
                    issues[d].add(k * 720 + tick - 1)
            counts["ticks"] += 720
            counts["flag_ticks"] += len(mask["or"])
            counts["flags_with_multiplicity"] += sum(len(mask[d]) for d in D)
        for row, marker in zip(rows, truth["markers"], strict=True):
            a = marker["index"]
            end = marker["stop_exclusive"]
            require(row["index"] == a and row["stop_exclusive"] == end)
            ticks = row["likelihood"]["ticks"]
            require([v[0] for v in ticks] == list(range(max(a, 720), min(end, (len(blocks) + 1) * 720))))
            counts["diagnostics"] += len(ticks)
            for v in ticks:
                require(v[8] >= v[9] >= v[10] >= v[11] == int(v[0] in all_cross))
            for d in RULES:
                matches = sorted(issues[d].intersection(range(a, end)))
                hit = row["alerts"][d]
                require(bool(matches) == bool(hit))
                if matches:
                    require(hit["lag"] == matches[0] - a and hit["count"] == len(matches))
                    found[d] += 1
            if a >= 864 and end == a + 192:
                for d, v in plan(row).items():
                    retrospective[d] += v is not None
                counts["terminal_ranks"] += 1
            else:
                require(row["planned"] is None)
        for d in RULES:
            require(found[d] == reference["alerts"][d]["hits"] and len(issues[d]) == reference["alerts"][d]["count"])
            require(retrospective[d] == reference["planned"]["alerts"][d])
        counts[source + " hits"] += found["or"]
    for k, row in s["by_source"].items():
        require(counts[k + " hits"] == row["alerts"]["or"]["hits"])
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
