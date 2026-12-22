"""Paired decomposition at the original decision tick. Diagnostic only."""

import json
import math
import sys

import numpy as np
from field import OUT, save, src
from kernel import batches


def verdict(n, mix, d):
    table = n.reshape(2, 2)
    a, b = table[:, 1] / table.sum(axis=1)
    p = np.array([1 - a, a, 1 - b, b])
    logm = float(n @ np.log(p / np.array([0.94, 0.06, 0.34, 0.66])))
    linear = float(n @ np.log(np.array([0.939 / 0.94, 0.061 / 0.06, 0.336 / 0.34, 0.664 / 0.66])))
    if not (0.03 <= a <= 0.10 and 0.5 <= b <= 0.8 and table[1].sum() <= 0.3 * n.sum()):
        return "rates", logm
    if logm - math.log(mix) > math.log(0.08):
        return "weight", logm
    if math.log(d) - linear - 0.045 * logm < math.log(106.5):
        return "score", logm
    return "pass", logm


def analyze(verify):
    import os

    import pandas as pd

    os.environ["UV_OFFLINE"] = "1"
    assert src.FILE.exists()
    errors, _ = src.data()
    rows = json.loads((OUT / "rows.json").read_bytes())
    profiles = json.loads((OUT / "profiles.json").read_bytes())
    periods = pd.date_range("2021-01-15", "2021-12-15", freq="15D")
    bank = []
    for i, r in enumerate(rows):
        bits = errors[r["address"]]
        h = bits[bits.index < periods[r["period"]]].tail(720).to_numpy()
        total = np.array(profiles[i // 20]["counts"])
        bank.append(total - np.bincount(h[:-1] * 2 + h[1:], minlength=4))
    rates = np.array([z["transition_quartiles"] for z in profiles])
    result = {
        "median_group_iqr": np.median(rates[:, 2] - rates[:, 0], axis=0).tolist(),
        "corr_range": np.quantile([z["correlation"] for z in profiles], [0, 0.5, 1]).tolist(),
    }
    for seed in [26331, 26332]:
        data = list(batches(seed, 2, len(rows)))
        x, dates, model, flags = [np.concatenate(col) for col in zip(*data, strict=True)]
        lost = {"rates": 0, "weight": 0, "score": 0}
        diff = []
        for i, r in enumerate(rows):
            s, t = r[f"{seed}-model"][:2]
            u = r[f"{seed}-real"][1]
            assert dates[i] == s
            if not s <= t < s + 192 or s <= u < s + 192:
                continue
            assert flags[i, t - 1] and u == 0 or (flags[i, t - 1] and u >= s + 192)
            path = x[i, : 720 + t]
            edges = path[:-1] * 2 + path[1:]
            n = np.bincount(edges, minlength=4)
            lr = np.array([41 / 47, 3, 11 / 17, 39 / 33])[edges[719:]]
            back = np.cumprod(lr[::-1])[::-1][:529]
            mix = (back.sum() + 529 - len(back)) / 529
            j = max(0, t - 192)
            d = back[j:] @ np.exp(-(np.arange(j, len(back)) + 192 - t) / 13) / 529
            good, old = verdict(n + model[i], mix, d)
            fail, new = verdict(n + bank[i], mix, d)
            assert good == "pass" and fail != "pass"
            lost[fail] += 1
            diff.append((new - old) / math.log(10))
        result[str(seed)] = {
            "failure_at_matched_tick": lost,
            "log10_profile_ratio_quartiles": np.quantile(diff, [0.25, 0.5, 0.75]).tolist(),
        }
    save("explanation.json", result, verify)
    print(result)


if __name__ == "__main__":
    analyze("--verify" in sys.argv)
