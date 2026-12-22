"""Build tables from saved first decisions, independent of the original archive."""

import csv
import json

import fx_replay
import numpy as np
from scipy.stats import beta
from simulate import BLOCK, NAMES, SEEDS, scenario
from stream import RULES


def interval(k, n, alpha=0.05):
    return (beta.ppf(alpha / 2, k, n - k + 1) if k else 0.0, beta.isf(alpha / 2, k + 1, n - k) if k < n else 1.0)


def details(hit, start):
    n = len(hit)
    yes = hit > 0
    early = yes & (hit < start)
    lag = hit - start + 1
    timely = (lag >= 1) & (lag <= 192)
    count = int(yes.sum())
    ontime = int(timely.sum())
    lo, hi = interval(count, n)
    tlo, thi = interval(ontime, n)
    return {
        "n": n,
        "alarms": count,
        "lo": lo,
        "hi": hi,
        "early": int(early.sum()),
        "timely": ontime,
        "tlo": tlo,
        "thi": thi,
        "at24": int((timely & (lag <= 24)).sum()),
        "late": int((lag > 192).sum()),
        "none": n - count,
        "median_delay": float(np.median(lag[timely])) if ontime else None,
        "capped_delay": float(np.where(timely, lag, 192).mean()),
    }


def tables(root):
    decisions = []
    risks = []
    main = []
    for seed in SEEDS:
        for name in NAMES:
            n, start, _, _, changed = scenario(name)
            times = np.concatenate(
                [np.load(root / f"{seed}-{name}-{j:02}.npy", allow_pickle=False) for j in range(n // BLOCK)]
            )
            assert times.shape == (n, 7, 7) and times.min() >= 0 and times.max() <= 1024
            for m, method in enumerate(RULES):
                row = {"seed": seed, "scenario": name, "method": method}
                for label, col in (("local100", 0), ("local5", 1), ("global5", 6)):
                    hit = times[:, m, col]
                    stats = details(hit, start)
                    decisions.append({**row, "scope": label, **stats})
                    if method == "pending" and name in ("null", "one45") and label != "local5":
                        null = name == "null"
                        target = (0.0005 if label == "local100" else 0.05) if null else 0.8
                        k = stats["alarms" if null else "timely"]
                        lo, hi = interval(k, n, 0.05 / 8)
                        good = hi <= target if null else lo >= target
                        bad = lo > target if null else hi < target
                        main.append(
                            {
                                **row,
                                "scope": label,
                                "k": k,
                                "n": n,
                                "value": k / n,
                                "lo": lo,
                                "hi": hi,
                                "target": target,
                                "result": "pass" if good else ("fail" if bad else "open"),
                            }
                        )
                if changed < 5:
                    v = (times[:, m, 1 + changed : 6] > 0).sum(axis=1)
                    # Одновременный 95% интервал суммы индивидуальных рисков, без IID адресов.
                    bands = np.array(
                        [interval(int((x > 0).sum()), n, 0.05 / (5 - changed)) for x in times[:, m, 1 + changed : 6].T]
                    )
                    low, high = bands.sum(axis=0)
                    risks.append(
                        {
                            **row,
                            "unaffected": 5 - changed,
                            "n": n,
                            "total": v.sum(),
                            "ev": v.mean(),
                            "lo": low,
                            "hi": high,
                            "any": (v > 0).mean(),
                            "three": (v >= 3).mean(),
                        }
                    )
    assert len(main) == 8
    return decisions, risks, main


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        w = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def build(root, report):
    report.mkdir(exist_ok=True)
    decisions, risks, main = tables(root)
    archive = json.loads((root / "archive.json").read_bytes())
    for name, rows in [
        ("decisions", decisions),
        ("ev", risks),
        ("primary", main),
        ("archive", fx_replay.summarize(archive)),
    ]:
        write_csv(report / f"{name}.csv", rows)
    from plot_decisions import draw

    draw(report)
    print("Joint decision:", [row["result"] for row in main])
