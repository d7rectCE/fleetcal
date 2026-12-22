"""Verify or download original measured DAMADICS archives from Warsaw University."""

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "tmp" / "drift-industrial"
SOURCE = "https://iair.mchtr.pw.edu.pl/Damadics"
ARCHIVES = {
    "Lublin_all_data_part1.zip": (
        "163/817",
        23624307,
        "4fea6d279b1077bc51a15a21170144125e9e973214de57b1f8b622e16ba774a3",
    ),
    "Lublin_all_data_part2.zip": (
        "164/821",
        24928725,
        "5e23c3b0e5adcb50541704024846d54f33bc374e1fd36f50b1043a663dfba803",
    ),
    "Lublin_all_data_part3.zip": (
        "165/825",
        21552058,
        "2e961f290e3a7fdd3ebf3e2688af207cd1affef065aae13e3fb68755f7ee9628",
    ),
    "Lublin_all_data_part4.zip": (
        "166/829",
        17295378,
        "d8a61f82c3b66df5f566bc8c78060db678cc886ab94f4059bab5de3b68784cf2",
    ),
    "damadics-lublin-data-description.zip": (
        "161/809",
        1473728,
        "ee6f4083fae635c34bd6e33b068553a401e9e182e50f0914c5956f3073b7625a",
    ),
}


def main(root):
    root.mkdir(parents=True, exist_ok=True)
    verified = {}
    for name, (identifier, size, expected) in ARCHIVES.items():
        target = root / name
        present = target.exists()
        if present:
            data = target.read_bytes()
        else:
            url = f"https://iair.mchtr.pw.edu.pl/content/download/{identifier}/file/{name}"
            with urllib.request.urlopen(url, timeout=90) as response:
                data = response.read(size + 1)
        digest = hashlib.sha256(data).hexdigest()
        if len(data) != size or digest != expected:
            raise ValueError(f"Unexpected size or checksum for {name}")
        if not present:
            with target.open("xb") as file:
                file.write(data)
        verified[name] = digest
    print(json.dumps({"source": SOURCE, "root": str(root), "sha256": verified}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", nargs="?", type=Path, default=ROOT)
    main(cli.parse_args().root)
