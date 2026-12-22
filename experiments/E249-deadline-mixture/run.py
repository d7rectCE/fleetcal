"""One command. Frozen U and A studies, bounded stopping-time importance sampling."""

import argparse
import hashlib
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from checks import tiny
from core import HERE, NAMES, NULL, PRICE, A, compute
from scipy.stats import beta

DIR = HERE / "results"
TAIL = 0.05 / 128
EPS = 1e-8
CAP = 1.005 * (1 + 1 / 600) ** 720 / 90
METHODS = ["standalone", "OR"] + [f"{name}_{k}" for k in (1, 100) for name in NAMES]


def save(path, data):
    if path.parent == DIR and path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != data:
            raise ValueError(f"Reproduction mismatch for {path.name}")
        return
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def analytic():
    pi = np.array([0.85, 0.15])

    def moment(v):
        return float(pi @ np.linalg.matrix_power(v.reshape(2, 2), 719) @ np.ones(2))

    affinity = moment(np.sqrt(A * np.array([0.925, 0.075, 0.32, 0.68])))
    c = math.comb(97, 2)
    fail = c * math.sqrt(c * 2000) * affinity**95
    m = moment(A**2 / NULL[2])
    return {
        "affinity": affinity,
        "subsets": c,
        "gate_threshold": c * 2000,
        "gate_loss": fail + EPS,
        "second_moment": m,
        "B_inclusion_lower": max(0.0, 1 - math.sqrt(0.00005 * m) - EPS),
        "cap": CAP,
    }


def ci(hits):
    x, n = int(hits.sum()), len(hits)
    return {
        "count": x,
        "rate": x / n,
        "lo": max(0.0, float(beta.ppf(TAIL, x, n - x + 1)) - EPS) if x else 0.0,
        "hi": min(1.0, float(beta.isf(TAIL, x + 1, n - x)) + EPS) if x < n else 1.0,
    }


def eb(v, cap):
    assert np.min(v) >= 0 and np.max(v) <= cap
    mean = float(v.mean())
    sd = float(v.std(ddof=1))
    n = len(v)
    l = math.log(2 / TAIL)
    r = math.sqrt(2 * l / n) * sd + 7 * cap * l / (3 * (n - 1)) + EPS
    lo = max(0.0, mean - r)
    hi = mean + r
    return {
        "mean": mean,
        "sd": sd,
        "cap": cap,
        "lo": lo,
        "hi": hi,
        "EV": 100 * mean,
        "EV_upper": 100 * hi,
        "independent_all_null_FDR": 1 - (1 - mean) ** 100,
        "independent_all_null_FDR_upper": 1 - (1 - hi) ** 100,
    }


def study(seed, law, n, pilot=False):
    s, t, y, z, info = compute(seed, law, n, pilot)
    if law != 3:
        return {"info": info, "direct": {key: ci(t[:, i] > 0) for i, key in enumerate(METHODS)}}
    power = {}
    for i, key in enumerate(METHODS):
        u = t[:, i]
        early = int(((u > 0) & (u < s)).sum())
        late = int((u >= s + 192).sum())
        miss = int((u == 0).sum())
        timely = ci((u >= s) & (u < s + 192))
        assert early + late + miss + timely["count"] == n
        power[key] = dict(**timely, early=early, late=late, none=miss)
    costs = {}
    for i, key in enumerate(METHODS[:2]):
        costs[key] = {
            "A": eb(y[:, i, 0], 1 / 90),
            "box": eb(y[:, i, 1], CAP),
            "posterior_power": float(y[:, i, 2].mean()),
        }
    radius = math.sqrt(math.log(1 / TAIL) / (2 * n)) + EPS
    upper = {}
    for k in (1, 100):
        for j, name in enumerate(NAMES):
            vals = [
                {
                    "c": c,
                    "Z1": float(z[:, j, l].mean()),
                    "hi": min(1.0, float(z[:, j, l].mean()) + c * 0.05 / k + radius),
                }
                for l, c in enumerate(PRICE)
                if (k == 1) == (c < 2)
            ]
            upper[f"{name}_{k}"] = {"values": vals, "hi": min(v["hi"] for v in vals)}
    return {"info": info, "power": power, "costs": costs, "upper": upper, "radius": radius}


def summarize():
    read = lambda p: json.loads((DIR / p).read_text(encoding="utf-8"))
    data = {"tail": TAIL, "analytic": analytic(), "pilot": read("pilot.json"), "series": []}
    for seed in (24911, 24912):
        u = read(f"{seed}-3.json")
        a = read(f"{seed}-0.json")
        point = u["costs"]["OR"]["A"]
        check = a["direct"]["OR"]
        if point["hi"] < check["lo"] or check["hi"] < point["lo"]:
            raise ArithmeticError("conflicting estimates")
        lower = u["power"]["OR"]["lo"]
        safe = lower - data["analytic"]["gate_loss"]
        a_ok = point["EV_upper"] <= 0.05
        box_ok = u["costs"]["OR"]["box"]["EV_upper"] <= 0.05
        decision = {
            "known": a_ok and lower >= 0.8,
            "box": box_ok and lower >= 0.8,
            "gate_lower": safe,
            "pooled": box_ok and safe >= 0.8,
            "pooled_A": a_ok and safe >= 0.8,
        }
        data["series"].append({"U": u, "A": a, "decision": decision})
    for f in [
        *HERE.glob("*.py"),
        HERE / "math.md",
        *DIR.glob("*.json"),
        DIR / "protocol.md",
        HERE.parent / "E236-markov-stream/stream_core.py",
        HERE.parent / "E234-flag-ceiling/engine.py",
    ]:
        data.setdefault("sha256", {})[str(f.relative_to(HERE.parent).as_posix())] = hashlib.sha256(
            f.read_bytes()
        ).hexdigest()
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    report = HERE / "report/summary.json"
    if args.verify:
        data = summarize()
        assert data == json.loads(report.read_text(encoding="utf-8"))
        assert tiny() == data["pilot"]["tiny"]
        print("E249 verified", flush=True)
        return
    DIR.mkdir(exist_ok=True)
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip() + "\n"
    if (DIR / "protocol.md").exists():
        assert (DIR / "protocol.md").read_text(encoding="utf-8") == protocol
    else:
        (DIR / "protocol.md").write_text(protocol, encoding="utf-8")
    start = time.monotonic()
    pilot = {"tiny": tiny()}
    for law in (3, 0, 1):
        pilot[str(law)] = study(24901, law, 2000, True)
    p = pilot["3"]["power"]["OR"]["rate"]
    v = pilot["3"]["costs"]["OR"]["A"]["EV"]
    print("pilot", p, v, time.monotonic() - start, flush=True)
    save(DIR / "pilot.json", pilot)
    if p < 0.75 or v > 0.065:
        raise ArithmeticError("pilot gate")
    with ProcessPoolExecutor(max_workers=3) as pool:
        tasks = {}
        for law, n in ((3, 300000), (0, 100000)):
            for seed in (24911, 24912):
                f = DIR / f"{seed}-{law}.json"
                tasks[f] = pool.submit(study, seed, law, n)
        for f, job in tasks.items():
            save(f, job.result())
            print(f.name, time.monotonic() - start, flush=True)
    data = summarize()
    save(report, data)
    for item in data["series"]:
        print(item["decision"], flush=True)


if __name__ == "__main__":
    main()
