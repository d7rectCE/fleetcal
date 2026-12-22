"""Fetch only published River CSVs. Record first local hashes, never replace inputs."""

import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

from river.datasets import Insects

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "tmp" / "drift-insects"
STREAMS = json.loads((HERE / "protocol.json").read_bytes())["new_streams"]
PIN = DATA / "E229G-sources.json"


def download(name):
    cfg = Insects.variant_configs[name]
    path = DATA / cfg["filename"]
    if not path.exists():
        with urlopen(cfg["url"], timeout=90) as server:
            data = server.read(cfg["size"] + 1)
        if len(data) != cfg["size"]:
            raise ValueError(f"{name}: wrong byte count")
        with path.open("xb") as file:
            file.write(data)
    if path.stat().st_size != cfg["size"]:
        raise ValueError(f"{name}: wrong local size")
    return {
        "source": cfg["url"],
        "bytes": path.stat().st_size,
        "rows": cfg["n_samples"],
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    records = {name: download(name) for name in STREAMS}
    if not PIN.exists():
        with PIN.open("x", encoding="utf-8") as file:
            json.dump(records, file, indent=2)
    if records != json.loads(PIN.read_bytes()):
        raise ValueError("input drift")
    print(json.dumps(records))
