"""E150: archival sensitivity analysis, with entire assets as groups."""

import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E104-care-persistent-loss" / "results" / "releases.npz"
BASE = HERE.parent / "E117-care-joint-path-transfer" / "results"
FIRST = BASE / "first.npz"
REFERENCE = BASE / "summary.json"
ROOT = HERE / "results"
SEED = 20261212150
POLICIES = ("prefix", "recent", "split", "joint")


def grouped(assets, hits, code, draws=20000):
    ids, index, sizes = np.unique(assets, return_inverse=True, return_counts=True)
    assert hits.shape == (len(assets), 2) and len(ids) > 1
    counts = np.zeros((len(ids), 2), dtype=int)
    np.add.at(counts, index, hits)
    total = counts.sum(axis=0)
    n = len(assets)
    v = hits.sum(axis=1)
    assert total.sum() == (v >= 1).sum() + (v == 2).sum()
    other = (total - counts) / (n - sizes[:, None])
    all_other = other.sum(axis=1)
    intervals = []
    for rep in range(2):
        rng = np.random.default_rng([SEED, code, rep])
        take = rng.integers(len(ids), size=(draws, len(ids)))
        ratio = counts.sum(axis=1)[take].sum(axis=1) / sizes[take].sum(axis=1)
        intervals.append(np.quantile(ratio, [0.025, 0.975]).tolist())
    return {
        "days": n,
        "assets": len(ids),
        "false": total.tolist(),
        "by_V": np.bincount(v, minlength=3).tolist(),
        "rate": float(total.sum() / n),
        "any": float((v > 0).mean()),
        "equal_assets": float(np.mean(counts.sum(axis=1) / sizes)),
        "omit_one_range": [float(all_other.min()), float(all_other.max())],
        "omit_one_above": int(((total.sum() - counts.sum(axis=1)) * 20 > n - sizes).sum()),
        "robust_excess": bool(((total.sum() - counts.sum(axis=1)) * 20 > n - sizes).all()),
        "address_ranges": np.stack((other.min(axis=0), other.max(axis=0)), axis=1).tolist(),
        "bootstrap": intervals,
        "groups": [
            {"id": int(i), "n": int(sz), "false": c.tolist(), "remaining": float(z)}
            for i, sz, c, z in zip(ids, sizes, counts, all_other, strict=True)
        ],
    }


def smoke():
    for k in range(3):
        flags = np.zeros((4, 2), dtype=bool)
        flags[0, :k] = True
        a = grouped(np.array([1, 1, 1, 2]), flags, 0, 50)
        assert a["rate"] == k / 4 and a["equal_assets"] == k / 6
        assert a["omit_one_range"] == [0.0, k / 3] and not a["robust_excess"]
        assert a["any"] == 0.25 * bool(k)
    print("Three grouping examples and V decomposition passed")


def compute():
    result = {
        "versions": [platform.python_version(), np.__version__],
        "inputs": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (OLD, FIRST, REFERENCE, HERE / "README.md", HERE / "run.py")
        },
    }
    archive = json.loads(REFERENCE.read_text(encoding="utf-8"))["sites"]
    with np.load(OLD, allow_pickle=False) as meta, np.load(FIRST, allow_pickle=False) as releases:
        for i, site in enumerate("ABC"):
            key = site + "__raw__hourly__"
            np.testing.assert_array_equal(releases[key + "prefix"], meta[key + "prefix__release"])
            # E104 stores the episode label separately from both eligibility masks.
            ok = (
                meta[site + "__normal"].astype(bool)
                & (meta[site + "__calendar_hours"] == 24)
                & (meta[site + "__paired_hours"] >= 18)
            )
            assert np.all(meta[site + "__calendar_hours"][ok] == 24)
            assert np.all(meta[site + "__paired_hours"][ok] >= 18)
            assets = meta[site + "__asset"][ok]
            result[site] = {}
            for rule in POLICIES:
                ref = archive[site]["raw"]["hourly"]["outcomes"][rule]
                flags = releases[key + rule][ok] > 0
                t = grouped(assets, flags, i)
                assert [t["days"], t["assets"], t["false"]] == [ref["normal_days"], ref["normal_assets"], ref["false"]]
                result[site][rule] = t
                print(site, rule, t["days"], t["false"], t["by_V"], t["omit_one_range"])
    return result


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in (["--smoke"], ["--run"], ["--verify"]):
        raise SystemExit("use --smoke, --run or --verify, assertions enabled")
    smoke()
    if sys.argv[1] != "--smoke":
        output = ROOT / "summary.json"
        if sys.argv[1] == "--run":
            ROOT.mkdir(exist_ok=True)
            status_path = ROOT / "status.json"
            if list(ROOT.iterdir()):
                if (
                    list(ROOT.iterdir()) != [status_path]
                    or status_path.read_text(encoding="utf-8") != '{"state":"running"}'
                ):
                    raise FileExistsError("Existing result")
                (ROOT / "first-attempt.json").write_bytes(status_path.read_bytes())
            else:
                status_path.write_text('{"state":"running"}', encoding="utf-8")
            payload = json.dumps(compute(), allow_nan=False, indent=2, sort_keys=True) + "\n"
            output.write_text(payload, encoding="utf-8", newline="\n")
            status = {"state": "complete", "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}
            (ROOT / "status.json").write_text(json.dumps(status) + "\n", encoding="utf-8")
        else:
            assert json.loads((ROOT / "status.json").read_text(encoding="utf-8")) == {
                "state": "complete",
                "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            }
            assert compute() == json.loads(output.read_text(encoding="utf-8"))
            print("Full summary and hashes match")
