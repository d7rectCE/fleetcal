"""Print a compact JSON audit of the bundled examples using only the standard library."""

import json
from pathlib import Path

from fleetcal.annotate_mae import _read
from fleetcal.open_mae import OpenFleet, OpenMAE


def main():
    root = Path(__file__).resolve().parent
    for name in ("zema", "nyiso-01", "nyiso-12"):
        source = root / "examples" / name
        plan = _read((source / "plan.json").read_text("utf8"))
        fleet = "scales" in plan
        model = (OpenFleet if fleet else OpenMAE)(**plan)
        events = (source / "events.jsonl").read_text("utf8").splitlines()
        if len(events) != model.h:
            raise ValueError("incomplete")
        for t, line in enumerate(events, 1):
            row = _read(line)
            if row.pop("position") != t:
                raise ValueError("position")
            result = model.update(**row)
        channels = result if fleet else {"TS1": result}
        print(
            json.dumps(
                {
                    "example": name,
                    "length": len(events),
                    "summary": {
                        key: {k: r[k] for k in ("first_flag", "issued_at", "p_period", "quota")}
                        for key, r in channels.items()
                    },
                }
            )
        )


if __name__ == "__main__":
    main()
