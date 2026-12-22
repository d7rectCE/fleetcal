"""E261. Reuse E260 under an explicit ten-address design."""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E260-small-deadline"))
from kernel import A, batches, masses, select, transition


def save(name, data, verify):
    p = ROOT / "results" / name
    if verify:
        assert p.read_bytes() == (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(
            "utf-8"
        )
    else:
        p.parent.mkdir(exist_ok=True)
        with p.open("x", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def develop(verify=False):
    weights = np.exp(-np.arange(721) / np.array([10.0, 13.0, 16.0])[:, None])
    params = np.array(
        [
            [d, 1, r, t * m, cap]
            for d, m in enumerate([0.8, 1, 1.18])
            for r in [0.04, 0.10, 0.17]
            for t in (108, 124)
            for cap in (0.08, 0.20)
        ]
    )
    ratios = [(0.062, 0.668), (0.0618, 0.667), (0.062, 0.667), (0.0618, 0.668)]
    configs = [(np.log(transition(np.array(v) * 400) / transition(A)).ravel()) for v in ratios]
    hits = np.zeros((len(configs), len(params)))
    est = np.zeros((*hits.shape, 25, 25))
    ax = 0.06 + 0.001 * np.arange(-10, 15)
    ay = 0.66 + 0.004 * np.arange(-10, 15)
    for data in batches(26102, 2, 60000, 9):
        x, dates, bank, flags = data
        for a, vec in enumerate(configs):
            raw = select(x, flags, bank, weights, params, vec)
            dt = raw[:, :, 0] - dates[:, None]
            hits[a] += ((dt >= 0) & (dt < 192)).sum(axis=0)
            for j in range(len(params)):
                est[a, j] += masses(raw[:, j], ax, ay)
    result = []
    for i, rat in enumerate(ratios):
        for p, h, z in zip(params, hits[i], est[i], strict=True):
            a, b = np.unravel_index(z.argmax(), z.shape)
            power = h / 60000
            risk = z.max() / 600
            result.append([power - 0.065 * np.log(risk / 0.05), rat, p.tolist(), power, risk, ax[a], ay[b]])
    result.sort(reverse=True)
    for r in result[:8]:
        print(r)
    save("development.json", result, verify)


def pilot(verify=False):
    from locked import LOG, PARAM, WEIGHTS, direct

    hits = []
    for law in range(3):
        data = next(batches(26101, law, 120, 9))
        x, _, bank, flags = data
        out = select(x, flags, bank, WEIGHTS, PARAM, LOG)[:, 0]
        direct(data, out)
        hits.append(int(sum(out[:, 0] > 0)))
    print(hits)
    save("pilot.json", hits, verify)


def series(i, verify):
    from locked import risk, simulate, tables

    tab = tables(risk(9))
    for law in range(3):
        print(simulate(26101, law, 120, tab if law == 2 else None, small=True, root=ROOT, ten=True))
    simulate(26121 + i, 2, 800000, verify=verify, root=ROOT, ten=True)
    for law in [2, 0, 1]:
        simulate(26111 + i, law, 400000 if law == 2 else 40000, tab if law == 2 else None, verify, root=ROOT, ten=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    grp = parser.add_mutually_exclusive_group(required=True)
    for tag in ["pilot", "dev", "main", "verify", "summary", "audit"]:
        grp.add_argument("--" + tag, action="store_true")
    grp.add_argument("--series", type=int, choices=(0, 1))
    args = parser.parse_args()
    if args.pilot or args.verify:
        pilot(args.verify)
    if args.dev or args.verify:
        develop(args.verify)
    if args.series is not None:
        series(args.series, False)
    if args.main or args.verify:
        for i in range(2):
            series(i, args.verify)
    if args.main or args.summary or args.verify or args.audit:
        from calibration import summarize

        report = summarize(ROOT, 26100)
        save("summary.json", report, args.verify or args.audit)
        for r in report["series"]:
            print(r["seed"], r["U"], r["unconditional_lower"], r["optimal_upper"])
        print(report["verdict"])
