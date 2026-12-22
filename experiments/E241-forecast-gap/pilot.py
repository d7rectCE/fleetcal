"""E241 pre-acquisition gate. The artificial fixtures need no files from either archive."""

import hashlib
import platform
from datetime import timedelta
from importlib.metadata import version
from time import perf_counter

from gap_grid import (
    CODE,
    DAYS,
    HALF,
    HERE,
    NIGHT,
    PROTOCOL,
    RAW,
    H,
    anchor,
    check,
    geometry,
    grid,
    iso,
    requests,
    stop,
    utc,
)
from gap_path import event, history, hit, plan, replay
from schedule import encode, read, save, sha

from fleetcal.forecast_gap import ForecastGapMonitor


def inputs():
    step = NIGHT / "step-15.json"
    check(sha(step) == "4cb3cd3c655193def09f46998378bcb0756e382e7338b314fe6c35be009121dc", "step 15")
    pins = read(step)["evidence"]["sha256_relative_to_code"]
    pins.update(
        {
            "experiments/E240-elexon-schedule/schedule.py": "4e90c0b43f4ae5c261429cfa579a496d2149bc762c55c70a47e4e7bf5a8b8a82",
            "experiments/E234-flag-ceiling/engine.py": "5d0ca6ab272b46b9536d4c846ac97ce254fa59fbd279337f306fe461e8b27de3",
            "tools/markov_charts.py": "e003bd03e5a9b265def0505ec104aa5d324a5dc0dd3644c90c69dcd70d613725",
        }
    )
    for k, v in pins.items():
        check(sha(CODE / k) == v, k)
    for p in (
        step,
        RAW / "protocol.md",
        *(HERE / (n + ".py") for n in ("pilot", "gap_path", "gap_grid", "acquire", "test_gap_pilot")),
    ):
        pins[p.relative_to(CODE).as_posix()] = sha(p)
    check(sha(RAW / "protocol.md") == PROTOCOL, "protocol")
    versions = [platform.python_version(), version("river"), version("numpy")]
    check(versions == ["3.12.10", "0.26.1", "2.3.5"], "versions")
    return {"versions": versions, "sha256": pins}


def synthetic(k):
    day = DAYS[k % 2]
    base = anchor(day) - 144 * HALF
    records = []
    for i in range(H):
        start = base + i * HALF
        local, slot, now, far = geometry(start, timedelta(hours=int(day.month == 6)))
        common = {"startTime": iso(start), "settlementDate": local, "settlementPeriod": slot}
        n, b = (1000, 1000)
        if k == 1:
            n, b = (1020, 1000) if not i % 2 else (1000, 1025 + i % 13)
        for p, v in ((far, 1100), (start - 3 * HALF, b), (now, n)):
            rec = {**common, "dataset": "NDF", "boundary": "N", "demand": v, "publishTime": iso(p)}
            records.append(rec)
        if i == 0:
            records.extend([rec.copy(), {**rec, "boundary": "X", "demand": 555}])
        if k == 2 and i == 210:
            records.append({**rec, "demand": 1555})
        if k == 2 and i == 204:
            continue
        pub = start + HALF + (2 * HALF if k == 2 and i == 50 else timedelta())
        outcome = {**common, "dataset": "INDO", "demand": 1000, "publishTime": iso(pub)}
        records.append(outcome)
        if i == 0:
            records.append({**outcome, "publishTime": iso(start), "demand": 500})
    return day, records


def checks():
    urls = list(requests())
    check(len(urls) == len({r["url"] for r in urls}) == 272, "request calendar")
    tests = []
    for k in range(3):
        stop()
        day, records = synthetic(k)
        rows, cov = grid(day, records)
        check(cov["raw"]["NDF_duplicates"] == cov["early_INDO"] == 1, "duplicates/early")
        check(cov["anchor"] == ("2022-06-14T23:00:00Z" if k == 1 else "2022-02-15T00:00:00Z"), "offset")
        check(rows[144]["date"] == str(day) and rows[144]["period"] == 1 and rows[143]["period"] == 48, "slots")
        for r in rows:
            t = utc(r["start"])
            check(utc(r["N"]["published"]) == t - HALF and utc(r["B"]["published"]) == t - 3 * HALF, "N/B cutoff")
            check(r["F"]["published"] == iso(utc(r["date"] + "T13:00Z") - 48 * HALF), "F cutoff")
        later = [
            {**r, "demand": 12345, "publishTime": iso(utc(r["startTime"]) - timedelta(seconds=30))}
            for r in records
            if r["dataset"] == "NDF"
        ]
        check(rows == grid(day, reversed(records + later))[0], "lookahead")
        part = rows[: cov["prefix"]]
        check(len(part) == (H, H, 204)[k], "prefix")
        names = history(part, "switched")
        # Synthetic gate is external. Only real references are used on the archives.
        if k == 0:
            names = [["ph"] if t == 160 else [] for t in range(1, H + 1)]
        run = replay(part, "switched", "B", names, check_cli=k == 0)
        if k == 0:
            check(all(r["D"] == "0" for r in run["events"][:144]), "equal forecasts")
            check(run["first"]["gap"]["standalone"] == 157 and run["first"]["gap"]["flags"] == 160, "delayed flag")
            check(hit(run["events"][156]["p_gap"]) and not hit(run["events"][155]["p_gap"]), "threshold")
            spec = ForecastGapMonitor(**plan("flags"))
            valid = event(part[0], "switched", "B", [])
            try:
                spec.update(**{**valid, "control_fact_id": "bad"})
            except ValueError:
                check(spec.update(**valid).tick == 1, "consumed tick on mismatch")
            else:
                raise ValueError("ID mismatch not detected")
        elif k == 1:
            check(
                [v["D"] for v in run["events"][:2]] == ["1", "-1"]
                and rows[0]["N"]["bit"] == 0
                and rows[1]["B"]["bit"] == 1,
                "signs/2 percent",
            )
        else:
            check(
                cov["delayed"] == 2 and cov["max_extra_s"] == 1801 and rows[52]["reveal"] > rows[51]["reveal"], "buffer"
            )
            check(rows[204]["errors"] == ["actual_missing"] and rows[210]["errors"] == ["N_ambiguous"], "gap/conflict")
            check(all(r["reveal"] is None for r in rows[204:]), "bridged gap")
        tests.append(
            {
                "case": k,
                "coverage": cov,
                "decisions": run["first"],
                "cli": run["cli_sha256"],
                "sha256": hashlib.sha256(encode([rows, run])).hexdigest(),
            }
        )
    return tests


def gate(verify=False):
    stop()
    if not verify and not (RAW / "protocol.md").exists():
        check(sha(HERE / "README.md") == PROTOCOL, "frozen card")
        RAW.mkdir(exist_ok=True)
        save(RAW / "protocol.md", (HERE / "README.md").read_bytes())
    pins = inputs()
    path = RAW / "pilot.json"
    if verify or not path.exists():
        t = perf_counter()
        cases = checks()
        if verify:
            check(read(path)["cases"] == cases, "pilot replay")
        else:
            save(path, encode({"inputs": pins, "cases": cases, "seconds": perf_counter() - t}))
    report = read(path)
    check(report["inputs"] == pins == inputs() and len(report["cases"]) == 3, "pilot gate")
    print("pilot", report["seconds"], sha(path), flush=True)
    return report


if __name__ == "__main__":
    gate()
