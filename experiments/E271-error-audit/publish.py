"""Read the frozen E271 ledger, print the audit and export descriptive tables."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RES = HERE / "results"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def transitions(profile):
    out = {}
    for key, counts in zip(("a", "b"), profile["transitions"], strict=True):
        n = sum(counts)
        rate = counts[1] / n if n else None
        if rate != profile[key]:
            raise ValueError(f"{key} mismatch")
        out[key] = {"ones": counts[1], "n": n, "rate": rate}
    return out


def describe(rows):
    out = {"events": len(rows), "median_width": median(v["w"] for v in rows)}
    for key in ("a", "b"):
        pairs = [(v["before"][key], v["after"][key]) for v in rows]
        shifts = [b - a for a, b in pairs if a is not None and b is not None]
        out[key] = {
            "paired": len(shifts),
            "increased": sum(d > 0 for d in shifts),
            "median_change": median(shifts) if shifts else None,
        }
    for key, pred in (
        ("up", lambda v: v["delta"] > 0),
        ("other", lambda v: v["delta"] <= 0),
        ("up10", lambda v: 10 * (v["after"]["errors"] - v["before"]["errors"]) >= v["w"]),
    ):
        hits = [v["flags"]["or"] for v in rows if pred(v)]
        out[key] = {
            "n": len(hits),
            "after": sum(d is not None for _, d in hits),
            "after_only": sum(not old and d is not None for old, d in hits),
        }
    return out


def build():
    man = read(RES / "manifest.json")
    for folder, section in ((RES, "outputs"), (HERE.parents[1], "input")):
        for name, sha in man[section].items():
            if digest(folder / name) != sha:
                raise ValueError(f"changed {name}")
    summary = read(RES / "summary.json")
    streams, marks = [], []
    for name in sorted(man["outputs"]):
        if name in ("pilot.json", "summary.json"):
            continue
        row = read(RES / name)
        t = row["full"]
        info = row["info"]
        streams.append(
            {
                "source": row["source"],
                "name": row["name"],
                "file": name,
                "facts": t["n"],
                "errors": t["errors"],
                "transitions": transitions(t),
                "rejections": [k for k, x in t["log_e"].items() if x >= summary["log_e_cutoff"]],
                "flags": row["flags"],
                "constant_errors": info.get("constant_errors"),
                "confusion_matrix": info.get("confusion_matrix"),
            }
        )
        marks.extend(row.get("events", []))
    tables = {}
    for group, data in summary["events"].items():
        tables[group] = {}
        for width in ("192", "48"):
            items = [e[width] for e in marks if e["group"] == group]
            table = describe(items)
            for key in ("up", "other", "up10"):
                if table[key]["after"] != data[width]["or_" + key]:
                    raise ValueError(f"{group} {width} {key}")
            tables[group][width] = table
    return {
        "manifest_sha256": digest(RES / "manifest.json"),
        "streams": streams,
        "descriptive_events": tables,
        "summary": summary,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    audit = build()
    output = HERE / "report" / "audit.json"
    payload = (json.dumps(audit, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n").encode()
    if args.verify:
        if output.read_bytes() != payload:
            raise ValueError("audit.json mismatch")
    else:
        output.parent.mkdir(exist_ok=True)
        output.write_bytes(payload)
    print("Source       facts errors   M1_full M1_blocks OR_ticks")
    for name, v in audit["summary"]["sources"].items():
        a, b = v["full"], v["blocks"]
        print(
            f"{name:10} {v['facts']:7} {v['errors']:6}   {a['m1']:2}/{a['n']:<3}   {b['m1']:3}/{b['n']:<4} {v['or_flags']:5}"
        )
    print("Event        OR|rise OR|other  OR|+10pp")
    for name, tables in audit["descriptive_events"].items():
        print(
            f"{name:10}",
            *(f"{v['after']:3}/{v['n']:<4}" for v in (tables["192"][key] for key in ("up", "other", "up10"))),
        )


if __name__ == "__main__":
    main()
