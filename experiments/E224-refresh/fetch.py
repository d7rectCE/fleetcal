"""Prepare the next three real Petrobras 3W 2.0.0 files per class.

From the university workspace, use an isolated Python environment:
uv run --no-project --python 3.12 --with pyarrow --with numpy python -X utf8 code/experiments/E224-refresh/fetch.py tmp/drift-3w-extra
"""

import argparse
import importlib.util
from pathlib import Path

# These are positions 4–6 (one-based) in each class, before inspecting any labels.
COMMIT = "227fce3b88b5374db806ad965d4dabb56fa97d37"
SOURCES = (
    (
        "dataset/0/WELL-00001_20170201160311.parquet",
        385723,
        "cff82e042723862613bf0e45d5bc835b7641d2fd5238c6fd6f9198881a5368de",
    ),
    (
        "dataset/0/WELL-00001_20170201210228.parquet",
        390325,
        "8a48739c1627b67ab33e84b9084d8672729c31b714f3c74b60ac3708445235a4",
    ),
    (
        "dataset/0/WELL-00001_20170202020343.parquet",
        416564,
        "942491b785416ecb69f1da541fa802d88f844f53462b02f948d877dff39c3043",
    ),
    (
        "dataset/1/WELL-00006_20180617190257.parquet",
        821088,
        "6ec75a7bf06a676c8b390dc05553ecdc590a900e8d6719d8d4e786b771b98484",
    ),
    (
        "dataset/2/WELL-00003_20180206171508.parquet",
        253445,
        "4429cd1bb46172d1f4b532c561481e54547acf68e1f3277c9628212fab0dda51",
    ),
    (
        "dataset/2/WELL-00009_20170313150804.parquet",
        238069,
        "0fe0f5d5120c8f34dc0bbd66c757ff1b5dc90d610a2909cd79b581f59d816594",
    ),
    (
        "dataset/2/WELL-00010_20171218180131.parquet",
        208995,
        "94c96755e5001ce5a699a4a0157a46a4c3c4c7029feb7a2cc621bb7283c2dcab",
    ),
    (
        "dataset/3/WELL-00014_20170918010114.parquet",
        1054756,
        "fe92fedc21b829dfa6a91cf6a55ce0771a42ad80c7e2665f62f3080286a98702",
    ),
    (
        "dataset/3/WELL-00014_20170918060135.parquet",
        1012696,
        "064b0d8ef7e762a89a27abbb6078861500e23b03c08f54814fc4d3461567ed42",
    ),
    (
        "dataset/3/WELL-00014_20170918110103.parquet",
        1046538,
        "e980a4c6dac77a11a694c227d8644b451a38425c3fd8df50e77fc79d558ebc4f",
    ),
    (
        "dataset/4/WELL-00001_20170316170000.parquet",
        257811,
        "1a4b4a06a1c2fe1ddaaaf7c7ac587f87e874c8fd6c99cb916abbfcf7a40ecf78",
    ),
    (
        "dataset/4/WELL-00001_20170316190000.parquet",
        255071,
        "428a39b109e3f3b4ff7dc321b2759278db530fd1e614580df5f470ef2202dbd5",
    ),
    (
        "dataset/4/WELL-00001_20170316210000.parquet",
        251442,
        "1e639b23d2d2ae88f89744359e022c5d8731d276dec5cd950937662d5d356612",
    ),
    (
        "dataset/5/WELL-00016_20180426135108.parquet",
        339802,
        "05abb116b065e032a5856021742d4049477d0e60ac6e5785e24358aaae90a51a",
    ),
    (
        "dataset/5/WELL-00016_20180517212322.parquet",
        655655,
        "fb6ea69f93be175030afff435df8e9a45618e79088e371111e4784667ab482e2",
    ),
    (
        "dataset/5/WELL-00020_20140314144539.parquet",
        2647641,
        "6cbeb245b98992b5b87a8fa7b7f5e3b73fc71870642195f8fb5cf34872981ce1",
    ),
    (
        "dataset/6/WELL-00004_20171031171509.parquet",
        110308,
        "94037e0b45b52d33695a1f93f4eda2298ee8a1f8076c5dd7e2b0c6af3b5085a9",
    ),
    (
        "dataset/6/WELL-00004_20171031181500.parquet",
        93401,
        "0ce2320e895a9c26c160d388539566bbc1ebe4a247775ed5dcb3dedc3d361d4f",
    ),
    (
        "dataset/6/WELL-00004_20171031184839.parquet",
        113371,
        "02edb08dfe121700e8d0fd1b8dc317d460162bc844689a1f8bd6a12fd2911813",
    ),
    (
        "dataset/7/WELL-00021_20180611011218.parquet",
        722735,
        "efd18fadf8c7f0b8cde024a6bd38cdcddde44222317e1bd0f9a427f906cbbbd7",
    ),
    (
        "dataset/7/WELL-00021_20190403013307.parquet",
        828682,
        "ffbac17992b7f1d05de4fd4f0e21d868576c576b8aa9c720be375086bd07842c",
    ),
    (
        "dataset/7/WELL-00022_20180802233838.parquet",
        3284484,
        "ee204bd44915a45abbe2cc0e3347e20cdf593cf14f6eed794476d347694fa950",
    ),
    (
        "dataset/8/WELL-00019_20210617032654.parquet",
        2770721,
        "062018e03576e4b47c7e7f9ca4f4945cf8d0d56248d1851c5d10b091ec826656",
    ),
    (
        "dataset/8/WELL-00025_20200629194141.parquet",
        15511544,
        "d95c64a7b6cff6e6a9f0b517a960fa8a2235647692d636a6a98dc709abc915c8",
    ),
    (
        "dataset/8/WELL-00026_20160601130000.parquet",
        5208057,
        "a8be0fc7abb170459453669857e35a5a4f6ef1e79d846e921b7f19db1b937a58",
    ),
    (
        "dataset/9/WELL-00010_20180720234103.parquet",
        303961,
        "178d7830d9433e793e5a796625dee33dbd4858438a1f1a5f982cdc9941fc5228",
    ),
    (
        "dataset/9/WELL-00010_20180723134436.parquet",
        856131,
        "136f550e61f1d92cb09d4c8123a1ce81dc56b0063e0417e2e04af0243fc188a5",
    ),
    (
        "dataset/9/WELL-00014_20160304155906.parquet",
        2044537,
        "f733c1984d2eca4002fd3ef0cadd1e5724de14454ac012de862b15649f90051e",
    ),
)
MISSING_POSITIONS = {1: (5, 6)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args(argv)
    original = Path(__file__).resolve().parents[1] / "E223-transfer" / "wells_fetch.py"
    spec = importlib.util.spec_from_file_location("e224_wells_fetch", original)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load 3W converter: {original}")
    converter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(converter)
    if converter.COMMIT != COMMIT:
        raise ValueError("the E223 3W converter does not use the fixed E224 source commit")
    converter.SOURCES = SOURCES
    converter.main([str(args.root)])
    if MISSING_POSITIONS:
        print(f"Unavailable one-based positions by class: {MISSING_POSITIONS}")


if __name__ == "__main__":
    main()
