"""Rebuild only the pinned primary E245 branches through T and E246 eligible sets."""

import gzip
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction as F
from math import prod

from certificate import FIRST, LAST, MAX_TUPLES, curve
from record import CODE, MATH, RIGHTS, guard, pinned, require

E245 = "experiments/E245-mae-factor/"
E246 = "experiments/E246-mae-prefix-limit/"
M245 = "a7efce651805d368e2a9d1e82841f95023c544dd981cc09abcd856382705f601"
M246 = "ceb530479393319135f80ca1eb9b194df5e26d92e2d7fc9fd14053aa7a06cb28"
DAYS = tuple(f"{y}-{m}-15" for y in range(2022, 2026) for m in ("04", "11"))
APRIL = DAYS[::2]
ARMS = ("current", "switched")


@dataclass
class Study:
    pins: dict
    pairs: dict
    gates: dict
    clocks: dict
    witness: dict
    growth: dict

    def curves(self, units):
        paths = {
            day: {arm: {t: curve(p[:t], units) for t in self.gates[day][arm]} for arm, p in arms.items()}
            for day, arms in self.pairs.items()
        }
        targets = {day: {t: paths[day]["switched"][t] for t in entries} for day, entries in self.witness.items()}
        return paths, targets

    def structure(self):
        return {
            day: {
                "growth": self.growth[day],
                "scales_MW": {arm: next((d for _, d in self.pairs[day][arm] if d), None) for arm in ARMS},
                "flags": {a: len(ts) for a, ts in self.gates[day].items()},
                "eligible": list(self.witness.get(day, {})),
            }
            for day in DAYS
        }


def load():
    guard()
    pins = dict(MATH)

    def read(name, digest):
        pins[name] = digest
        return pinned(CODE / name, digest)

    a = json.loads(read(E245 + "results/manifest.json", M245))
    b = json.loads(read(E246 + "results/manifest.json", M246))
    require(b["inputs_relative_to_code"][E245 + "results/manifest.json"] == M245, "E245 manifest")
    o245 = a["outputs_relative_to_experiment"]
    o246 = b["outputs_relative_to_experiment"]
    read(E245 + "results/protocol.md", a["protocol"])
    read(E246 + "results/protocol.md", o246["results/protocol.md"])
    prior = json.loads(read(E246 + "report/summary.json", o246["report/summary.json"]))
    require(
        prior["days"] == list(DAYS)
        and prior["q"] == "1/2000"
        and prior["window"] == [FIRST, LAST]
        and prior["threshold"] == 2000
        and prior["K"] == 100
        and prior["H"] == 720,
        "E246 plan",
    )
    require(prior["totals"]["modes"]["flags"]["U"]["dates"] == list(APRIL), "E246 dates")
    prefixes = iter(map(json.loads, read(E246 + "results/prefixes.jsonl", o246["results/prefixes.jsonl"]).splitlines()))
    journal_index = json.loads(read(E245 + "results/new.json", o245["results/new.json"]))["journals"]
    require(sorted(journal_index) == [d + ".json.gz" for d in DAYS], "primary journals")
    study = Study(pins, {}, {}, {}, {}, {})
    for day, previous in zip(DAYS, prior["episodes"], strict=True):
        guard()
        name = "results/" + day + ".json.gz"
        digest = journal_index[day + ".json.gz"]
        require(digest == o245[name] == b["inputs_relative_to_code"][E245 + name], "journal pin")
        data = json.loads(gzip.decompress(read(E245 + name, digest)))
        require(data["day"] == day == previous["day"] and data["coverage"]["prefix"] == 720, "episode")
        rows = data["rows"][:LAST]
        require(len(rows) == LAST and data["rights"] == RIGHTS, "incomplete episode")
        losses = {k: sum(abs(int(x[k]["mw"]) - int(x["Y"]["mw"])) for x in rows[FIRST - 1 :]) for k in "NBF"}
        growth = losses["F"] > max(losses["N"], losses["B"])
        require(growth == previous["growth"] and losses == previous["sum_mw_window"], "growth condition")
        study.growth[day] = growth
        study.pairs[day] = {}
        study.gates[day] = {}
        anchor = datetime.fromisoformat(rows[FIRST - 1]["start"])
        study.clocks[day] = {}
        last = None
        for t, x in enumerate(rows, 1):
            pub = datetime.fromisoformat(x["Y"]["published"])
            last = pub if last is None else max(last + timedelta(seconds=1), pub)
            require(t == x["tick"] and not x["errors"] and last == datetime.fromisoformat(x["reveal"]), "buffer")
            require(
                datetime.fromisoformat(x["start"]) == anchor + timedelta(minutes=30 * (t - FIRST))
                and pub >= datetime.fromisoformat(x["end"]),
                "clock",
            )
            study.clocks[day][t] = {
                "tick": t,
                "published": x["Y"]["published"],
                "reveal": x["reveal"],
                "publication_hours": str(F((pub - anchor) // timedelta(microseconds=1), 3_600_000_000)),
                "buffered_hours": str(F((last - anchor) // timedelta(microseconds=1), 3_600_000_000)),
            }
        for arm in ARMS:
            pairs = []
            flags = {}
            u = None
            s = v = 0
            log = data["paths"][arm]["events"][:LAST]
            for t, (x, e) in enumerate(zip(rows, log, strict=True), 1):
                k = "F" if t >= FIRST and arm == "switched" else "N"
                aa, bb, y = (int(x[label]["mw"]) for label in (k, "B", "Y"))
                z, g = abs(aa - y) - abs(bb - y), abs(aa - bb)
                pairs.append((z, g))
                u = u or g or None
                s += z
                v += g * g
                require(
                    (e["tick"], int(e["g"]), int(e["Z"]), int(e["sum_Z"]), e["u"])
                    == (t, g, z, s, str(u) if u else None),
                    "raw pair",
                )
                require(F(e["S"]) == F(s, u or 1) and F(e["V"]) == F(v, (u or 1) ** 2), "normalization")
                if e["flags"]:
                    require(set(e["flags"]) <= {"adwin", "ddm", "ph", "cusum", "zmax"}, "foreign flag")
                    flags[t] = e["flags"]
                if arm == "switched" and t >= FIRST:
                    p = next(prefixes)
                    require(
                        (p["day"], p["tick"], p["flags"], p["S"], p["V"], p["full"])
                        == (day, t, e["flags"], s, v, e["crossing"]["full"]),
                        "E246 alignment",
                    )
                    require(
                        p["U"]["status"] != "unresolved" and p["U_possible"] == (p["U"]["status"] == "witness"),
                        "E246 cutoff not decided",
                    )
                    if e["flags"] and p["U_possible"] and growth:
                        study.witness.setdefault(day, {})[t] = F(p["U"]["lambda_per_mw"])
            study.pairs[day][arm] = pairs
            study.gates[day][arm] = flags
        require(study.pairs[day]["current"][: FIRST - 1] == study.pairs[day]["switched"][: FIRST - 1], "prior change")
    require(next(prefixes, None) is None and tuple(study.witness) == APRIL, "unexpected candidate day")
    sizes = tuple(map(len, study.witness.values()))
    require(sizes == (2, 11, 12, 21) and prod(sizes) == MAX_TUPLES, "tuple count")
    return study
