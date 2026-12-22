"""Protocol driver. Run from code with Python 3.12."""

import argparse
import json
from itertools import product

import numpy as np
from kernel import HERE, A, batches, candidates, masses, risk, transition


def write(file, data, verify=False):
    blob = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    p = HERE / "results" / file
    if verify:
        assert p.read_bytes() == blob.encode("utf-8"), file
    else:
        p.parent.mkdir(exist_ok=True)
        with p.open("x", encoding="utf-8", newline="\n") as f:
            f.write(blob)


def pilot(verify=False):
    from fractions import Fraction as F

    # Weighted rank by enumerating each position, including tied scores and no hit.
    for marks in product(range(3), repeat=4):
        w = [F(0), F(2, 7), F(5, 3), F(2)]
        ranks = [min(F(1), sum(b for a, b in zip(marks, w, strict=True) if a >= s) / 4) for s in marks]
        for u in ranks:
            if u < 1:
                assert sum(v for r, v in zip(ranks, w, strict=True) if r <= u) <= 4 * u
    cases = []
    for law in range(3):
        data = next(batches(26001, law, 120))
        x, _dates, bank, flags = data
        raw = candidates(data, [10], [[0, 1, 0, 85, 1]])[:, 0]
        rat = transition(risk(19)) / transition(A)
        for i, path in enumerate(x):
            v = bank[i] + np.bincount(2 * path[:719] + path[1:720], minlength=4)
            lr = np.array([41 / 47, 3, 11 / 17, 39 / 33])[2 * path[719:-1] + path[720:]]
            first = 0
            for t in np.flatnonzero(flags[i]) + 1:
                vs = v + np.bincount(2 * path[719 : 719 + t] + path[720 : 720 + t], minlength=4)
                back = np.cumprod(lr[:t][::-1])[::-1][:529]
                mix = (back.sum() + 529 - len(back)) / 529
                j = max(0, t - 192)
                d = back[j:] @ np.exp(-(np.arange(j, len(back)) + 192 - t) / 10) / 529
                nr = vs.reshape(2, 2)
                mle = np.prod(((nr / nr.sum(axis=1, keepdims=True)) / transition(A)) ** nr)
                score = d / np.prod(rat**nr)
                if score >= 85 and mle / mix <= 1:
                    first = t
                    np.testing.assert_allclose(raw[i, 1:], [score / 85, 1 / mix, *vs], rtol=1e-10)
                    break
            assert first == raw[i, 0]
        cases.append(int(sum(raw[:, 0] > 0)))
    write("pilot.json", cases, verify)
    print("pilot", cases, flush=True)


def dev(verify=False):
    decays = [5, 10, 20]
    params = [
        [d, s, r, t, c]
        for d, (s, r, c), m in product(
            range(3),
            [(1, 0, 1), (1.4, 0, 1), (1, 0.09, 1), (0.8, 0.18, 1), (1, 0.09, 0.15), (0, 0, 1)],
            [0.65, 0.85, 1.05, 1.3],
        )
        for t in [m * [55, 90, 145][d]]
    ]
    n = 60000
    hits = np.zeros(len(params), int)
    est = np.zeros((len(params), 17, 17))
    ax = 0.06 + 0.002 * np.arange(-8, 9)
    ay = 0.66 + 0.01 * np.arange(-8, 9)
    for data in batches(26002, 2, n):
        raw = candidates(data, decays, params)
        dt = raw[:, :, 0] - data[1][:, None]
        hits += ((dt >= 0) & (dt < 192)).sum(axis=0)
        for j in range(len(params)):
            est[j] += masses(raw[:, j], ax, ay)
    result = []
    for p, h, z in zip(params, hits, est, strict=True):
        a, b = np.unravel_index(z.argmax(), z.shape)
        result.append([p, h / n, z.max() * 100 / n, ax[a], ay[b]])
    write("development.json", result, verify)
    for r in sorted(result, key=lambda r: r[1] - 0.06 * np.log(r[2] / 0.05), reverse=True)[:8]:
        print(r)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for tag in ["pilot", "dev", "main", "verify", "fresh", "summary", "audit"]:
        group.add_argument("--" + tag, action="store_true")
    args = parser.parse_args()
    if args.fresh:
        from calibration import fresh

        print(json.dumps(fresh(), allow_nan=False))
        return
    if args.pilot or args.verify:
        pilot(args.verify)
    if args.dev or args.verify:
        from design import design

        dev(args.verify)
        design(args.verify)
        design(args.verify, True)
    if args.main or args.verify:
        from locked import check, series

        print("locked pilot", check(), flush=True)
        for i in range(2):
            series(i, args.verify)
    if args.main or args.verify or args.summary or args.audit:
        from calibration import summarize

        report = summarize()
        write("summary.json", report, args.verify or args.audit)
        for r in report["series"]:
            print(r["seed"], r["U"], r["unconditional_lower"], r["optimal_upper"])
        print(report["verdict"])


if __name__ == "__main__":
    main()
