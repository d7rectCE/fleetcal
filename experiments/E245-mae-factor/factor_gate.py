"""Pin the pre-data protocol and calendar; run only synthetic paths before data access."""

import sys
from fractions import Fraction as F
from importlib.metadata import version

from factor_grid import CODE, DAYS, HALF, HERE, MAE, PROTOCOL, RAW, grid, plan, schedule, stop, validate
from factor_path import RULES, compare, firsts
from schedule import check, encode, iso, save, sha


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


def pilot():
    stop()
    check(sys.version_info[:3] == (3, 12, 10) and version("river") == "0.26.1", "runtime")
    module = CODE / "fleetcal/mae_factor.py"
    design = CODE / "docs/research/mae-factor.md"
    check(sha(module) == "bbeed0f696e1947920416a4690fe6fcf15280b03fa55cb061872c7a933e15724", "module")
    check(sha(design) == "233bed6057cb6700258c87af9af7bd6b7ba64e8174248966598e43712fea6f37", "design")
    equal = compare([(F(1), F(1), F(42), ["ph"])] * 8)
    check(all(r["u"] is None and not any(r["crossing"].values()) and r["E"] == ["1", "1"] for r in equal), "equal")
    path = compare((F(4), F(), F(1), ["ph"] if i == 78 else []) for i in range(1, 94))
    first = firsts(path)
    check([first[r]["standalone"] for r in RULES] == [90, 78, 63], "technical times")
    check([first[r]["flags"] for r in RULES] == [None, 78, 78], "one flag")
    check(firsts([{**r, "flags": ["cusum", "ddm"]} for r in path])["full"]["flags"] == 63, "one slot")
    clocks = {}
    for day in DAYS[:2]:
        rows, cov = grid(day, synthetic(day))
        usable = validate(day, rows, cov)
        check(len(usable) == 4 and cov["valid"] == 5 and cov["first_gap"]["tick"] == 5 and cov["delayed"] == 2, "gap")
        check([usable[0][k]["mw"] for k in ("N", "B", "F")] == ["104", "100", "98"], "versions")
        log = compare((F(r["N"]["mw"]), F(r["B"]["mw"]), F(r["Y"]["mw"]), []) for r in usable)
        check([e["S"] for e in log] == ["1", "0", "1", "0"], "signs")
        clocks[str(day)] = {
            "anchor": cov["anchor"],
            "delayed": cov["delayed"],
            "gap": 5,
            "prefix": len(usable),
            "valid": 5,
            "cuts_at_145": rows[144]["cuts"],
        }
    paths = [module, design, MAE / "mae_exact.py", *(HERE / f"factor_{s}.py" for s in ("grid", "path", "gate"))]
    return {
        "protocol": PROTOCOL,
        "python": sys.version.split()[0],
        "river": version("river"),
        "equal": len(equal),
        "constant_first": first,
        "mixed": clocks,
        "sha256": {p.relative_to(CODE).as_posix(): sha(p) for p in paths},
    }


def gate(verify=False):
    stop()
    source = HERE / "README.md"
    target = RAW / "protocol.md"
    if not verify:
        RAW.mkdir(exist_ok=True)
    data = target.read_bytes() if target.exists() else source.read_bytes()
    check(source.read_bytes().startswith(data), "protocol prefix")
    import hashlib

    check(hashlib.sha256(data).hexdigest() == PROTOCOL, "protocol")
    save(target, data, verify)
    tasks = plan()
    save(RAW / "requests.json", encode(tasks), verify)
    result = pilot()
    save(RAW / "pilot.json", encode(result), verify)
    return tasks["requests"]


if __name__ == "__main__":
    print("gate passed, queries", len(gate()))
