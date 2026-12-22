"""Fixed 192-sided family, no data-dependent expansion of the grid."""

import math

from local_ceiling import COSTS, LAWS, MARGIN
from plan_level import check


def correction(n):
    return math.sqrt(math.log(192 / 0.05) / (2 * n))


def summarize_seed(z, seed):
    n = len(z)
    check(z.shape == (n, 3, 16, 2), "grid shape")
    radius = correction(n)
    rows = []
    for j, null in enumerate(LAWS):
        for k, c in enumerate(COSTS):
            for col in range(2):
                mean = math.fsum(z[:, j, k, col]) / n
                bound = min(1.0, mean + radius + MARGIN + c / 2000)
                rows.append({"R": null, "c": c, "j": col + 1, "mean": mean, "budget_cost": c / 2000, "upper": bound})
    best = min(rows, key=lambda a: a["upper"])
    by_law = {}
    for null in LAWS:
        by_law[null] = [
            min((r for r in rows if r["R"] == null and r["j"] == j), key=lambda a: a["upper"]) for j in (1, 2)
        ]
    return {"seed": seed, "n": n, "hoeffding": radius, "guard": MARGIN, "best": best, "by_law": by_law, "rows": rows}


def decision(results):
    check(len(results) == 2 and sum(len(r["rows"]) for r in results) == 192, "simultaneous family")
    return "excluded" if all(r["best"]["upper"] < 0.8 for r in results) else "open"
