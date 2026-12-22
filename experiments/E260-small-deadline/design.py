"""Refine the cost on the development sample only."""

import sys

import numpy as np
from kernel import A, batches, masses, select, transition
from run import write


def design(verify, second=False):
    scales, mults, regs, th, caps, ratios = (
        (
            [7.0, 10.0, 13.0],
            [0.76, 1, 1.20],
            [0, 0.045, 0.09],
            (82, 88),
            (0.025, 0.08),
            [(0.061, 0.664), (0.06105, 0.6645), (0.06115, 0.664), (0.06105, 0.6635)],
        )
        if second
        else (
            [8.0, 11.0, 14.0],
            [0.85, 1, 1.15],
            [0.035, 0.09, 0.15],
            (78, 84),
            (0.08, 0.4),
            [(0.06105, 0.6655), (0.0612, 0.6665), (0.061, 0.6665), (0.0612, 0.6655)],
        )
    )
    weights = np.exp(-np.arange(721) / np.array(scales)[:, None])
    params = np.array([[d, 1, r, t * m, cap] for d, m in enumerate(mults) for r in regs for t in th for cap in caps])
    configs = [(np.log(transition(np.array(v) * 400) / transition(A)).ravel()) for v in ratios]
    hits = np.zeros((len(configs), len(params)))
    est = np.zeros((*hits.shape, 25, 25))
    ax = 0.06 + 0.0006 * np.arange(-10, 15)
    ay = 0.66 + 0.003 * np.arange(-10, 15)
    for data in batches(26002, 2, 60000):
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
    write("refine2.json" if second else "refine.json", result, verify)


if __name__ == "__main__":
    design("--verify" in sys.argv)
