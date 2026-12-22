"""Chronological SDWPF transfer. No labels are passed to DeadlineMonitor."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from fleetcal.deadline import DeadlineMonitor

EXPECTED = "16e40b93890d43a18946bafbd6aa3577"
FILE = HERE / "tmp/sdwpf.parquet"
URL = "https://ndownloader.figshare.com/files/46005810"


def data():
    if not FILE.exists():
        FILE.parent.mkdir(exist_ok=True)
        subprocess.run(["curl.exe", "--fail", "--location", "--retry", "2", "--output", str(FILE), URL], check=True)
    with FILE.open("rb") as f:
        assert hashlib.file_digest(f, "md5").hexdigest() == EXPECTED
    with TemporaryDirectory(dir=FILE.parent) as tmp:
        path = Path(tmp) / "source.bin"
        subprocess.run(
            [
                "uv",
                "run",
                "--no-project",
                "--python",
                "3.12",
                "--with",
                "pyarrow==20.0.0",
                "--with",
                "numpy==2.3.5",
                "python",
                "-X",
                "utf8",
                str(HERE / "extract.py"),
                str(FILE),
                str(path),
            ],
            check=True,
        )
        arr = np.fromfile(path, dtype=[("id", "<i8"), ("t", "datetime64[ns]"), ("w", "<f8")])
    assert len(arr) == 11361190
    df = pd.DataFrame(arr)
    duplicates = df.duplicated(["id", "t"], keep=False)
    valid = np.isfinite(df.w) & (df.w >= 0) & ~duplicates
    df = df[valid].sort_values(["id", "t"])
    errors = {}
    medians = {}
    for i, group in df.groupby("id", sort=True):
        x = group.set_index("t").w
        center = x.loc[(x.index >= "2020-01-01") & (x.index < "2020-12-31")].median()
        if not np.isfinite(center):
            raise ValueError("no training data")
        x = x.loc["2020-12-31":]
        past = x.shift(freq="60min").reindex(x.index)
        b = ((x > center) != (past > center))[past.notna()].astype("int8")
        errors[str(i)] = b
        medians[str(i)] = float(center)
    assert len(errors) == 134
    return errors, {
        "rows": len(arr),
        "duplicate_rows": int(duplicates.sum()),
        "valid_rows": len(df),
        "medians": medians,
        "md5": EXPECTED,
    }


def dates(external):
    y = external.mean(axis=1).where(external.count(axis=1) >= 20)
    match = y >= 0.45
    for j in range(1, 7):
        match &= y.shift(freq=f"{10 * j}min").reindex(y.index) <= 0.15
    for j in (1, 2):
        match &= y.shift(freq=f"-{10 * j}min").reindex(y.index) >= 0.45
    return y.index[match]


def tiny():
    ix = pd.date_range("2021-01-01", periods=9, freq="10min")
    df = pd.DataFrame([[1] * 3 + [0] * 17] * 6 + [[1] * 9 + [0] * 11] * 3, index=ix)
    assert dates(df).tolist() == [ix[6]]
    assert not len(dates(df.drop(ix[3])))
    assert not len(dates(df.iloc[:, :19]))
    assert verdict(192, 1) == "success" and verdict(193, 1) == "late" and verdict(1, 2) == "early"
    assert verdict(None, 529) == "none" and verdict(720, 529) == "success"


def verdict(t, s):
    if t is None:
        return "none"
    if t < s:
        return "early"
    return "success" if t <= s + 191 else "late"


def replay(ref, control):
    monitors = {k: DeadlineMonitor(ref, design=k) for k in ("shared", "known_A")}
    available = monitors["shared"].thresholds
    rows = {}
    for name, b in control.items():
        first = {"shared": None, "known_A": None}
        for tick, x in enumerate(b, 1):
            for k, mon in monitors.items():
                if mon.update(name, tick, int(x)).alert:
                    assert first[k] is None
                    first[k] = tick
        rows[name] = {"threshold": available[name], "first": first}
    return rows


def describe(histories):
    cnt = np.array([np.bincount(2 * x.values[:-1] + x.values[1:], minlength=4) for x in histories.values()]).reshape(
        -1, 2, 2
    )
    rates = cnt[:, :, 1] / np.maximum(cnt.sum(axis=2), 1)
    rates[cnt.sum(axis=2) == 0] = np.nan
    frame = pd.DataFrame(histories)
    corr = frame.corr(min_periods=2).to_numpy()[np.triu_indices(100, 1)]
    summaries = np.nanquantile(rates, [0.25, 0.5, 0.75], axis=0)
    return {
        "transition_quartiles": summaries.tolist(),
        "undefined_rows": np.isnan(rates).sum(axis=0).tolist(),
        "pairs": int(np.isfinite(corr).sum()),
        "correlation": float(np.nanmean(corr)) if np.isfinite(corr).any() else None,
    }


def run(errors):
    names = list(errors)[:100]
    out = []
    for cut in pd.date_range("2021-01-15", "2021-12-15", freq="15D"):
        stop = cut + pd.Timedelta(days=15)
        ref = {k: errors[k].loc[errors[k].index < cut].tail(720) for k in names}
        ctl = {k: errors[k].loc[(errors[k].index >= cut) & (errors[k].index < stop)].head(720) for k in names}
        lost = [k for k in names if len(ref[k]) < 720]
        if lost:
            out.append({"cut": str(cut), "short_ref": lost})
            continue
        rows = replay({k: v.values for k, v in ref.items()}, ctl)
        out.append({"cut": str(cut), "diagnostic": describe(ref), "rows": rows})
        for name, row in rows.items():
            raw = ctl[name].to_numpy()
            n = int(ref[name].sum())
            row.update(
                history_ones=n,
                observations=len(raw),
                first_time=str(ctl[name].index[0]) if len(raw) else None,
                last_time=str(ctl[name].index[-1]) if len(raw) else None,
            )
            v = np.r_[0, raw.cumsum()]
            row["any_strong"] = bool(n <= 108 and np.any(v[192:] - v[:-192] >= 87))
        print(cut.date(), len(rows), flush=True)
    # External dates are computed only after the alerts are frozen.
    external = dates(pd.DataFrame({k: errors[k] for k in list(errors)[100:]}).sort_index())
    labels = []
    for item in out:
        cut = pd.Timestamp(item["cut"])
        marks = external[(external >= cut) & (external < cut + pd.Timedelta(days=15))]
        item["markers"] = [str(m) for m in marks]
        if not len(marks):
            continue
        for name, row in item.get("rows", {}).items():
            b = errors[name]
            b = b.loc[(b.index >= cut) & (b.index < cut + pd.Timedelta(days=15))].head(720)
            pos = int(b.index.searchsorted(marks[0]))
            if pos >= min(len(b), 529):
                continue
            window = b.iloc[pos : pos + 192]
            label = {
                "period": str(cut),
                "address": name,
                "marker": str(marks[0]),
                "s": pos + 1,
                "observations": len(window),
                "errors": int(window.sum()),
                "strong": bool(row["history_ones"] <= 108 and len(window) == 192 and window.sum() >= 87),
            }
            for k, t in row["first"].items():
                label[k] = verdict(t, pos + 1)
            labels.append(label)
    return out, labels


def summary(periods, labels):
    rows = [row for block in periods for row in block.get("rows", {}).values()]
    high = [x for x in labels if x["strong"]]
    result = {
        "periods": len(periods),
        "complete_reference": sum("rows" in p for p in periods),
        "controls": len(rows),
        "full": sum(r["observations"] == 720 for r in rows),
        "eligible": sum(r["threshold"] is not None for r in rows),
        "any_strong": sum(r["any_strong"] for r in rows),
        "marked_periods": len({x["period"] for x in labels}),
        "markers": sum(len(p["markers"]) for p in periods),
        "labels": len(labels),
        "strong": len(high),
        "strong_periods": len({x["period"] for x in high}),
    }
    for k in ("shared", "known_A"):
        result[k] = {"alerts": sum(r["first"][k] is not None for r in rows)}
        for tag, group in (("all", labels), ("strong", high)):
            result[k][tag] = {v: sum(y[k] == v for y in group) for v in ("early", "success", "late", "none")}
    result["transfer"] = result["strong_periods"] >= 5 and result["shared"]["strong"]["success"] >= 0.8 * len(high)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    tiny()
    errors, meta = data()
    periods, labels = run(errors)
    totals = summary(periods, labels)
    print(totals)
    for name, obj in (
        ("results/periods.json", periods),
        ("results/labels.json", labels),
        ("report/summary.json", {"counts": totals, "input": meta}),
    ):
        f = HERE / name
        if args.verify or f.exists():
            assert json.loads(f.read_text(encoding="utf-8")) == obj
        else:
            f.parent.mkdir(exist_ok=True)
            f.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
