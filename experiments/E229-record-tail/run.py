"""E229. Evaluate pre-existing River flag records without regenerating the input streams."""

import argparse
import hashlib
import json
from fractions import Fraction
from functools import cache
from itertools import product
from pathlib import Path

import numpy as np
from record import Bank
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E212-native-rate" / "results"
PROTOCOL = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
GRID = PROTOCOL["grid"]
Q = Fraction(GRID["local_q"])
COHORTS = {"bank": 20000, "null": 40000, "step25": 4000, "step45": 4000, "ramp45": 4000}
ALTS = ("step25", "step45", "ramp45")
FIELDS = ("early", "in_192", "late", "miss", "total_penalized_delay")
COLUMNS = ["k", "false"] + [f"{key}_{field}" for key in ALTS for field in FIELDS]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(seed, detector, cohort, manifest, pilot, hashes):
    path = SOURCE / f"{seed}-{cohort}-{detector}.npz"
    item = manifest["cells"][path.name]
    checksum = sha(path)
    require(checksum == item["sha256"] and item["paths"] == COHORTS[cohort], "E212 digest or size")
    hashes[path.name] = checksum
    with np.load(path, allow_pickle=False) as archive:
        offsets = archive["offsets"]
        ticks = archive["ticks"]
        scores = archive["scores"]
        counts = archive["counts"]
        maxima = archive["maxima"]
    lengths = np.diff(offsets)
    n = COHORTS[cohort]
    require(
        len(maxima) == len(lengths) == len(counts) == n
        and offsets[0] == 0
        and offsets[-1] == len(ticks) == len(scores),
        "offsets",
    )
    require((lengths >= 0).all() and (lengths <= counts).all() and np.array_equal(lengths == 0, counts == 0), "counts")
    require(np.isfinite(scores).all() and ((ticks >= 1) & (ticks <= 720)).all(), "records")
    occupied = lengths > 0
    require(
        np.isneginf(maxima[~occupied]).all() and np.array_equal(maxima[occupied], scores[offsets[1:][occupied] - 1]),
        "maxima",
    )
    owners = np.repeat(np.arange(n), lengths)
    same = np.diff(owners) == 0
    require((np.diff(ticks)[same] > 0).all() and (np.diff(scores)[same] > 0).all(), "records not strictly increasing")
    if pilot and cohort != "bank":
        n = 128
    return {
        "maxima": maxima[:n],
        "counts": counts[:n],
        "ticks": ticks[: offsets[n]],
        "scores": scores[: offsets[n]],
        "owners": owners[: offsets[n]],
    }


def describe(data):
    return {
        key: {
            "periods": len(x["maxima"]),
            "flags": int(x["counts"].sum()),
            "with_flags": int((x["counts"] > 0).sum()),
            "records": len(x["scores"]),
            "distinct_maxima_on_flags": len(np.unique(x["maxima"][x["counts"] > 0])),
        }
        for key, x in data.items()
    }


def first_events(x, mask):
    times = np.zeros(len(x["maxima"]), dtype=int)
    indices = np.flatnonzero(mask)
    if len(indices):
        ids = x["owners"][indices]
        starts = np.r_[True, ids[1:] != ids[:-1]]
        times[ids[starts]] = x["ticks"][indices[starts]]
    return times


def metrics(times):
    early = (times > 0) & (times < 241)
    timely = (times >= 241) & (times <= 432)
    late = times > 432
    delays = np.where(times >= 241, times - 241, 480)
    return [int(early.sum()), int(timely.sum()), int(late.sum()), int((times == 0).sum()), int(delays.sum())]


def aggregate(data, threshold):
    null = data["null"]
    result = [int((null["maxima"] >= threshold).sum())]
    for key in ALTS:
        x = data[key]
        first = first_events(x, x["scores"] >= threshold)
        require(np.array_equal(first > 0, x["maxima"] >= threshold), "first flag vs maximum")
        result.extend(metrics(first))
    return result


def direct(data, bank):
    results = []
    for key in ("null", *ALTS):
        x = data[key]
        first = np.zeros(len(x["maxima"]), dtype=int)
        for path, tick, score in zip(x["owners"], x["ticks"], x["scores"], strict=True):
            if first[path] == 0 and bank.evaluate(score).p <= Q:
                first[path] = tick
        results.extend([int((first > 0).sum())] if key == "null" else metrics(first))
    return results


def bounds(k, n):
    lower = float(beta.ppf(0.05, k, n - k + 1)) if k else 0
    upper = float(beta.ppf(0.95, k + 1, n - k)) if k < n else 1
    return [lower, upper]


def stats(rows, info):
    first = rows[0]
    n = info["null"]["periods"]
    m = info["step45"]["periods"]
    failures = first[1]
    ev = [GRID["K"] * x for x in bounds(failures, n)]
    timely = first[COLUMNS.index("step45_in_192")]
    power = bounds(timely, m)
    decision = "unresolved"
    if ev[1] <= 0.05 and power[0] >= 0.8:
        decision = "pass"
    elif ev[0] > 0.05 or power[1] < 0.8:
        decision = "refuted"
    matrix = np.asarray(rows)
    spread = {"ev": matrix[:, 1] * GRID["K"] / n}
    for key in ALTS:
        for field in FIELDS:
            index = COLUMNS.index(f"{key}_{field}")
            spread[COLUMNS[index]] = matrix[:, index] / info[key]["periods"]
    return {
        "first_bank": {
            "counts": dict(zip(COLUMNS, first, strict=True)),
            "ev_cp_one_sided_95": ev,
            "step45_cp_one_sided_95": power,
            "gate": decision,
        },
        "k_zero": int((matrix[:, 0] == 0).sum()),
        "descriptive_min_median_p90_max": {
            name: np.quantile(x, [0, 0.5, 0.9, 1]).tolist() for name, x in spread.items()
        },
    }


def evaluate(seed, detector, manifest, pilot, hashes):
    data = {c: read(seed, detector, c, manifest, pilot, hashes) for c in COHORTS}
    info = describe(data)
    scores = np.unique(np.concatenate([data[c]["scores"] for c in ("null", *ALTS)]))
    maxima = data["bank"]["maxima"]

    @cache
    def lookup(index):
        return aggregate(data, scores[index] if index < len(scores) else np.inf)

    details = {}
    summaries = {}
    checks = 0
    bank_count = 1 if pilot else GRID["bank_count"]
    sizes = [60] if pilot else GRID["B"]
    for size, u, mode in product(sizes, GRID["u"], PROTOCOL["methods"]):
        name = f"B{size}_u{u}_{mode}"
        rows = []
        for i in range(bank_count):
            bank = Bank(
                maxima[i * size : (i + 1) * size], u=u, mode=mode, width=GRID["bin_width"] if mode == "bins" else None
            )
            idx = bank.crossing_index(scores, Q)
            if idx:
                require(bank.evaluate(scores[idx - 1]).p > Q, "lower edge")
            if idx < len(scores):
                require(bank.evaluate(scores[idx]).p <= Q, "upper edge")
            result = lookup(idx)
            if pilot:
                require(direct(data, bank) == result, "pilot first crossing")
            checks += 1
            rows.append([bank.k, *result])
        summaries[name] = stats(rows, info)
        details[name] = rows
    return {"seed": seed, "detector": detector, "data": info, "bank_checks": checks, "settings": summaries}, details


def run(pilot):
    manifest = json.loads((SOURCE / "status.json").read_text(encoding="utf-8"))
    require(manifest["state"] == "complete" and not manifest["pilot"], "E212 incomplete")
    hashes = {"E212-status.json": sha(SOURCE / "status.json")}
    summary = {}
    raw = {}
    primary = []
    for seed, detector in product([21201] if pilot else [21201, 21202], ["adwin", "ddm", "ph"]):
        label = f"{seed}_{detector}"
        summary[label], raw[label] = evaluate(seed, detector, manifest, pilot, hashes)
        cell = summary[label]["settings"]["B60_u1.5_bins"]
        first = cell["first_bank"]
        primary.append(
            {
                "seed": seed,
                "detector": detector,
                "k": first["counts"]["k"],
                "false": first["counts"]["false"],
                "step45_192": first["counts"]["step45_in_192"],
                "ev_bounds": first["ev_cp_one_sided_95"],
                "power_bounds": first["step45_cp_one_sided_95"],
                "k_zero_banks": cell["k_zero"],
                "gate": first["gate"] if not pilot else "pilot_only",
            }
        )
    return {"primary": primary, "by_detector": summary}, {"columns": COLUMNS, "rows_by_bank": raw}, hashes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {f: sha(HERE / f) for f in ("protocol.json", "record.py", "run.py")}
    if not args.pilot:
        prior = json.loads((out / "pilot-status.json").read_text(encoding="utf-8"))
        require(prior["state"] == "complete" and prior["source"] == src, "rerun the pilot in a clean location")
        for name, digest in prior["outputs"].items():
            require(sha(out / name) == digest, "pilot digest mismatch")
    summary, rows, hashes = run(args.pilot)
    prefix = "pilot-" if args.pilot else ""
    payloads = {prefix + "summary.json": encode(summary), prefix + "counts.json": encode(rows)}
    status = {
        "state": "complete",
        "pilot": args.pilot,
        "source": src,
        "input": hashes,
        "outputs": {f: hashlib.sha256(content).hexdigest() for f, content in payloads.items()},
    }
    payloads[prefix + "status.json"] = encode(status)
    if args.verify:
        for name, body in payloads.items():
            require((out / name).read_bytes() == body, f"replay mismatch: {name}")
    else:
        out.mkdir(exist_ok=True)
        require(not any((out / name).exists() for name in payloads), "outputs exist, use --verify")
        for name, body in payloads.items():
            with (out / name).open("xb") as file:
                file.write(body)
    print(json.dumps({"pilot": args.pilot, "verified": args.verify, "primary": summary["primary"]}))


if __name__ == "__main__":
    main()
