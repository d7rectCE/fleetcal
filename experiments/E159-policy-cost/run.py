"""Intervention under repeated monitoring, with interval propagation and explicit recovery."""

import itertools
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks
import score_paths as sp

SOURCE = HERE.parent / "E157-detection-boundary" / "results"
SUMMARY = SOURCE / "summary.json"
CONFIGS = list(itertools.product(range(3), range(2)))
FILES = {(law, c): SOURCE / f"l{law}-c{c}-h720-r1-000.npz" for law, c in CONFIGS}
SCORES = ("day", "close", "ph", "capmulti", "signed", "joint")
POLICIES = ("never", "cal1", "cal3", "cal6", *SCORES, "hybrid")
COLS = [sp.NAMES.index(n) for n in SCORES]
K = (10, 100)
T = 24
N = 100000
B = 5000
TAIL = 0.05 / 432
PROFILES = ("bias", "scale")
PRICES = list(itertools.product((180, 720, 1440), (1, 10, 30, 100, 300)))


def key(law, c, b):
    return f"l{law}-c{c}-{b:02d}.npz"


def jobs():
    return [(key(law, c, b), (law, c, b)) for law, c in CONFIGS for b in range(N // B)]


@lru_cache(maxsize=1)
def source():
    out = json.loads(SUMMARY.read_bytes())
    assert out["audit"] == 4000000
    data = {
        (sp.LAWS.index(a["law"]), a["cohort"], a["K"], a["score"]): a
        for a in out["rows"]
        if (a["H"], a["m"], a["alpha"], a["rule"]) == (720, 999999, 0.05, "wilks")
    }
    assert len(data) == 72
    return data


@lru_cache(maxsize=6)
def params(law, c):
    par = sp.setup(lambda i: np.random.default_rng([20261212157, law, c, 720, 0, i]), law)
    with np.load(FILES[law, c]) as f:
        np.testing.assert_array_equal(par, f["par"])
    cuts = np.array([[float(source()[law, c, k, s]["cut"]) for s in SCORES] for k in K])
    assert np.isfinite(cuts).all()
    return par, cuts


def compute(law, c, b, smoke=False):
    par, cuts = params(law, c)
    rng = np.random.default_rng([20261212159, law, c, b] + ([99] if smoke else []))
    n = 20 if smoke else B
    y = np.zeros((n, 2, 2, 6), np.int16)
    for i in range(0, n, 200):
        x = sp.paths(rng, law, min(200, n - i), 1, 720)[:, 0]
        for j, paths in enumerate((x + 1, x * 1.5)):
            scores = sp.daily(paths, law, par)[:, :, COLS]
            first = sp.firsts(scores, cuts)
            if smoke:
                for r in range(2):
                    yes = scores > cuts[r]
                    manual = np.where(yes.any(1), 24 * (1 + np.argmax(yes, axis=1)), 0)
                    np.testing.assert_array_equal(first[:, r], manual)
            y[i : i + len(x), j] = first
    return {"first": y}


def complement(a):
    return 1 - a[[0, 2, 1]]


def forward(policy, p, b, f, w):
    # Triples are [plug-in, lower, upper]. Only nonnegative quantities are multiplied.
    z, g, V, I, D, L, Ntrain, starts, ends = np.zeros((9, 3))
    days = np.ones(3)
    for t in range(1, T + 1):
        schedule = (policy.startswith("cal") and t % int(policy[3:]) == 0) or (policy == "hybrid" and t % 6 == 0)
        fp, wp = (days, days) if schedule else (f, w)
        starts += p * complement(z)
        x = p + (1 - p) * z
        a = g + x
        idle = complement(x) * fp
        I += idle
        if not schedule:
            V += idle
        Ntrain += idle + x * wp
        ends += x * b * wp
        L += 30 * x
        D += 30 * a * b * wp
        z = x * complement(b * wp)
        g = a * complement(b * wp)
    value = {"V": V, "idle": I, "D": D, "L": L, "M": z, "N": Ntrain, "onsets": starts, "success": ends}
    assert abs(L[0] - D[0] - 30 * g[0]) < 1.0e-8 and abs(starts[0] - ends[0] - z[0]) < 1.0e-8
    for v in value.values():
        assert 0 <= v[1] <= v[0] <= v[2]
    return value


def cost(v, cm, ct):
    return 5 * v["V"] + v["D"] + cm * v["M"] + ct * v["N"]


def frontier(values, price, include_schedule=False):
    pts = np.array([[v["idle" if include_schedule else "V"][0], v["L"][0], cost(v, *price)[0]] for v in values])
    dominated = ((pts[:, None] <= pts[None]).all(2) & (pts[:, None] < pts[None]).any(2)).any(0)
    return [s for s, d in zip(POLICIES, dominated, strict=True) if not d]


def operating(law, c, k, profile, first):
    out = {}
    for s, score in enumerate(SCORES):
        count = source()[law, c, k, score]["false"]
        f = np.array([count / 4.0e6, *blocks.cp(count, 4000000, TAIL)])
        d = first[:, profile, K.index(k), s]
        hits = int(np.sum(d > 0))
        w = np.array([hits / N, *blocks.cp(hits, N, TAIL)])
        out[score] = {
            "f": f,
            "w": w,
            "hits": hits,
            "false": count,
            "day": float(np.median(d[d > 0]) / 24) if hits else None,
        }
    return out


def scenario(ops, p, b):
    values = []
    for policy in POLICIES:
        op = ops.get("joint" if policy == "hybrid" else policy, {"f": np.zeros(3), "w": np.zeros(3)})
        values.append(forward(policy, p, b, op["f"], op["w"]))
    records = {}
    for policy, v in zip(POLICIES, values, strict=True):
        base = cost(v, 720, 30)
        zero = cost(values[0], 720, 0)[0]
        price = float((zero - cost(v, 720, 0)[0]) / v["N"][0]) if v["N"][0] else None
        records[policy] = {k: u.tolist() for k, u in v.items()}
        records[policy].update(base=base.tolist(), breakeven=price, share=v["success"][0] / v["onsets"][0])
    fronts = [
        {"cm": cm, "ct": ct, "alert": frontier(values, (cm, ct)), "idle": frontier(values, (cm, ct), True)}
        for cm, ct in PRICES
    ]
    return records, fronts


def summarize(fetch):
    out = {"primary": [], "cases": [], "rates": []}
    for law, c in CONFIGS:
        first = np.concatenate([fetch(key(law, c, b))["first"] for b in range(N // B)])
        assert first.shape == (N, 2, 2, 6)
        for k, r in itertools.product(K, range(2)):
            ops = operating(law, c, k, r, first)
            header = {"law": sp.LAWS[law], "cohort": c, "K": k, "profile": PROFILES[r]}
            for score, v in ops.items():
                out["rates"].append(
                    {
                        **header,
                        "score": score,
                        **{u: (a.tolist() if isinstance(a, np.ndarray) else a) for u, a in v.items()},
                    }
                )
            for p, b in itertools.product((0.01, 0.1), (1.0, 0.6)):
                data, fronts = scenario(ops, p, b)
                out["cases"].append({**header, "p": p, "b": b, "policies": data, "fronts": fronts})
                if (law, k, r, p, b) == (1, 100, 0, 0.01, 1.0):
                    z = data["joint"]["base"]
                    others = [data[u]["base"] for u in ("never", "cal3")]
                    limit = k * ops["joint"]["f"]
                    passed = all(z[2] < v[1] for v in others) and limit[2] <= 0.05
                    failed = any(z[1] > v[2] for v in others) or limit[1] > 0.05
                    out["primary"].append(
                        {
                            "c": c,
                            "cost": z,
                            "others": others,
                            "upper_fleet": limit[2],
                            "verdict": "pass" if passed else "reject" if failed else "open",
                        }
                    )
    tags = [q["verdict"] for q in out["primary"]]
    assert len(out["cases"]) == 96 and len(tags) == 2
    out["verdict"] = "reject" if "reject" in tags else "pass" if tags == ["pass"] * 2 else "open"
    return out


def independent(p, b, f, w, schedule):
    # Explicit distribution of age, independent of the two-moment implementation.
    x = np.zeros(T + 1)
    x[0] = 1.0
    v = np.zeros(8)
    for t in range(1, T + 1):
        v[6] += p * x[0]
        x[1:] = x[:-1]
        x[1] *= p
        x[0] *= 1 - p
        fixed = schedule > 0 and t % schedule == 0
        fp, wp = (1.0, 1.0) if fixed else (f, w)
        a = np.arange(1, T + 1) @ x[1:]
        n = x[1:].sum()
        v[0] += 0 if fixed else x[0] * fp
        v[1] += x[0] * fp
        v[2] += a * 30 * wp * b
        v[3] += n * 30
        v[4] = n * (1 - wp * b)
        v[5] += x[0] * fp + n * wp
        v[7] += n * wp * b
        x[0] += n * wp * b
        x[1:] *= 1 - wp * b
        assert abs(x.sum() - 1) < 1.0e-10
    return v


def smoke():
    assert len(jobs()) == 120
    for p, b, f, w in (
        (0.0, 0.0, 0.0, 0.0),
        (1.0, 1.0, 0.0, 0.0),
        (1.0, 1.0, 1.0, 1.0),
        (1.0, 0.0, 1.0, 1.0),
        (0.1, 0.6, 0.003, 0.55),
    ):
        for policy, period in [("joint", 0), ("hybrid", 6), ("cal3", 3)]:
            if policy == "cal3":
                fp = wp = 0.0
            else:
                fp, wp = f, w
            v = forward(policy, p, b, np.full(3, fp), np.full(3, wp))
            np.testing.assert_allclose([u[0] for u in v.values()], independent(p, b, fp, wp, period), atol=1.0e-10)
    for law in range(3):
        compute(law, 0, 0, True)


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, (sp.HERE, SUMMARY, *FILES.values()), workers=7, group=14)
