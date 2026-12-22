"""Check frozen outputs, recalculate summaries from park counts and first-event times."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE / "results"


def verify():
    info = json.loads((ROOT / "status.json").read_text("utf8"))
    assert info["state"] == "complete"
    for key, base in [("source", HERE), ("artifacts", ROOT)]:
        for name, val in info[key].items():
            raw = (base / name).read_bytes()
            if name == "README.md":
                raw = raw.split(b"\n<!-- outcome -->")[0]
            assert hashlib.sha256(raw).hexdigest() == val, name
    null = pd.read_csv(ROOT / "null.csv")
    power = pd.read_csv(ROOT / "power.csv")
    econ = pd.read_csv(ROOT / "econ_input.csv")
    assert (len(null), len(power), len(econ)) == (144, 1728, 480)
    for seed in info["seeds"]:
        for mode in range(3):
            z = np.load(ROOT / f"null-{seed}-{mode}.npz")
            counts = z["by_type"]
            names = z["methods"].tolist()
            rho = 0.5 * int(mode > 0)
            stress = int(mode == 2)
            nrows = null[(null.seed == seed) & (null.rho == rho) & (null.stress == stress)]
            if mode < 2:
                data = np.load(ROOT / f"changes-{seed}-{mode}.npz")
                times = data["times"]
                assert times.shape == (1000, 100, 7, 2, 12)
                assert np.all((0 <= times) & (times <= 720))
                pre = power[(power.seed == seed) & (power.rho == rho)]
            for i, k in enumerate([10, 100]):
                n = nrows[nrows.k == k].set_index("method").loc[names]
                v = counts[:, i].sum(1)
                np.testing.assert_allclose(v.mean(0), n.ev)
                np.testing.assert_allclose((v >= 3).mean(0), n.p3)
                np.testing.assert_array_equal(v[:, 4], v[:, 5])
                assert (v[:, 1] <= v[:, 0]).all()
                if mode == 2:
                    continue
                for sc, name in enumerate(data["cases"][1:], 1):
                    t = times[:, :k, sc, i]
                    s = 145 if name == "early" else 361
                    assert np.all((t[:, :, 1] == 0) | ((t[:, :, 0] > 0) & (t[:, :, 1] >= t[:, :, 0])))
                    np.testing.assert_array_equal(t[:, :, 4] > 0, t[:, :, 5] > 0)
                    for group in ("one", "ten_pct", "all"):
                        if group == "one":
                            ids = np.arange(1000)[:, None] % 2 == np.arange(k)
                        else:
                            ids = np.tile(np.arange(k) < (k if group == "all" else k // 10), (1000, 1))
                        p = (
                            pre[(pre.k == k) & (pre.scenario == name) & (pre.group == group)]
                            .set_index("method")
                            .loc[names]
                        )
                        a = t[ids]
                        false = ((times[:, :k, 0, i] > 0) & (~ids[:, :, None])).sum(1)
                        np.testing.assert_allclose(false.mean(0), p.ev)
                        np.testing.assert_allclose((false >= 3).mean(0), p.p3)
                        np.testing.assert_allclose((a >= s).mean(0), p.hit)
                        np.testing.assert_allclose(((a >= s) & (a <= s + 191)).mean(0), p.timely)
                        np.testing.assert_allclose(((a < s) & (a != 0)).mean(0), p.early)
                        np.testing.assert_allclose(p.timely + p.early + p.miss + p.late, 1)
                        if group == "all" and s == 361:
                            r = (
                                econ[(econ.seed == seed) & (econ.k == k) & (econ.rho == rho) & (econ.scenario == name)]
                                .set_index("method")
                                .loc[names]
                            )
                            np.testing.assert_allclose((a != 0).mean(0), r.a1)
                            np.testing.assert_allclose((a >= s).mean(0), r.h)
                            np.testing.assert_allclose(((720 - a) * (a >= s)).mean(0), r.d)
                            np.testing.assert_allclose(n.ev / k, r.a0)
    f = pd.read_csv(ROOT / "field_paths.csv")
    assert len(f) == 1920
    assert (f.loc[f.method == "strict", "issued_at"] == 0).all()
    for r in pd.read_csv(ROOT / "field.csv").itertuples():
        m = f[(f.site == r.site) & (f.scenario == r.scenario) & (f.method == r.method)]
        assert len(m) == 60 and (m.issued_at > 0).sum() == r.reviews
        assert ((m.baseline_at == 0) & m.issued_at.between(361, 552) & (m.target == 1)).sum() == r.new192
    df = pd.read_csv(ROOT / "economics.csv")
    assert len(df) == 480 * 192
    cols = ["seed", "k", "rho", "scenario", "method", "pi", "eta", "u", "policy"]
    idx = df[df.against == "all"].set_index(cols)
    for c in [0.01, 1.0, 10.0, 100.0]:
        z = df[df.against.isin(["every_168", "every_360", "every_720", "none"])].copy()
        z["value"] = z.base_intercept + c * z.base_retrains
        diff = z.groupby(cols).value.min() - (idx.intercept + c * idx.retrains)
        strict = ((idx.lo < c) & (idx.hi > c) & (idx.strict == 1)).reindex(diff.index)
        assert (strict[diff.abs() > 1e-8] == (diff[diff.abs() > 1e-8] > 0)).all()
    print(
        "OK: source and result hashes; 144 null, 1728 alternative, 480 price inputs, 92160 price contrasts, 1920 field rows"
    )


if __name__ == "__main__":
    verify()
