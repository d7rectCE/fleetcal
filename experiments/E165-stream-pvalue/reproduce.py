"""One command for smoke checks, independent panels, archive replay and summaries."""

import argparse
import hashlib
import json
import platform
from pathlib import Path

import fx_replay
import numba
import numpy as np
import river
import scipy
from simulate import BLOCK, NAMES, SEEDS, K, sample, scenario, smoke

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8") + b"\n"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, payload):
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f"Different content at {path}, use a clean copy for a new run")
        return
    path.write_bytes(payload)


def raw_file(seed, name, j):
    return RESULTS / f"{seed}-{name}-{j:02}.npy"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=next((x / "data" for x in ROOT.parents if (x / "data" / "AUDUSDrfd_H1_1.csv").is_file()), Path("data")),
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--smoke", action="store_true")
    modes.add_argument("--replay", action="store_true", help="Rebuild report without external data")
    modes.add_argument("--verify", action="store_true", help="Recalculate and check every output")
    args = parser.parse_args()
    numba.set_num_threads(min(8, numba.config.NUMBA_NUM_THREADS))
    status_path = RESULTS / "status.json"
    old = json.loads(status_path.read_bytes()) if status_path.is_file() else None
    if (args.replay or args.verify) and (not old or old["state"] != "complete"):
        raise ValueError("complete results required")
    if args.smoke or not args.replay:
        tests = smoke()
        print("Small run:", tests, flush=True)
        if args.smoke:
            return
    RESULTS.mkdir(exist_ok=True)
    hashes = {}
    files = [ROOT / f"{x}.py" for x in ("stream", "prospective", "simulate", "fx_data", "fx_replay")]
    codes = {p.name: digest(p) for p in files}
    if old and old["code"] != codes:
        raise ValueError("Code changed since last calculation")
    for seed in SEEDS:
        for name in NAMES:
            n, *_ = scenario(name)
            assert n % BLOCK == 0
            for j in range(n // BLOCK):
                path = raw_file(seed, name, j)
                if not args.replay:
                    data = sample(seed, name, j, BLOCK)
                    if path.exists():
                        np.testing.assert_array_equal(np.load(path, allow_pickle=False), data)
                    else:
                        np.save(path, data, allow_pickle=False)
                hashes[path.name] = digest(path)
            print(seed, name, n, flush=True)
    fxfile = RESULTS / "archive.json"
    if not args.replay:
        archive = fx_replay.calculate(args.data)
        save(fxfile, encode(archive))
    hashes[fxfile.name] = digest(fxfile)
    if old:
        assert old["artifacts"] == hashes
    else:
        status = {
            "state": "complete",
            "block_size": BLOCK,
            "k": K,
            "code": codes,
            "versions": {
                "python": platform.python_version(),
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "numba": numba.__version__,
                "river": river.__version__,
            },
            "smoke": tests,
            "artifacts": hashes,
        }
        save(status_path, encode(status))
    print("Verified", len(hashes), "outputs", flush=True)
    from summarize import build

    build(RESULTS, ROOT / "report")


if __name__ == "__main__":
    main()
