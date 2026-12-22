"""Exact finite role audit. All counts below enumerate possibilities, not independent samples."""

import argparse
import hashlib
import json
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

from spending import Panel

from fleetcal.fleet import CappedFleetCalibration, CappedFleetMonitor

HERE = Path(__file__).resolve().parent
NAMES = ("a", "b")
EMPTY = (None, None)
BASIS = "exchangeable_dominating_panels"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def proof_oracle(row, history, units):
    archived = [x for panel in history for x in panel if x is not None]
    possible = [x for x in row if x is not None]
    best = 0
    for length in range(1, len(possible) + 1):
        for subset in combinations(possible, length):
            cost = length + sum(x >= min(subset) for x in archived)
            if cost <= units:
                best = max(best, length)
    return best


def schedules(row):
    all_flags = {a: s for a, s in zip(NAMES, row, strict=True) if s is not None}
    left = {a: s for a, s in all_flags.items() if a == "a"}
    right = {a: s for a, s in all_flags.items() if a == "b"}
    return ((all_flags, {}), (left, right), (right, left))


def replay(archive, events):
    monitor = Panel(NAMES, archive, horizon=len(events), basis=BASIS)
    decisions = []
    for tick, flags in enumerate(events, 1):
        for event in monitor.observe(tick, flags):
            i = NAMES.index(event["address"])
            s = event["score"]
            local = sum(row[i] is not None and row[i] >= s for row in archive)
            fleet = sum(any(x is not None and x >= s for x in row) for row in archive)
            check(event["fleet_rank"] == Fraction(1 + fleet, len(archive) + 1), "panel rank")
            check(event["local_rank"] == Fraction(1 + local, len(archive) + 1), "address rank")
            if event["issued"]:
                decisions.append(event["address"])
    check(len(set(decisions)) == len(decisions), "repeated address")
    return decisions


def compare_e25(archive, events, cap):
    rows = [[float("-inf") if x is None else x for x in row] for row in archive]
    bank = CappedFleetCalibration(rows, max_alerts=cap, budget=0.05, null_basis=BASIS)
    gate = CappedFleetMonitor(bank, horizon=len(events))
    return [NAMES[i] for flags in events for i in gate.observe([flags.get(a) for a in NAMES])]


def witnesses():
    # 40 possible test rows, only two with any finite candidate.
    bad = 0
    good = 0
    for observed, other in [((1, 3), (2, None)), ((2, None), (1, 3))]:
        archive = [other] + [EMPTY] * 38
        active = 0
        for score in observed:
            if score is not None and active + 1 + sum(x is not None and x >= score for x in other) <= 2:
                active += 1
        bad += active
        good += len(replay(archive, schedules(observed)[1]))
    check((bad, good) == (3, 2), "counterexample")
    clustered = [(2, 0)] + [EMPTY] * 38
    base = [(2, None), (0, None)] + [EMPTY] * 37
    cases = {
        "moderate_first": [{"a": 1}, {"b": 4}],
        "both_strong": [{"a": 4}, {"b": 3}],
        "refreshed_peak": [{"a": 1}, {"b": 4, "a": 3}],
        "early_contamination": [{"a": 20}, {"b": 1}],
    }
    answers = {}
    for name, sequence in cases.items():
        answers[name] = {
            "adaptive": replay(base, sequence),
            "cap1": compare_e25(base, sequence, 1),
            "cap2": compare_e25(base, sequence, 2),
        }
    # E25 L=1 retains only one value per row. Keep the sparse pilot as a separate witness.
    seq = cases["moderate_first"]
    answers["same_prior_peaks_one_row"] = {
        "adaptive": replay(clustered, seq),
        "cap1": compare_e25(clustered, seq, 1),
        "cap2": compare_e25(clustered, seq, 2),
    }
    check(answers["same_prior_peaks_one_row"]["cap1"] == [], "E25 finite support")
    check(answers["moderate_first"] == {"adaptive": ["a"], "cap1": ["a"], "cap2": ["b"]}, "weak prior")
    check(answers["both_strong"] == {"adaptive": ["a", "b"], "cap1": ["a"], "cap2": ["a", "b"]}, "two strong")
    check(answers["refreshed_peak"]["adaptive"] == ["a", "b"], "refresh")
    return {"naive_expected": f"{bad}/40", "corrected_expected": f"{good}/40", "choices": answers}


def audit(n, pilot):
    alphabet = [x for x in product((None, 1, 2), repeat=2) if x != EMPTY]
    total = roles = contaminations = 0
    units = n // 20
    largest = 0
    tight = 0
    for num in range(2 if pilot else 5):
        for rows in combinations_with_replacement(alphabet, num):
            total += 1
            bound = 0
            counts = [0, 0, 0]
            for i, held in enumerate(rows):
                history = list(rows[:i] + rows[i + 1 :]) + [EMPTY] * (n - num)
                limit = proof_oracle(held, history, units)
                bound += limit
                for j, seq in enumerate(schedules(held)):
                    issues = replay(history, seq)
                    check(len(issues) <= limit, "online envelope")
                    counts[j] += len(issues)
                    roles += 1
                for corrupt in (0, 1):
                    actual = list(held)
                    actual[corrupt] = 9
                    for seq in schedules(actual):
                        issues = replay(history, seq)
                        check(int(NAMES[1 - corrupt] in issues) <= limit, "mixed panel")
                        contaminations += 1
            # Empty null rows have zero envelope. An arbitrary contaminated address
            # in such a row cannot cause a healthy flag if both null components are absent.
            check(max(counts) <= bound <= units, "role sum")
            largest = max(largest, bound)
            tight += int(bound == units)
    return {
        "panels": n,
        "units": units,
        "multisets": total,
        "nonempty_role_replays": roles,
        "contaminated_replays": contaminations,
        "max_envelope_sum": largest,
        "at_limit": tight,
        "maximum_mean_bound": f"{largest}/{n}",
    }


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {
        item: digest(HERE / item)
        for item in ("protocol.json", "run.py", "spending.py", "../../fleetcal/fleet.py", "../../fleetcal/period.py")
    }
    if not args.pilot:
        prior = json.loads((out / "pilot-status.json").read_bytes())
        check(prior["source"] == src and prior["sha256"] == digest(out / "pilot.json"), "pilot provenance")
    data = {"witnesses": witnesses(), "audit": [audit(n, args.pilot) for n in (19, 20, 40, 60)]}
    payload = encode(data)
    status = encode(
        {"state": "complete", "pilot": args.pilot, "source": src, "sha256": hashlib.sha256(payload).hexdigest()}
    )
    files = {
        "pilot.json" if args.pilot else "summary.json": payload,
        "pilot-status.json" if args.pilot else "status.json": status,
    }
    if not args.verify:
        out.mkdir(exist_ok=True)
        check(not any((out / f).exists() for f in files), "already recorded, use --verify")
    for f, body in files.items():
        if args.verify:
            check((out / f).read_bytes() == body, "different replay")
        else:
            with (out / f).open("xb") as file:
                file.write(body)
    print(json.dumps({"pilot": args.pilot, "checked": args.verify, **data}))


if __name__ == "__main__":
    main()
