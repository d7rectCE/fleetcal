"""Fetch and convert the fixed Petrobras 3W 2.0.0 selection.

Run with uv and isolated dependencies from the university workspace:
uv run --no-project --python 3.12 --with pyarrow --with numpy python -X utf8 code/experiments/E223-transfer/wells_fetch.py tmp/drift-3w
"""

import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
from urllib.request import urlopen

COMMIT = "227fce3b88b5374db806ad965d4dabb56fa97d37"
BASE_URL = f"https://raw.githubusercontent.com/petrobras/3W/{COMMIT}/"
FIELDS = (
    "P-ANULAR",
    "P-JUS-BS",
    "P-JUS-CKGL",
    "P-JUS-CKP",
    "P-MON-CKGL",
    "P-MON-CKP",
    "P-MON-SDV-P",
    "P-PDG",
    "PT-P",
    "P-TPT",
    "QBS",
    "QGL",
    "T-JUS-CKP",
    "T-MON-CKP",
    "T-PDG",
    "T-TPT",
)

# Paths, sizes, and SHA-256 from the first three lexicographic WELL files per class.
SOURCES = (
    (
        "dataset/0/WELL-00001_20170201010207.parquet",
        407562,
        "1df6fd74bc3b943570a70ffa075f53ca5b50d606eadea600acca977fc633146e",
    ),
    (
        "dataset/0/WELL-00001_20170201060114.parquet",
        412140,
        "28a0e2b67505c5e38a4b0e9dd924e38d392fd1285fd286f5052d4c97812e55ab",
    ),
    (
        "dataset/0/WELL-00001_20170201110124.parquet",
        386228,
        "70b50b84cf35de2d1132e57c635c452dc8d3cc2dec42b1c839a62e6a6682647f",
    ),
    (
        "dataset/1/WELL-00001_20140124083303.parquet",
        747726,
        "2a8c7d4cb0557356d272b6d116f11d9896dc98953da3d1f3ab1d15a885155467",
    ),
    (
        "dataset/1/WELL-00002_20140126180030.parquet",
        193801,
        "fc5862ae8a6ee73b7cb4844ede90d481785c8941c846e93694887fc53c7db0b1",
    ),
    (
        "dataset/1/WELL-00006_20170731170930.parquet",
        1219430,
        "48faa507b3bfce52164be8ffd4742d5efaed9f1d9d5306ba0729ab10d2c08527",
    ),
    (
        "dataset/2/WELL-00002_20131104004101.parquet",
        169673,
        "d0ad21a089741bb97c08823eee1e00df2db9915715c8f8c3561dd9ee1e8644e0",
    ),
    (
        "dataset/2/WELL-00003_20141122190000.parquet",
        378454,
        "58658e2330bb9f7fd642d90fcfa43083afde27acc723ccbb9b3c5a6c3cc0408c",
    ),
    (
        "dataset/2/WELL-00003_20170728130240.parquet",
        305309,
        "85cc427ebce6b13ac99162ebeb943fdc9439eb7fa490886c4cf28a9a78363037",
    ),
    (
        "dataset/3/WELL-00001_20170320120025.parquet",
        468294,
        "1ba4c1385ff94b09d5bf9e424bebc77d05b61e99469b4f22a305e6722dc86672",
    ),
    (
        "dataset/3/WELL-00014_20170917140000.parquet",
        821637,
        "7837b391ef83884a4c32637c943ad98d08c3af3c2c65e2f621bcb1dd2fe27677",
    ),
    (
        "dataset/3/WELL-00014_20170917190000.parquet",
        899614,
        "d226987c1d5a9d7f6c9c2ef472b060c975ae2e5487530d825c14cf430c11cd52",
    ),
    (
        "dataset/4/WELL-00001_20170316110203.parquet",
        254192,
        "0ddb6fb89d75048b86ac237db29a19c65b17dba6d000bc75b45f2c8903252b0f",
    ),
    (
        "dataset/4/WELL-00001_20170316130000.parquet",
        261765,
        "c28654cfec1ff5423a933906731e0e52fe3ca7f414cc1d3fa88bb1e720e3b4a6",
    ),
    (
        "dataset/4/WELL-00001_20170316150005.parquet",
        269002,
        "384553559b7f89ca2d4d8d56b28e4a832fbc0541b6bf8ec1723b77fb79eb74a9",
    ),
    (
        "dataset/5/WELL-00015_20170620122925.parquet",
        961750,
        "7339f5640405b9664390cde256574bf6389fd6ff3f640124636c1e082b2ecafb",
    ),
    (
        "dataset/5/WELL-00016_20180405005319.parquet",
        360096,
        "115eda1c2bce454fdbe0c6165f0446aa3cc319c36ebcd68c49cff2643981e01c",
    ),
    (
        "dataset/5/WELL-00016_20180426131710.parquet",
        266362,
        "dc1366b1d1b7b9f9c403ad173a48b9a4685b8bed50a4f3e7cb3bd115ca654dc6",
    ),
    (
        "dataset/6/WELL-00002_20140212160333.parquet",
        239442,
        "61e5b364a5f0e1b865c60143d21d4b2ae74029e704a83577e75d88d711f5ccbc",
    ),
    (
        "dataset/6/WELL-00002_20140301141700.parquet",
        149359,
        "7e73f2233c048fb878d6758a9a2b33ea309eb7c5dc1f30065f7c3cdef583b11f",
    ),
    (
        "dataset/6/WELL-00002_20140325160304.parquet",
        154810,
        "a29d75d4384fef3c4faf42d9b813d4308156a64f18003af3a47871f8635f4310",
    ),
    (
        "dataset/7/WELL-00001_20170226130146.parquet",
        1214225,
        "0ad0b0696d627c4c21ff95414b5da3524b478a28312cd82280d792f62a5ace92",
    ),
    (
        "dataset/7/WELL-00006_20180618103000.parquet",
        2225463,
        "79a799357b75c0cee2b716e2771a6393be5054afc9771b6813b36314c4a5c1a3",
    ),
    (
        "dataset/7/WELL-00006_20180620152903.parquet",
        2119448,
        "204f6a798ede12f76d8e935969530d9f3ee5d9d6f2a7aee8952a0a614f9928a7",
    ),
    (
        "dataset/8/WELL-00019_20120601165020.parquet",
        5767996,
        "b3777daded47b80dd525b1650aa9dbe19adb9ef8842cc47fee9d529a1d426e91",
    ),
    (
        "dataset/8/WELL-00019_20141117190526.parquet",
        4357694,
        "6f2b8d2c4c5820c950ef77f7a8a9e0b177d643c53ef3721a079de601c97ef8b1",
    ),
    (
        "dataset/8/WELL-00019_20150614025713.parquet",
        4029250,
        "907fa7186d34e8f0ec8e320636414453e1cb30d20ab208afb6de7d835e77e34a",
    ),
    (
        "dataset/9/WELL-00010_20180517000402.parquet",
        744949,
        "626e71de388bff7b124059a39a259894afec15e69efee9503ad39f904969f53b",
    ),
    (
        "dataset/9/WELL-00010_20180715083053.parquet",
        214677,
        "2fc27957c25f5844cf123a1e5c8d580a211d5eefbfd3e816c326d6466231f3c8",
    ),
    (
        "dataset/9/WELL-00010_20180717234051.parquet",
        224432,
        "6bb77386fb11a9cb63766dc7f243a241b6337352bb2222b1583b80df3b73c267",
    ),
)


def _read_source(root, relative, size, expected):
    source = root / relative
    content = source.read_bytes() if source.exists() else None
    if content is None or len(content) != size or hashlib.sha256(content).hexdigest() != expected:
        with urlopen(BASE_URL + relative, timeout=30) as response:
            content = response.read(size + 1)
        if len(content) != size or hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"source hash or length mismatch: {relative}")
        source.parent.mkdir(parents=True, exist_ok=True)
        temporary = source.with_suffix(".parquet.tmp")
        temporary.write_bytes(content)
        os.replace(temporary, source)
    return content


def _convert(root, relative, size, sha256):
    import numpy as np
    import pyarrow as pa
    from pyarrow import parquet

    content = _read_source(root, relative, size, sha256)
    table = parquet.read_table(pa.BufferReader(content), columns=[*FIELDS, "class"])
    values = np.column_stack([table[field].to_numpy().astype(np.float64, copy=False) for field in FIELDS])
    labels = table["class"].to_pylist()
    runs = []
    start = 0
    for label, sequence in itertools.groupby(labels):
        stop = start + sum(1 for _ in sequence)
        runs.append([start, stop, label])
        start = stop
    category = int(Path(relative).parent.name)
    name = f"3w-{category}-{Path(relative).stem}"
    meta = {
        "name": name,
        "file_class": category,
        "fields": FIELDS,
        "source_url": BASE_URL + relative,
        "source_sha256": sha256,
        "label_runs": runs,
        "first_labeled_index": next((index for index, _, label in runs if label is not None), None),
        "initial_class": labels[0],
        "initial_label_policy": "Only changes between adjacent labeled classes are marks. Null is unlabeled.",
    }
    target = root / "converted" / f"{name}.npz"
    temporary = target.with_suffix(".tmp")
    with temporary.open("wb") as stream:
        np.savez_compressed(stream, values=values, metadata=json.dumps(meta))
    os.replace(temporary, target)
    return {"file": target.name, "name": name, "rows": len(labels), "source_sha256": sha256}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args(argv)
    root = args.root
    converted = root / "converted"
    converted.mkdir(parents=True, exist_ok=True)
    index = [_convert(root, relative, size, sha256) for relative, size, sha256 in SOURCES]
    target = converted / "index.json"
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, target)
    print(f"Converted {len(index)} fixed 3W files into {converted}")


if __name__ == "__main__":
    main()
