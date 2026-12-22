"""Three artificial E240 publication histories. Never accesses the network."""

import hashlib
from datetime import timedelta
from time import perf_counter

from policies import ARMS, episode
from schedule import (
    CALENDAR,
    CODE,
    HALF,
    HERE,
    NIGHT,
    PROTOCOL,
    RAW,
    A,
    N,
    check,
    encode,
    first,
    geometry,
    iso,
    join,
    offset,
    read,
    requests_for,
    save,
    sha,
    stop,
    utc,
)


def history(k):
    day = CALENDAR[0 if k == 0 else 1]
    rows = []
    for i in range(N):
        t = first(day) + i * HALF
        local, period, now, far = geometry(t, offset(day))
        base = {"settlementDate": local, "settlementPeriod": period, "startTime": iso(t)}

        def forecast(pub, value, base=base):
            return {**base, "dataset": "NDF", "boundary": "N", "demand": value, "publishTime": iso(pub)}

        now_value, far_value = ((1020, 1100), (1100, 1000), (980, 980))[k]
        current = forecast(now, now_value)
        rows.extend([forecast(far, far_value), current])
        if i == 0:
            rows.append(current)
            rows.append({**current, "boundary": "X", "demand": 500})
        if k == 2 and i == 1000:
            rows.append(forecast(now, 1021))
        if k == 1 and i == 1100:
            continue
        p = t + HALF + (3 * HALF if i == A else timedelta())
        actual = {**base, "dataset": "INDO", "demand": 1000, "publishTime": iso(p)}
        rows.append(actual)
        if i == A:
            rows.append({**actual, "demand": 700, "publishTime": iso(t)})
    return day, rows


def source():
    step = NIGHT / "step-12.json"
    old = HERE.parent / "E239-adaptive-field/results/manifest.json"
    check(sha(RAW / "protocol.md") == PROTOCOL, "protocol")
    check(sha(step) == "adeba730e4fc515975c48c03b1b583ac444faae7f6a650c5cbf2cfcdb0de58fa", "step 12")
    check(sha(old) == "d769f7a7cbc604b892f9ce7c32afa30c0a15d8d59f0ee1ed209a10489be20a1c", "E239")
    files = read(step)["evidence"]["sha256_relative_to_code"]
    check(len(files) == 11, "adaptive sources")
    other = read(old)["inputs"]["sha256"]
    for k in (
        "experiments/E234-flag-ceiling/engine.py",
        "tools/markov_charts.py",
        "tools/markov_fiber.py",
        "tools/markov_followup.py",
        "tools/markov_oracle.py",
    ):
        files[k] = other[k]
    for k, h in files.items():
        check(sha(CODE / k) == h, k)
    for p in (
        step,
        old,
        RAW / "protocol.md",
        *(HERE / f"{s}.py" for s in ("schedule", "policies", "preflight", "download", "test_schedule")),
    ):
        files[p.relative_to(CODE).as_posix()] = sha(p)
    return files


def checks():
    rows = []
    check(sum(len(list(requests_for(day))) for day in CALENDAR) == 512, "request inventory")
    for k in range(3):
        stop()
        day, records = history(k)
        grid, coverage = join(day, records)
        check(coverage["prefix"] == (N, 1100, 1000)[k], "gap")
        check(coverage["anchor"] == ("2022-08-28T23:00:00Z" if k == 0 else "2022-12-25T00:00:00Z"), "calendar")
        check(coverage["blocked_by_previous"] == 2 and coverage["early_INDO_intervals"] == 1, "availability")
        check(
            grid[A + 1]["available"] == grid[A]["actual"]["published"] and grid[A]["actual"]["mw"] == "1000", "buffer"
        )
        check(coverage["raw"]["NDF_duplicates"] == 1 and coverage["raw"]["excluded_boundary"] == 1, "dedup")
        if k == 1:
            check(grid[1200]["settlement_date"] == "2023-01-01" and grid[1200]["period"] == 1, "year boundary")
        if k == 2:
            check(grid[1000]["errors"] == ["now_ambiguous"] and grid[A]["switched"] == 0, "conflict and exact 2%")
        extras = [
            {**r, "demand": 9999, "publishTime": iso(utc(r["startTime"]) - timedelta(minutes=1))}
            for r in records
            if r["dataset"] == "NDF" and r["boundary"] == "N"
        ]
        changed, _ = join(day, list(reversed(records + extras)))
        check(grid == changed, "late forecasts changed previously evaluated rows")
        result = episode(grid, coverage, audit_all=True, compare_cli=k == 0)
        check(result["available"] == (k != 2), "deadline availability")
        if k < 2:
            check(result["arms"]["switched"]["planned"]["p_fixed"] == "1/2081", "step")
            check(result["arms"]["switched"]["D_star"] and result["primary"]["more_misses"] == (k == 0), "sign")
            check(result["arms"]["switched"]["planned"]["decisions"]["standalone"]["tick"] == 336, "one issue")
        check(k != 0 or result["primary"]["success"], "OR pilot")
        rows.append(
            {
                "test": k,
                "coverage": coverage,
                "primary": result["primary"],
                "grid_sha256": hashlib.sha256(encode(grid)).hexdigest(),
                "replay_sha256": hashlib.sha256(encode(result)).hexdigest(),
                "cli": {n: [result["arms"][n][m]["cli_sha256"] for m in ("planned", "continuous")] for n in ARMS},
            }
        )
    return rows


def gate(verify=False):
    stop()
    if not verify and not (RAW / "protocol.md").exists():
        check(sha(HERE / "README.md") == PROTOCOL, "frozen card")
        RAW.mkdir(exist_ok=True)
        save(RAW / "protocol.md", (HERE / "README.md").read_bytes())
    inputs = source()
    path = RAW / "pilot.json"
    if verify or not path.exists():
        t = perf_counter()
        values = checks()
        if verify:
            check(values == read(path)["checks"], "pilot replay")
        else:
            save(path, encode({"inputs": inputs, "checks": values, "seconds": perf_counter() - t}))
    report = read(path)
    check(inputs == source() == report["inputs"] and len(report["checks"]) == 3, "pilot gate")
    print("pilot", report["seconds"], sha(path), flush=True)
    return report
