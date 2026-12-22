"""Pin every rule, source clock and calendar before any E248 HTTP request."""

import gzip
import json
import sys
from fractions import Fraction as F
from hashlib import sha256
from importlib.metadata import version

from forward_grid import CERT, CODE, DAYS, GAP, HALF, HERE, PREV, PROTOCOL, RAW, grid, plan, schedule, stop, validate
from forward_rule import ARMS, RATE, THRESHOLD, compare, replay
from schedule import RIGHTS, check, encode, iso, read, save, sha

KNOWN = {
    CERT / "results/certificates.json": "3164b4a511f98cd0ff1fc80d074e30a29dd0ea158ee83ee033bac7f0845c84ff",
    CERT / "results/manifest.json": "1b89f2bbf7a7a546e8c26c4dbc925ff3a67eff3d189c9d7b89d6712e02a86cd0",
    CERT / "results/validation.json": "572704d46ee4722ffd536cea24d57b149376c8794bc8c7c6745cce6d1c63fec5",
    PREV / "results/2023-04-15.json.gz": "212b42af4a30c48208f8fa3dfa80da0f44e48a83e44bf3b091098b5d889734cf",
    PREV / "results/manifest.json": "a7efce651805d368e2a9d1e82841f95023c544dd981cc09abcd856382705f601",
}


def signatures():
    for path, pin in KNOWN.items():
        check(sha(path) == pin, path.name)
    source = read(PREV / "results/manifest.json")["inputs_relative_to_code"]
    previous = read(CERT / "results/manifest.json")["inputs_relative_to_code"]
    frozen = [
        GAP / "gap_grid.py",
        GAP / "gap_path.py",
        HERE.parent / "E240-elexon-schedule/schedule.py",
        HERE.parent / "E234-flag-ceiling/engine.py",
        CODE / "tools/markov_charts.py",
        CODE / "tools/markov_fiber.py",
        CODE / "docs/research/mae-factor.md",
        CERT / "certificate.py",
        CERT / "record.py",
    ]
    for f in frozen:
        name = f.relative_to(CODE).as_posix()
        check(sha(f) == (previous if f.parent == CERT else source)[name], name)
    scripts = [
        HERE / (name + ".py")
        for name in ("forward_gate", "forward_grid", "forward_rule", "forward_fetch", "forward_decision")
    ]
    return {
        f.relative_to(CODE).as_posix(): sha(f)
        for f in [*KNOWN, *frozen, *scripts, RAW / "protocol.md", RAW / "requests.json"]
    }


def synthetic(day):
    stamps = []
    for i in range(1, 7):
        t, local, period, cuts = schedule(day, i)

        def record(ds, p, value, start=t, d=local, k=period):
            return {
                "dataset": ds,
                "boundary": "N",
                "startTime": iso(start),
                "publishTime": iso(p),
                "settlementDate": d,
                "settlementPeriod": k,
                "demand": value,
            }

        stamps.extend(
            [
                record("NDF", cuts["N"], 104),
                record("NDF", cuts["B"], 100),
                record("NDF", cuts["F"], 98),
                record("NDF", t, 999),
                record("INDO", t, 0),
            ]
        )
        if i != 5:
            stamps.append(record("INDO", t + (3 if i == 1 else 1) * HALF, 100 if i % 2 else 104))
    return stamps


def oracle(events):
    from certificate import UNIT, curve

    pairs = []
    for e in events:
        z, g = F(e["Z"]), F(e["g"])
        check(z.denominator == g.denominator == 1, "technical grid in integer MW")
        pairs.append((int(z), int(g)))
        a, b = curve(pairs, "one_MW").at(RATE)
        lo, hi = map(F, e["W"])
        check(a <= lo * UNIT <= hi * UNIT <= b, "independent integer enclosure")
        check((a >= THRESHOLD * UNIT) if e["crossing"] else (b < THRESHOLD * UNIT), "independent hit")


def known_april():
    from certificate import UNIT

    rows = json.loads(gzip.decompress((PREV / "results/2023-04-15.json.gz").read_bytes()))
    expected = read(CERT / "results/validation.json")["checks"]["one_MW"]["first_decisions"]["2023-04-15"]
    first = {}
    for arm in ARMS:
        path = replay(rows["rows"][:336], arm)
        check(path["first"]["flags"] == expected[arm]["first"], "old tick")
        for e, prior in zip(path["events"], rows["paths"][arm]["events"][:336], strict=True):
            check(e["flags"] == prior["flags"] and e["Z"] == prior["Z"] and e["g"] == prior["g"], "prior flag/input")
        for t, lower, upper in expected[arm]["checks"]:
            e = path["events"][t - 1]
            lo, hi = map(F, e["W"])
            check(e["flags"] and lower <= lo * UNIT <= hi * UNIT <= upper, "E247 proof")
        first[arm] = path["first"]["flags"]
    check(first == {"current": None, "switched": 305}, "April 2023")
    return first


def pilot():
    stop()
    pins = signatures()
    check(sys.version_info[:2] == (3, 12) and version("river") == "0.26.1", "runtime")
    cert = read(CERT / "results/certificates.json")["one_MW"]
    check(cert == {"kind": "common", "units": "one_MW", "atoms": {str(RATE): "1"}} and THRESHOLD == 2000, "coefficient")
    equal = compare([(F(50), F(50), F(40), ["ph"])] * 12)
    check(all(e["p_upper"] == "1" and e["W"] == ["1", "1"] and not e["crossing"] for e in equal["events"]), "equal")
    oracle(equal["events"])
    constant = compare((F(2340), F(100), F(100), ["adwin"] if i in (14, 17, 18) else []) for i in range(1, 23))
    oracle(constant["events"])
    check(constant["first"] == {"flags": 17, "standalone": 15}, "constant clock")
    check([e["tick"] for e in constant["events"] if "flags" in e["issued"]] == [17], "one issue")
    check(not constant["events"][14]["flags"] and constant["events"][14]["crossing"], "flag cannot carry")
    clocks = {}
    for day in (DAYS[0], DAYS[2]):
        rows, cov = grid(day, synthetic(day))
        usable = validate(day, rows, cov)
        check(
            len(usable) == 4 and cov["valid"] == 5 and cov["first_gap"]["tick"] == 5 and cov["delayed"] == 2, "prefix"
        )
        log = replay(usable, "current")["events"]
        check([x["Z"] for x in log] == ["4", "-4", "4", "-4"], "signs")
        oracle(log)
        clocks[str(day)] = {
            "anchor": cov["anchor"],
            "delayed": cov["delayed"],
            "gap": 5,
            "prefix": 4,
            "valid": 5,
            "cuts_at_145": rows[144]["cuts"],
        }
    return {
        "protocol": PROTOCOL,
        "rights": RIGHTS,
        "rate_per_MW": str(RATE),
        "threshold": THRESHOLD,
        "q": "1/2000",
        "sha256_relative_to_code": pins,
        "python": sys.version.split()[0],
        "river": version("river"),
        "equal": len(equal["events"]),
        "constant": constant["first"],
        "mixed": clocks,
        "april_2023_by_336": known_april(),
    }


def gate(verify=False):
    stop()
    raw = (HERE / "README.md").read_bytes()[:14364]
    check(sha256(raw).hexdigest() == PROTOCOL, "protocol")
    if not verify:
        RAW.mkdir(exist_ok=True)
    save(RAW / "protocol.md", raw, verify)
    tasks = plan()
    save(RAW / "requests.json", encode(tasks), verify)
    save(RAW / "pilot.json", encode(pilot()), verify)
    return tasks["requests"]


if __name__ == "__main__":
    print("sealed", len(gate()), "requests", sha(RAW / "pilot.json"))
