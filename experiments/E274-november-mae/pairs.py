"""Post-hoc cross-tabulation of the saved E148 native flags versus E274."""

import json
from pathlib import Path

import numpy as np


def compare(file):
    with np.load(file) as arrays:
        query = arrays["alt_query_mae"]
        raw = query > arrays["alt_upper"][:, None]
        accepted = raw & (query.cumsum(axis=1) > 30 * arrays["alt_bank_mae_mean_max"][:, None])
    was = raw.any(axis=1) & (raw.argmax(axis=1) >= 15)
    now = accepted.any(axis=1) & (accepted.argmax(axis=1) >= 15)
    return {
        "retained": int((was & now).sum()),
        "lost": int((was & ~now).sum()),
        "recovered": int((~was & now).sum()),
        "first_flag": int((now & (raw.argmax(axis=1) == accepted.argmax(axis=1))).sum()),
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    original = json.loads((root / "results/summary.json").read_text("utf8"))["model"]
    tables = [compare(root.parent / "E148-h720-native-score" / f"results/cohort-{j}.npz") for j in [0, 1]]
    total = {k: sum(t[k] for t in tables) for k in tables[0]}
    assert total["retained"] + total["lost"] == original["native"]["hits"]
    assert total["retained"] + total["recovered"] == original["flag_0"]["hits"]
    print(json.dumps({"cohorts": tables, "total": total}, indent=2))
