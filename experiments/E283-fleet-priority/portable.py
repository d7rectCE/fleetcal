"""Read a saved queue, reveal labels separately, or replay the E275 bench example."""

import argparse
import json
import sys
import zipfile

from demo import view

from fleetcal.annotate_mae import _read
from fleetcal.open_mae import OpenMAE


def zema(bundle):
    monitor = OpenMAE(**_read(bundle.read("zema/plan.json").decode()))
    timeline = []
    for t, line in enumerate(bundle.read("zema/facts.jsonl").decode().splitlines(), 1):
        row = _read(line)
        if row.pop("position") != t:
            raise ValueError("non-sequential input")
        r = monitor.update(**row)
        if r["alert"] or r["closed"] or t == 1:
            timeline.append(
                {
                    k: r[k]
                    for k in [
                        "position",
                        "flag",
                        "coverage",
                        "status",
                        "first_flag",
                        "issued_at",
                        "alert",
                        "p_period",
                        "quota",
                    ]
                }
            )
    return {
        "source": "E275 / ZeMA TS1",
        "input": "archived absolute errors and CUSUM flags",
        "test": "OpenMAE, tolerance 1 degree Celsius",
        "timeline": timeline,
    }


def overview(bundle):
    results = json.loads(bundle.read("results/summary.json"))
    out = {"scope": "Archive replay only. One review per nonempty queue. Ties averaged.", "H283": results["verdict"]}
    for name, x in [*results["years"].items(), ("wind_total", results["wind"]), *results["hvac"].items()]:
        out[name] = {"reviews": x["used"], "hits": {m: r["hits"] for m, r in x["rules"].items()}}
    out["E275"] = results["e275"]["zema"]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("block", nargs="?", default="summary", help="summary, zema, or YYYY-MM-DD e.g. 2024-01-31")
    parser.add_argument("--archive", choices=("wind", "28101", "28102"), default="wind")
    parser.add_argument("--reveal", action="store_true", help="include event IDs for a dated queue")
    a = parser.parse_args()
    with zipfile.ZipFile(sys.argv[0]) as z:
        if a.block in ("summary", "zema"):
            if a.reveal or a.archive != "wind":
                parser.error("queue options require a block date")
            result = overview(z) if a.block == "summary" else zema(z)
        else:
            try:
                result = view(a.block, a.archive, a.reveal, zipfile.Path(z, "results/"))
            except ValueError as e:
                parser.error(str(e))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
