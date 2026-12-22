"""Cross-check all archived packed references against the public preflight."""

import json
import os

import pandas as pd
from run import OUT, old

from fleetcal.audit_small import check_plan


def main():
    os.environ["UV_OFFLINE"] = "1"
    if not old.src.FILE.exists():
        raise FileNotFoundError(old.src.FILE)
    errors, _ = old.src.data()
    groups = json.loads((OUT / "audit.json").read_bytes())["plans"]["joint"]["groups"]
    data = json.loads((OUT / "packed.json").read_bytes())
    count = 0
    worst = 0.0
    for cut in data["by_cut"]:
        rows = [t for t in data["tests"] if t["cut"] == cut]
        histories = {
            t["address"]: errors[t["address"]]
            .loc[lambda b, limit=cut: b.index < pd.Timestamp(limit)]
            .tail(720)
            .tolist()
            for t in rows
        }
        result = check_plan({"groups": groups, "histories": histories}, 12)
        assert set(result["warnings"]) == {t["address"] for t in rows if t["reject"]}
        worst = max(worst, max(abs(result["log_e"][t["address"]] - t["log_e"]) for t in rows))
        count += len(rows)
    assert count == 1200 and worst < 1e-8
    print(json.dumps({"rows": count, "max_error": worst, "warnings": data["rejected"]}))


if __name__ == "__main__":
    main()
