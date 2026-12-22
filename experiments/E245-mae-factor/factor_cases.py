"""Deterministic per-day journals, with optional offline replay of just E242."""

import gzip
import json
from itertools import chain
from time import perf_counter

from factor_fetch import records
from factor_gate import gate
from factor_grid import CACHE, CODE, DAYS, GAP, HERE, MAE, PREVIOUS, RAW, H, grid, stop, validate
from factor_path import ARMS, MODES, firsts, replay
from schedule import RIGHTS, check, encode, read, save, sha

HISTORICAL = {
    GAP: "44d242bf35859fa5938c8cbb3db425269d4aabd8adc3cf624d4b82e3ab3511e8",
    MAE: "9e894409162a307c186a33eb5611327632c321188f1937571d2c7f8d5f89009b",
}


def signatures():
    paths = [
        RAW / "protocol.md",
        RAW / "pilot.json",
        RAW / "requests.json",
        HERE / "factor_cases.py",
        HERE / "factor_fetch.py",
        GAP / "gap_grid.py",
        GAP / "gap_path.py",
        MAE / "mae_exact.py",
        HERE.parent / "E240-elexon-schedule/schedule.py",
        HERE.parent / "E234-flag-ceiling/engine.py",
        CODE / "tools/markov_charts.py",
        CODE / "tools/markov_fiber.py",
        CODE / "fleetcal/mae_factor.py",
        CODE / "docs/research/mae-factor.md",
        *(HERE / ("factor_" + s + ".py") for s in ("grid", "path", "gate")),
    ]
    return {p.relative_to(CODE).as_posix(): sha(p) for p in paths}


def old_sources():
    paths = {}
    for root, pin in HISTORICAL.items():
        path = root / "results/manifest.json"
        check(sha(path) == pin, "source manifest")
        paths[path.relative_to(CODE).as_posix()] = pin
        outputs = read(path)["outputs_sha256"]
        for file in ("report/summary.json", *(f"results/{day}.json.gz" for day in PREVIOUS)):
            check(sha(root / file) == outputs[file], file)
            paths[(root / file).relative_to(CODE).as_posix()] = outputs[file]
    return paths


def historical(day):
    def load(root):
        data = json.loads(gzip.decompress((root / f"results/{day}.json.gz").read_bytes()))
        check(data["day"] == str(day), "historical day")
        return data

    gap, mae = load(GAP), load(MAE)
    summary = next(x for x in read(MAE / "report/summary.json")["episodes"] if x["day"] == str(day))
    return gap["rows"], gap["coverage"], (gap["runs"]["new_B"], mae["events"], summary)


def compare_prior(arm, data, rows, events, issued):
    gap, mae, summary = data
    before = summary["arms"][arm]["modes"]
    check(summary["prefix"] == len(rows), "E242 prefix")
    for mode in MODES:
        check(issued["E242"][mode] == before[mode]["first"]["tick"], "E242 first")
    for r, e, a, b in zip(rows, events, gap[arm]["events"], mae[arm], strict=True):
        check((e["tick"], e["flags"], e["Z"]) == (a["tick"], a["flags"], a["Z"]), "E241 events")
        check(all(e[key] == b[key] for key in ("tick", "flags", "Z", "g", "sum_Z")), "E242 statistics")
        check(
            (r["start"], r["Y"]["published"], r["reveal"]) == (b["start"], b["published"], b["reveal"]), "E242 clocks"
        )
        check(e["p"]["E242"] == b["p_upper"] and e["crossing"]["E242"] == b["crossing"], "E242 p or decision")
        check(set(b["issued"]) == {k for k, t in issued["E242"].items() if t == e["tick"]}, "E242 release")


def calculate(day, items):
    stop()
    prior = None
    if day in PREVIOUS:
        rows, coverage, prior = historical(day)
    else:
        subset = [m for m in items if m["episode"] == str(day)]
        check(len(subset) == (35 if day.month == 4 else 33), "daily inventory")
        rows, coverage = grid(day, chain.from_iterable(records(m) for m in subset))
    usable = validate(day, rows, coverage)
    paths = {}
    for arm in ARMS:
        events = replay(usable, arm)
        check(len(events) == coverage["prefix"], "short log")
        issued = firsts(events)
        if prior:
            compare_prior(arm, prior, usable, events, issued)
        paths[arm] = {"events": events, "first": issued}
    check(paths["current"]["events"][:144] == paths["switched"]["events"][:144], "prechange drift")
    return {"rights": RIGHTS, "day": str(day), "coverage": coverage, "rows": rows, "paths": paths}


def journal(day):
    return RAW / f"{day}.json.gz"


def group(kind, items=None, *, verify=False, resume=False):
    check(kind in ("previous", "new"), "unknown group")
    stop()
    gate(verify)
    started = perf_counter()
    pins = signatures()
    if kind == "previous":
        dates = PREVIOUS
        inputs = old_sources()
    else:
        dates = DAYS
        check(items and len(items) == 272 and items == read(CACHE / "index.json")["items"], "inventory not complete")
        inputs = {"cache_index": sha(CACHE / "index.json")}
    path = RAW / f"{kind}.json"
    expected = read(path) if path.exists() else {}
    output = {}
    timings = {}
    size = 0
    for day in dates:
        stop()
        filename = journal(day)
        start = perf_counter()
        if resume and not verify and expected:
            check(expected["inputs"] == inputs and expected["source"] == pins, "stale journal sources")
            check(sha(filename) == expected["journals"][filename.name], "stale journal")
            data = json.loads(gzip.decompress(filename.read_bytes()))
        else:
            data = calculate(day, items)
        body = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
        output[filename.name] = save(filename, gzip.compress(body, compresslevel=5, mtime=0), verify)
        elapsed = round(perf_counter() - start, 6)
        timings[str(day)] = expected["timings_s"][str(day)] if expected else elapsed
        n = data["coverage"]["prefix"]
        size += n
        print(kind, day, n, elapsed, "s", flush=True)
    check(size <= len(dates) * H and (kind != "previous" or size == 5674), "prior coverage")
    check(pins == signatures() and (kind != "previous" or old_sources() == inputs), "input drift")
    result = {
        "group": kind,
        "rights": RIGHTS,
        "prefix_per_branch": size,
        "source": pins,
        "inputs": inputs,
        "journals": output,
        "timings_s": timings,
    }
    save(path, encode(result), verify)
    print(kind, "seconds", round(perf_counter() - started, 3), "sha256", sha(path), flush=True)
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retrospective", action="store_true", required=True)
    parser.add_argument("--verify", action="store_true")
    group("previous", verify=parser.parse_args().verify)
