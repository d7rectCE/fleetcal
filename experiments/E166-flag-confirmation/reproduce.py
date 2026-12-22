"""E166. Recompute the blocks or verify the stored summaries."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numba
import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "E165-stream-pvalue"
sys.path.insert(1, str(BASE))
RESULTS = ROOT / "results"
REPORT = ROOT / "report"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Result changed at {path}, use a clean copy")
    else:
        path.write_bytes(data)


def encode(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2).encode("utf-8") + b"\n"


def scores(times, seed, case, num_changed):
    from panels import LABELS
    from summarize import details, interval

    entries = []
    primary = []
    null = num_changed == 0
    for i, method in enumerate(LABELS):
        if 2 <= i <= 5:
            continue
        hit, truth, _ = times[:, i].T
        n = len(hit)
        stats = details(hit, 513)
        row = {"seed": seed, "scenario": case, "method": method, **stats}
        if i <= 6:
            valid = (truth == 1) & (hit >= 513) & (hit <= 704)
            assert not null or not truth.any()
            correct = int(valid.sum())
            false = int(((hit > 0) & (truth == 0)).sum())
            clo, chi = interval(correct, n)
            flo, fhi = interval(false, n)
            row.update(correct=correct, false=false, correct_lo=clo, correct_hi=chi, false_lo=flo, false_hi=fhi)
            if (null or case == "one45") and i in (0, 6):
                target = (0.0005 if i == 0 else 0.05) if null else 0.80
                k = false if null else correct
                lo, hi = interval(k, n, 0.05 / 12)
                good = hi <= target if null else lo >= target
                bad = lo > target if null else hi < target
                primary.append(
                    {
                        "seed": seed,
                        "scenario": case,
                        "method": method,
                        "k": k,
                        "n": n,
                        "value": k / n,
                        "lo": lo,
                        "hi": hi,
                        "target": target,
                        "result": "pass" if good else ("fail" if bad else "open"),
                    }
                )
        else:
            row.update(correct=None, false=None, correct_lo=None, correct_hi=None, false_lo=None, false_hi=None)
        entries.append(row)
    false_local = (times[:, 1:6, 0] > 0) & (times[:, 1:6, 1] == 0)
    per = false_local.sum(axis=1)
    bounds = np.array([interval(int(col.sum()), len(col), 0.01) for col in false_local.T])
    lo, hi = bounds.sum(0)
    risk = {
        "seed": seed,
        "scenario": case,
        "n": len(times),
        "ev": per.mean(),
        "lo": lo,
        "hi": hi,
        "any": (per > 0).mean(),
        "three": (per >= 3).mean(),
        "unchanged": 5 - num_changed,
        "unaffected_false": false_local[:, num_changed:].sum(),
    }
    return entries, risk, primary


def main():
    from panels import BLOCK, CASES, SEEDS, design, sample, smoke
    from summarize import write_csv

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=next((x / "data" for x in ROOT.parents if (x / "data" / "AUDUSDrfd_H1_1.csv").is_file()), Path("data")),
    )
    modes = parser.add_mutually_exclusive_group()
    for flag in ("smoke", "replay", "verify"):
        modes.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    numba.set_num_threads(min(8, numba.config.NUMBA_NUM_THREADS))
    if not args.replay:
        tests = smoke()
        print("Smoke:", tests, flush=True)
        if args.smoke:
            return

    import archive_eval

    RESULTS.mkdir(exist_ok=True)
    status = RESULTS / "status.json"
    old = json.loads(status.read_bytes()) if status.exists() else None
    if (args.replay or args.verify) and (not old or old["state"] != "complete"):
        raise ValueError("Missing complete run")
    sources = [ROOT / name for name in ("confirm.py", "panels.py", "archive_eval.py")]
    sources.extend(
        BASE / name for name in ("stream.py", "prospective.py", "fx_replay.py", "fx_data.py", "results/archive.json")
    )
    codes = {p.name: digest(p) for p in sources}
    if old and old["inputs"] != codes:
        raise ValueError("Changed inputs")
    hashes = {}
    decisions = []
    risks = []
    main_rows = []
    for seed in SEEDS:
        for case in CASES:
            n, _, changed, _, _ = design(case)
            assert n % BLOCK == 0
            blocks = []
            for j in range(n // BLOCK):
                path = RESULTS / f"{seed}-{case}-{j:02}.npy"
                if not args.replay:
                    data = sample(seed, case, j, BLOCK)
                    if path.exists():
                        np.testing.assert_array_equal(np.load(path, allow_pickle=False), data)
                    else:
                        np.save(path, data, allow_pickle=False)
                hashes[path.name] = digest(path)
                blocks.append(np.load(path, allow_pickle=False))
            entries, risk, primary = scores(np.concatenate(blocks), seed, case, changed)
            decisions.extend(entries)
            risks.append(risk)
            main_rows.extend(primary)
            print(seed, case, n, flush=True)
    assert len(main_rows) == 12
    fx = RESULTS / "archive.json"
    if not args.replay:
        save(fx, encode(archive_eval.calculate(args.data)))
    hashes[fx.name] = digest(fx)
    if old:
        assert old["artifacts"] == hashes
    else:
        save(
            status,
            encode({"state": "complete", "block_size": BLOCK, "inputs": codes, "smoke": tests, "artifacts": hashes}),
        )
    REPORT.mkdir(exist_ok=True)
    for name, rows in [
        ("primary", main_rows),
        ("decisions", decisions),
        ("ev", risks),
        ("archive", archive_eval.summarize(json.loads(fx.read_bytes()))),
    ]:
        write_csv(REPORT / f"{name}.csv", rows)
    from limits import export
    from plot_confirm import draw

    export(ROOT)
    draw(REPORT)
    print("Verified", len(hashes), "outputs", [x["result"] for x in main_rows])


if __name__ == "__main__":
    main()
