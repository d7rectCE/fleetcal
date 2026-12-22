"""Read only pinned archives after the technical gate. No HTTP or network fallbacks."""

import gzip
import json
import platform
import runpy
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from importlib.metadata import version
from pathlib import Path

from e243_exact import FAMILY, LEVEL, check, diagnostic, sha
from e243_replay import CODE, C, H, T, branch, encode, stop

HERE = Path(__file__).resolve().parent
FIELD = HERE.parent / "E238-markov-field"
ENERGY = HERE.parent / "E240-elexon-schedule"
A = H + C - 1
END = H + T
TAGS = ("INSECTS", "UCI gas", "Elexon reference", "Elexon switch")
ARMS = ("current", "switched")
PINS = {
    FIELD: "3f5c4e8e8bef418529b8dd7a0747350ab47d77571fc1cda9de2a6d2b9300fcc2",
    ENERGY: "22434d6a3f3dccd895b3e54c246c61ec8328c2738fcbc4c2e6d9870231eb3b2b",
}


def runtime():
    return {"python": platform.python_version(), **{name: version(name) for name in ("river", "numpy", "scipy")}}


def pinned_inputs():
    pins = {}

    def pin(path, expected):
        rel = path.relative_to(CODE).as_posix()
        check(sha(path.read_bytes()) == expected, f"SHA-256 mismatch: {rel}")
        pins[rel] = expected

    for folder, h in PINS.items():
        pin(folder / "results/manifest.json", h)
    field, energy = [json.loads((folder / "results/manifest.json").read_bytes()) for folder in PINS]
    for frozen in (field["inputs"]["versions"], energy["inputs"]["runtime"]):
        check(frozen.items() <= runtime().items(), "legacy runtime changed")
    for group in (field["inputs"]["sha256"], field["replay"]["sha256"], energy["inputs"]["sha256_relative_to_code"]):
        for file, h in group.items():
            pin(CODE / file, h)
    for file, h in energy["outputs_sha256"].items():
        pin(ENERGY / file, h)
    return field, energy, pins


def field_streams(manifest):
    before = sys.path[:]
    try:
        sys.path.insert(0, str(FIELD))
        loader = runpy.run_path(str(FIELD / "reproduce.py"))
        check(loader["sources"]() == manifest["inputs"], "E238 sources")
        records, meta, provenance = loader["field_inputs"]()
        check(meta == manifest["files"] and provenance == manifest["replay"], "reconstructed E238 inputs")
    finally:
        sys.path[:] = before
    for (bits, _, _), item in zip(records, meta, strict=True):
        check(sha(bits.tobytes()) == item["loss_sha256"], "stream checksum")
        # No marker, time or decision enters the diagnostic.
        yield item, bits.tolist()


def _responses(items, cache):
    for item in items:
        stop()
        contents = (cache / item["file"]).read_bytes()
        check(sha(contents) == item["gz_sha256"] and len(contents) == item["gz_bytes"], "compressed response")
        raw = gzip.decompress(contents)
        check(sha(raw) == item["sha256"] and len(raw) == item["raw_bytes"], "response")
        rows = json.loads(raw, parse_float=Decimal)["data"]
        check(len(rows) == item["rows"], "response row count")
        for r in rows:
            check(r["dataset"] == item["dataset"], "dataset")
            yield r


def energy_streams(manifest):
    # The shared schedule has no transport. Only the local, pinned gzip bytes are opened.
    schedule = runpy.run_path(str(ENERGY / "schedule.py"))
    cache = schedule["CACHE"]
    idx = (cache / "index.json").read_bytes()
    check(sha(idx) == manifest["inputs"]["cache_index"], "index")
    items = json.loads(idx)["items"]
    check(len(items) == manifest["inputs"]["responses"] == 512, "inventory length")
    used = []
    for day in schedule["CALENDAR"]:
        stop()
        paths = ENERGY / "results"
        meta = json.loads((paths / f"inputs-{day}.json").read_bytes())
        requests = [r for r in items if r["episode"] == str(day)]
        check(requests == meta["requests"] and meta["cache_index"] == sha(idx), "request order")
        for q, r in zip(schedule["requests_for"](day), requests, strict=True):
            check(q.items() <= r.items(), "registered request")
            used.append(r["file"])
        grid, cov = schedule["join"](day, _responses(requests, cache))
        log = json.loads(gzip.decompress((paths / f"{day}.json.gz").read_bytes()))
        check(grid == log["rows"] and cov == log["result"]["coverage"], "publication grid replay")
        yield checked_prefix(schedule, day, grid, cov)
    check(len(used) == len(set(used)) == 512, "unaccounted source responses")


def checked_prefix(schedule, day, grid, cov):
    parse = schedule["utc"]
    iso = schedule["iso"]
    half = schedule["HALF"]
    check(len(grid) == 2 * H, "calendar")
    prefix = next((i for i, r in enumerate(grid) if r["errors"]), len(grid))
    check(prefix == cov["prefix"] and all(r["available"] is None for r in grid[prefix:]), "gap handling")
    ready = None
    bits = {name: [] for name in ARMS}
    clock = []
    for i, r in enumerate(grid[:prefix]):
        begin = parse(r["start"])
        observed = parse(r["actual"]["published"])
        check(
            i == r["i"] and begin == schedule["first"](day) + i * half and parse(r["end"]) == begin + half,
            "calendar order",
        )
        check(
            parse(r["now"]["published"]) <= begin - half < begin
            and parse(r["far"]["published"]) <= parse(r["far_cut"]) < begin
            and observed >= begin + half,
            "publication time",
        )
        ready = observed if ready is None else max(ready, observed)
        check(iso(ready) == r["available"], "prefix availability")
        actual = F(r["actual"]["mw"])
        check(actual > 0, "invalid realized demand")
        for name in ARMS:
            version_name = "now" if name == "current" or i < A else "far"
            bit = int(50 * abs(F(r[version_name]["mw"]) - actual) > actual)
            check(r[name] == bit, "strict error threshold")
            bits[name].append(bit)
        clock.append(
            {
                "day": str(day),
                "i": i,
                "start": r["start"],
                "published": r["actual"]["published"],
                "ready": r["available"],
                "delay_s": r["delay_s"],
                "buffer_s": (ready - observed).total_seconds(),
                "current": r["current"],
                "switched": r["switched"],
            }
        )
    check(bits["current"][:A] == bits["switched"][:A], "pre-switch paths differ")
    info = {
        k: cov[k]
        for k in (
            "day",
            "grid_start",
            "end_exclusive",
            "anchor",
            "prefix",
            "gap",
            "through_H",
            "available_T",
            "available_H",
        )
    }
    info.update(
        available=prefix >= END,
        through_T=cov["through_T"],
        available_ref=clock[H - 1]["ready"] if prefix >= H else None,
        last_available=clock[-1]["ready"] if clock else None,
    )
    if prefix >= END:
        last = clock[END - 1]
        deadline = parse(last["start"]) + half
        check(last["ready"] == info["available_T"], "deadline availability")
        info.update(
            target_T_end=iso(deadline),
            T_delay_s=(parse(last["ready"]) - deadline).total_seconds(),
            since_switch_s=(parse(last["ready"]) - parse(info["anchor"])).total_seconds(),
        )
    return info, bits, clock


class Family:
    def __init__(self):
        self.rows = []
        self.pvalues = []

    def add(self, source, name, start, bits):
        stop()
        switch = source == TAGS[3]
        n = END if switch else H
        rec = {
            "id": len(self.rows) + 1,
            "test": 2 if switch else 1,
            "source": source,
            "file": name,
            "start": start,
            "end_exclusive": start + n,
            "available": len(bits) == n,
        }
        p = None
        if rec["available"]:
            evidence, p = diagnostic(bits, switch)
            rec.update(evidence)
        self.rows.append(rec)
        self.pvalues.append(p)
        return rec["id"]

    def summarize(self):
        check(len(self.rows) == FAMILY, "wrong family size")
        result = {}
        for tag, size in zip(TAGS, [387, 1062, 8, 8], strict=True):
            group = [r for r in self.rows if r["source"] == tag]
            check(len(group) == size, "source quota")
            present = [r for r in group if r["available"]]
            rejects = [r["id"] for r in present if r["reject"]]
            minimum = min(present, key=lambda r: self.pvalues[r["id"] - 1], default=None)
            result[tag] = {
                "slots": size,
                "available": len(present),
                "rejections": len(rejects),
                "rejected_ids": rejects,
                "min": {k: minimum[k] for k in ("id", "file", "start", "end_exclusive", "p")} if minimum else None,
            }
        return result


def episode(item, root, save):
    info, paths, clock = item
    report = {"calendar": info, "arms": {}}
    ids = [x["start"] for x in clock[H:]]
    for name in ARMS:
        stop()
        if not ids:
            report["arms"][name] = None
            continue
        evidence, output = branch(paths[name][:H], paths[name][H:], ids)
        report["arms"][name] = evidence
        save(root / "results" / f"{info['day']}-{name}.jsonl.gz", gzip.compress(output, mtime=0))
    report.update(outcome(report))
    return report


def outcome(report):
    if not report["calendar"]["available"]:
        return {"stage": "unavailable", "success": False}
    current, switched = [report["arms"][name]["at_T"] for name in ARMS]
    growth = switched["errors"] > current["errors"]
    paired = {
        k: bool(growth and switched[k] and not current[k])
        for k in ("raw_no_gate", "raw_with_gate", "corrected_no_gate", "would_alert")
    }
    stage = "success"
    for ok, reason in [
        (growth, "no_growth"),
        (switched["raw_no_gate"], "rank"),
        (switched["corrected_no_gate"], "G"),
        (switched["gate"], "no_flag"),
        (not current["would_alert"], "also_current"),
    ]:
        if not ok:
            stage = reason
            break
    check((stage == "success") == paired["would_alert"], "loss decomposition")
    return {"growth": growth, "stage": stage, "success": paired["would_alert"], "paired": paired}


def aggregate(diagnostics, episodes):
    eligible = [e for e in episodes if e["calendar"]["available"]]
    stages = Counter(e["stage"] for e in episodes)
    n = len(eligible)
    decision = "undefined" if n < 6 else "pass" if stages["success"] >= 4 else "fail"
    effects = {}
    for name in ARMS:
        arm = [e["arms"][name]["at_T"] for e in eligible]
        effects[name] = {
            k: sum(a[k] for a in arm)
            for k in ("gate", "raw_no_gate", "raw_with_gate", "corrected_no_gate", "would_alert", "actual_alert")
        }
    return {
        "diagnostics": diagnostics,
        "family_size": FAMILY,
        "diagnostic_cut": str(LEVEL),
        "diagnostic_FWER": "1/20",
        "reference_rejections": sum(diagnostics[k]["rejections"] for k in TAGS[:3]),
        "alternative_rejections": diagnostics[TAGS[3]]["rejections"],
        "available": n,
        "required": 4,
        "target": 8,
        "threshold": 6,
        "growth": sum(e["growth"] for e in eligible),
        "success": stages["success"],
        "verdict": decision,
        "arms": effects,
        "losses": {
            s: stages[s] for s in ("unavailable", "no_growth", "rank", "G", "no_flag", "also_current", "success")
        },
        "paired": {
            k: sum(e["paired"][k] for e in eligible)
            for k in ("raw_no_gate", "raw_with_gate", "corrected_no_gate", "would_alert")
        },
        "runner_facts": sum(a["received"] for e in episodes for a in e["arms"].values() if a),
        "closed": sum(a["closed"] for e in episodes for a in e["arms"].values() if a),
        "retries": sum(a["duplicate_T"] is not None for e in episodes for a in e["arms"].values() if a),
    }


def calculate(root, save):
    from e243_report import report

    field, energy, inputs = pinned_inputs()
    print("legacy manifests and pins verified", flush=True)
    family = Family()
    for item, bits in field_streams(field):
        for b in range(H, len(bits) - H + 1, H):
            family.add(item["source"], item["name"], b - H, bits[b - H : b])
    check(len(family.rows) == 1449, "E238 length")
    print("1449 reference diagnostics", flush=True)
    streams = list(energy_streams(energy))
    check(len(streams) == 8, "E240 length")
    for tag, name, n in [(TAGS[2], "current", H), (TAGS[3], "switched", END)]:
        for info, bits, _ in streams:
            family.add(tag, info["day"], 0, bits[name][:n])
    summary = family.summarize()
    save(root / "results/diagnostics.jsonl.gz", gzip.compress(b"".join(map(encode, family.rows)), mtime=0))
    save(
        root / "results/clock.jsonl.gz",
        gzip.compress(b"".join(encode(r) for _, _, clock in streams for r in clock), mtime=0),
    )
    episodes = []
    for i, item in enumerate(streams):
        entry = episode(item, root, save)
        entry.update(reference_id=1450 + i, switch_id=1458 + i)
        episodes.append(entry)
        print(item[0]["day"], item[0]["through_H"], entry["stage"], flush=True)
    save(root / "results/episodes.json", episodes)
    totals = aggregate(summary, episodes)
    save(root / "report/summary.json", totals)
    save(root / "report/REPORT.md", report(totals, episodes).encode())
    check(pinned_inputs() == (field, energy, inputs), "source drift")
    files = [
        HERE / f
        for f in ("e243_data.py", "e243_exact.py", "e243_replay.py", "e243_report.py", "reproduce.py", "test_e243.py")
    ]
    files.extend(
        CODE / f"fleetcal/{module}.py"
        for module in (
            "robust_runner",
            "markov",
            "_markov_exact",
            "annotate_markov",
            "robust_markov",
            "annotate_robust",
            "_markov_transfer",
        )
    )
    files.extend(
        CODE / f"tools/{module}.py"
        for module in ("build_robust_cli", "build_markov_cli", "markov_robust_map", "markov_terminal")
    )
    inputs.update({p.relative_to(CODE).as_posix(): sha(p.read_bytes()) for p in files})
    names = [
        "results/protocol.md",
        "results/pilot.json",
        "results/diagnostics.jsonl.gz",
        "results/clock.jsonl.gz",
        "results/episodes.json",
        "report/summary.json",
        "report/REPORT.md",
    ]
    names.extend(
        f"results/{e['calendar']['day']}-{name}.jsonl.gz" for e in episodes for name in ARMS if e["arms"][name]
    )
    outputs = {k: sha((root / k).read_bytes()) for k in names}
    save(
        root / "results/manifest.json",
        {
            "inputs_relative_to_code": inputs,
            "E238_replay": field["files"],
            "E240_cache_sha256": energy["inputs"]["cache_index"],
            "responses": 512,
            "runtime": runtime(),
            "outputs_relative_to_experiment": outputs,
            "format": "JSONL LF, UTF-8. Diagnostic id starts at 1, bit coordinates [start,end_exclusive) from zero. Context counts [0,1], ? denotes missing history. Fingerprints are SHA-256 of reduced ASCII numerator/denominator including /1. Upper probabilities: 12 significant digits rounded up. Binary hashes: one byte per bit.",
            "rights": energy["inputs"]["rights"],
        },
    )
    check(sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) < 80_000_000, "size limit")
    print(
        json.dumps(
            {
                k: totals[k]
                for k in (
                    "reference_rejections",
                    "alternative_rejections",
                    "success",
                    "available",
                    "verdict",
                    "losses",
                    "runner_facts",
                )
            }
        ),
        flush=True,
    )
