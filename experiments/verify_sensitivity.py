"""Check the frozen E203-E209 cycle locally. No network, input archives or scientific imports."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
MANIFESTS = {
    "E203-weak-limit": "b27123ebc1d1be64b16d4f8c457b6578562930cf097ac3b37185d75ea476cdae",
    "E204-planned-risk": "9ffb524bd727df354ddeea6277ddf537b13ee7511cb61f461f491623ccca5977",
    "E205-greece-transfer": "47da07bed3621af98d526e1750e21503cce81a1154818508156c3d4a12d56b1d",
    "E206-paired-control": "471aeec331414c011bffefcf4473beb09f0258d8a5546896822d56a16cbbdc76",
    "E207-siemens-paired": "b8b8d487f0c1fa0e68f2ed33f9f733fb289d3d2c1794e0a78c271207e56df9b8",
    "E208-paired-replication": "6b0c72050322f9067273605f947a5b6febcb16a4741443e4865f24d0ee6e3b5f",
    "E209-paired-exact": "cec78c573dacd3408052e8dab3e34403c40129871baa1049ace8b17f515bc38f",
}


def check(path: Path, expected: str, *, normalize=False, protocol=None) -> None:
    data = path.read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    if protocol == "E207":
        marker = b"<!-- end-protocol -->\n"
        pre, found, _ = data.partition(marker)
        if not found:
            raise ValueError(f"{path} lacks the end-of-protocol marker")
        data = pre + found
    elif protocol:
        marker = "\n## Итог" if protocol in ("E203", "E205") else "\n## Итог ·"
        data = data.split(marker.encode(), 1)[0].rstrip()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")


def verify(folder: Path, expected: str) -> tuple[int, int]:
    manifest = folder / "results/status.json"
    check(manifest, expected)
    doc = json.loads(manifest.read_bytes())
    if doc.get("state", doc.get("status")) != "complete":
        raise ValueError(f"Incomplete run: {folder.name}")
    exp = folder.name[:4]
    outputs = next(doc[key] for key in ("outputs_sha256", "outputs", "artifacts") if key in doc)
    for name, digest in outputs.items():
        check(folder / name, digest, normalize=exp in ("E204", "E206") and name.endswith(".md"))
    inputs = dict(next(doc[key] for key in ("inputs_sha256", "inputs", "source_sha256") if key in doc))
    if "protocol_sha256" in doc:
        inputs["protocol"] = doc["protocol_sha256"]
    for name, digest in inputs.items():
        if name == "protocol" or name.startswith("README.md ("):
            path = folder / "README.md"
        elif "/" in name:
            path = CODE / name
        elif name in ("risk.py", "paired.py"):
            path = CODE / "fleetcal" / name
        else:
            path = folder / name
        part = exp if path == folder / "README.md" else None
        lf = exp in ("E204", "E206", "E208") or (part and exp in ("E203", "E205"))
        check(path, digest, normalize=lf, protocol=part)
    return len(inputs), len(outputs)


if __name__ == "__main__":
    for directory, sha in MANIFESTS.items():
        i, o = verify(HERE / directory, sha)
        print(f"{directory}: complete, verified manifest + {i} inputs + {o} outputs")
    print("Local integrity only. See each README for recomputation and original archive checks.")
