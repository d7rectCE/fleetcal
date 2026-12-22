"""Frozen E242 gate, using three artificial logs. No archive access here."""

import hashlib
import json
import platform
from fractions import Fraction as F
from math import factorial
from pathlib import Path
from time import perf_counter

from mae_exact import INVERSE_Q, RHO, SCALE, crossing, envelope, exp_bound, fixed, probability_squared, require, upper_p

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
RAW = HERE / "results"
REPORT = HERE / "report"
NIGHT = CODE / "docs/research/markov-selective/night"
METHOD = CODE / "docs/research/forecast-mae.md"
PROTOCOL = "0c6473d1786b50c0e208b97dda04a5d1c9ad7a1c54efb7d49803bc8cb42dc559"
DESIGN = "057fb4ab2d19394c97e0c050c62bf71b8717f72d845c09f9d25251b33f1d3ccd"
RIGHTS = "Contains BMRS data © Elexon Limited copyright and database right 2026."


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def encode(x):
    return (json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def save(p, data, verify=False):
    if verify or p.exists():
        require(p.read_bytes() == data, f"mismatch {p.name}")
    else:
        with p.open("xb") as f:
            f.write(data)
    return sha(p)


def direct(x, n):
    return sum((x**j / factorial(j) for j in range(n + 1)), F())


def direct_p2(s, v):
    if s <= 0:
        return F(1)
    x = F(s * s, 2 * (RHO + v))
    return min(F(1), F(RHO + v, RHO) / (2 * direct(x, 48) - 1) ** 2)


def near_log():
    # Adjacent decimals. Their position relative to log(2000) is certified
    # here using the Taylor remainder, independent of any logarithm call.
    lo = F("7.60090245954208236147120648551126919087880460024657418222066371239611145")
    hi = lo + F(1, 10**71)
    n = 115
    upper = direct(lo, n) + lo ** (n + 1) / factorial(n + 1) / (1 - lo / (n + 2))
    require(upper < 2000 < direct(hi, n), "log bracket")
    left, right = exp_bound(lo), exp_bound(hi)
    require(not left[0] and right[0], "near-log decisions")
    return {"lower": str(lo), "upper": str(hi), "orders": [left[1], right[1]], "direct_order": n}


def prefix(records):
    out = []
    for t, r in enumerate(records, 1):
        if r is None:
            break
        require(r["tick"] == t, "nonconsecutive tick")
        out.append(r)
    return out


def synthetic(k, scale=1):
    for t in range(1, 421):
        a, b, y = 1, 0, 0
        flags = ["adwin"]
        if k == 1 and t <= 144:
            a = 0
        if k == 2:
            a, b, y = [(1, 0, 0), (0, 10, 4), (30, 30, 51), (2, 9, 10), (10, 4, 0)][(t - 1) % 5]
        if k == 3:
            flags = ["ph"] if t in (40, 41, 151, 154) else []
            if t == 176:
                yield None
                continue
        a, b, y = F(a * scale), F(b * scale), F(y * scale)
        yield {
            "tick": t,
            "a": a,
            "b": b,
            "y": y,
            "z": abs(a - y) - abs(b - y),
            "flags": flags,
            "start": None,
            "published": None,
            "reveal": None,
        }


def pilot_checks():
    powers = {}
    for d, expected in ((F(1), 34), (F(1, 2), 90), (F(1, 4), 293)):
        found = next(n for n in range(1, 721) if crossing(probability_squared(n * d, n)))
        require(
            found == expected
            and direct_p2(found * d, found) <= F(1, INVERSE_Q**2) < direct_p2((found - 1) * d, found - 1),
            "constant step",
        )
        powers[str(d)] = found
    b = [crossing(probability_squared(i, 192)) for i in (60, 61)]
    require(b == [False, True] and direct_p2(60, 192) > F(1, 2000**2) >= direct_p2(61, 192), "b at 192")
    lower = 1 - 1 / direct(F(625, 384), 24)
    require(lower > F("0.8035"), "joint lower bound")
    cases = []
    for k in (1, 2, 3):
        stop()
        events = prefix(synthetic(k))
        log = envelope(events)
        state, pairs, first = fixed(events, log)
        for t, (item, pair) in enumerate(zip(log, pairs, strict=True), 1):
            p2 = F(*pair)
            shown = F(item["p_upper"])
            require((shown - F(1, SCALE)) ** 2 < p2 <= shown**2, "upper display")
            # T_96(2x) <= U² gives a stronger check than a single threshold.
            if t % 13 == 0 or t in (1, 2, 33, 34, 40, 144, 145, 151, 178, len(events)):
                u = state.u
                s, v = F(item["sum_Z"]) / u, F(item["sum_g2"]) / u**2
                require(p2 == direct_p2(s, v), "direct fixed polynomial")
                require(1 / p2 <= direct(2 * F(item["exponent"]), 96), "U domination")
        if k == 1:
            require(state.sigma == 145 and first == {"flags": 178, "standalone": 178}, "coincidence")
            require(all(x["p_upper"] == "1" and not x["possible"] for x in log[:144]), "zero prefix")
        elif k == 2:
            enlarged = prefix(synthetic(k, 1000))
            large_log = envelope(enlarged)
            big, other, issued = fixed(enlarged, large_log)
            require(big.u == 1000 and state.u == 1 and first == issued, "first scale")
            require(all(F(*p) == F(*r) for p, r in zip(pairs, other, strict=True)), "unit conversion")
            require(
                F(log[1]["sum_Z"]) == -1 and sum(F(x["Z"]) / F(x["g"]) for x in log[:2]) == F(4, 5), "reversed means"
            )
        else:
            require(len(events) == 175 and first == {"flags": 40, "standalone": 34}, "early issue or gap")
            require(log[150]["crossing"] and log[150]["flags"] and not log[150]["issued"], "second release")
            require(sum(len(x["issued"]) for x in log) == 2, "one release per policy")
        cases.append(
            {
                "case": k,
                "ticks": len(events),
                "u": str(state.u),
                "sigma": state.sigma,
                "first": first,
                "sha256": hashlib.sha256(encode(log)).hexdigest(),
            }
        )
    return {
        "cases": cases,
        "constant_steps": powers,
        "b60_b61": b,
        "power_lower_rational": str(lower),
        "near_log": near_log(),
        "p_on_grid": upper_p((1, INVERSE_Q**2)),
    }


def pilot_gate(verify=False):
    stop()
    require(platform.python_version() == "3.12.10", "Python runtime")
    require(sha(METHOD) == DESIGN, "method")
    if not verify and not (RAW / "protocol.md").exists():
        require(sha(HERE / "README.md") == PROTOCOL, "frozen protocol")
        RAW.mkdir(exist_ok=True)
        save(RAW / "protocol.md", (HERE / "README.md").read_bytes())
    require(sha(RAW / "protocol.md") == PROTOCOL, "protocol")
    paths = [
        RAW / "protocol.md",
        METHOD,
        *(HERE / f"{s}.py" for s in ("mae_exact", "technical", "test_mae_limit", "reproduce", "mae_report")),
    ]
    pins = {p.relative_to(CODE).as_posix(): sha(p) for p in paths}
    start = perf_counter()
    cases = pilot_checks()
    secs = perf_counter() - start
    path = RAW / "pilot.json"
    if verify or path.exists():
        secs = read(path)["seconds"]
    data = {"inputs": pins, "checks": cases, "seconds": secs, "python": platform.python_version()}
    print("pilot", save(path, encode(data), verify), flush=True)
    return data


if __name__ == "__main__":
    pilot_gate()
