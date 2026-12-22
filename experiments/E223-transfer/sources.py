"""Download verified TCPD, HAS and USP inputs; PRONTO and 3W have separate importers."""

import ast
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from river.datasets import Insects

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "tmp"
CP = ROOT / "drift-cp"
USP = ROOT / "drift-insects"
FILES = {
    CP / "TCPD-v1.0.0.zip": (
        "https://zenodo.org/records/3713242/files/alan-turing-institute/TCPD-v1.0.0.zip?download=1",
        "3e411b6624a111d88cef077f0f7f4df4aa15ee910d2d5d0f63ebbb45960612b8",
    ),
    CP / "TCPD-annotations.json": (
        "https://raw.githubusercontent.com/alan-turing-institute/TCPD/e8f19a3635e3b7f1a8aff59ce7f4d9bea17525c0/annotations.json",
        "532bedc29837086a024cf680213afaa832ecdf3d6b1763ae9ad89181fd85227d",
    ),
    CP / "has2023_master.csv.zip": (
        "https://raw.githubusercontent.com/patrickzib/human_activity_segmentation_challenge/a77bf78d1ff7e7115e64b2214da809660f99d943/datasets/has2023_master.csv.zip",
        "8f65b9a726f747c819e2b906d3d4efe2276dbd5ac11b7ba110a3ecd6aca9639b",
    ),
}
for variant, digest in {
    "abrupt_balanced": "f368a6f4b7f28ce2e9aa0a9e542e1f6924999cae3e8607f0637549798cb7b94a",
    "gradual_balanced": "69128fe3743645e6ac04727603d22a71e6a5d4611b2b4c6b342959d642f48c0b",
    "incremental_abrupt_balanced": "c1cd19d429844349009311fa372ee700d5bf0e21545fb61d0d3fba724123188b",
    "incremental_reoccurring_balanced": "f267c0fb1f4e1d68967e2a694305146425181c19a7d3c282b67b252b98407c7a",
    "incremental_balanced": "0f2a87e7f1bf9a2ede162deff83dec21fa39a3bdd1d3311c93301fea5c088a34",
}.items():
    FILES[USP / f"{variant}.csv"] = (Insects.variant_configs[variant]["url"], digest)


def check(download=False):
    for path, (url, expected) in FILES.items():
        if not path.exists() and download:
            path.parent.mkdir(parents=True, exist_ok=True)
            with urlopen(url, timeout=120) as response:
                raw = response.read()
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError(f"{path.name}: download has changed")
            with path.open("xb") as f:
                f.write(raw)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"{path.name}: unexpected file")


def consensus(votes):
    """Vote at most once per annotator. Suppress overlapping local centers."""
    candidates = []
    for center in sorted({i for group in votes.values() for i in group}):
        distances = [min(abs(q - center) for q in group) for group in votes.values() if group]
        within = [v for v in distances if v <= 5]
        if len(within) >= 3:
            candidates.append((-len(within), sum(within), center))
    selected = []
    for _, _, center in sorted(candidates):
        if all(abs(t - center) > 10 for t in selected):
            selected.append(center)
    return sorted(selected)


def tcpd():
    annotations = json.loads((CP / "TCPD-annotations.json").read_bytes())
    with zipfile.ZipFile(CP / "TCPD-v1.0.0.zip") as archive:
        for member in sorted(archive.namelist()):
            name = Path(member).stem
            if "/datasets/" not in member or not member.endswith(".json") or name.startswith("quality_control_"):
                continue
            data = json.loads(archive.read(member))
            if "series" not in data:
                continue
            votes = annotations[name]
            values = np.array([v["raw"] for v in data["series"]], float).T
            assert len(votes) == 5 and all(0 <= i < len(values) for group in votes.values() for i in group)
            yield name, values, [(i, "consensus") for i in consensus(votes)], {"votes": votes}


def has():
    csv.field_size_limit(32000000)
    with zipfile.ZipFile(CP / "has2023_master.csv.zip") as archive, archive.open("has2023_master.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
            if row["split"] != "private":
                continue
            marks = ast.literal_eval(row["change_points"])
            activities = ast.literal_eval(row["activities"])
            assert len(activities) == len(marks) + 1
            fields = [a + "-" + kind for kind in ("acc", "gyro") for a in "xyz"]
            arrays = [np.fromstring(row[k].strip()[1:-1], dtype=float, sep=",") for k in fields]
            n = max(map(len, arrays))
            if not all(len(a) in (0, n) for a in arrays) or n <= max(marks, default=0):
                raise ValueError(f"Unaligned HAS series {row['ts_id']}")
            values = np.column_stack([a if len(a) else np.full(n, np.nan) for a in arrays])
            yield (
                "has-" + row["ts_id"],
                values,
                [(t, "activity_transition") for t in marks],
                {"fields": fields, "activities": activities, "group": row["group"]},
            )


def insects(anchors):
    for name, points in anchors.items():
        raw = np.loadtxt(USP / f"{name}.csv", delimiter=",")
        assert raw.shape == (Insects.variant_configs[name]["n_samples"], 34)
        yield (
            name,
            raw,
            [(t, name.removesuffix("_balanced")) for t in points],
            {"arranged_order": True, "continuous_only": not points},
        )


if __name__ == "__main__":
    check(download=True)
    print(json.dumps({"input_sha256": {p.name: h for p, (_, h) in FILES.items()}}))
