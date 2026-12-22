"""Source-specific time axes only. Never select by test outcomes."""

import hashlib
import itertools
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from fetch import CACHE, files

HERE = Path(__file__).resolve().parent
BD = HERE.parent / "E04E-calendar-seasonality/input/electricity_cleaned.csv"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def bits(values, threshold):
    valid = (values >= 0) & np.isfinite(values)
    high = values > threshold
    x = np.full(values.shape, -1, np.int8)
    x[:, 6:] = np.where(valid[:, 6:] & valid[:, :-6], high[:, 6:] != high[:, :-6], -1)
    return x


def buildings():
    digest = sha(BD)
    assert digest == "b01056f4ceec1992ce019297e674d6d6ecd0240e50a2aaeb6f958c65efdc282d"
    df = pd.read_csv(BD, index_col=0)
    ix = pd.date_range("2016-01-01", periods=17544, freq="h")
    assert pd.DatetimeIndex(pd.to_datetime(df.index)).equals(ix)
    train = df.iloc[:1704].to_numpy(dtype=float)
    t = np.log1p(np.where(np.isfinite(train) & (train >= 0), train, np.nan))
    idx = np.flatnonzero(np.isfinite(t).mean(axis=0) >= 0.95)
    z = t[:, idx]
    ok = (np.nanmedian(z, axis=0) > 0) & (np.nanstd(z, axis=0) > 0)
    ok &= np.stack([np.isfinite(z[j::168]).sum(axis=0) for j in range(168)]).min(axis=0) >= 5
    names = sorted(df.columns[idx[ok]].tolist())[:134]
    assert len(names) == 134
    raw = df[names].to_numpy(dtype=float).T
    threshold = np.nanmedian(
        np.where((raw[:, :1704] >= 0) & np.isfinite(raw[:, :1704]), raw[:, :1704], np.nan), axis=1, keepdims=True
    )
    return bits(raw, threshold), ix, names, 1704, ix.get_loc(pd.Timestamp("2017-01-01")), 720, 1, {"bdg2": digest}


def stations():
    ix = pd.date_range("2020-01-01", "2026-01-01", freq="10min", inclusive="left")
    key = ix.strftime("%Y%m%d%H%M").to_numpy(dtype=np.int64)
    grid = pd.Index(key)
    years = [ix.get_loc(f"{y}-01-01 00:00") for y in range(2020, 2026)]
    rows = []
    names = []
    digests = {"index.html": sha(CACHE / "index.html")}
    for name in files():
        path = CACHE / name
        if not path.exists():
            continue
        digests[name] = sha(path)
        with zipfile.ZipFile(path) as z:
            (fn,) = [f for f in z.namelist() if f.startswith("produkt_")]
            with z.open(fn) as raw:
                df = pd.read_csv(raw, sep=";", usecols=["MESS_DATUM", "FF_10"], encoding="latin-1")
        pos = grid.get_indexer(df["MESS_DATUM"].to_numpy(dtype=np.int64))
        v = df["FF_10"].to_numpy(dtype=float)
        ok = (pos >= 0) & (v >= 0) & np.isfinite(v) & ~df["MESS_DATUM"].duplicated(keep=False).to_numpy()
        obs = np.full(len(ix), np.nan)
        obs[pos[ok]] = v[ok]
        if min(np.isfinite(obs[i:j]).mean() for i, j in itertools.pairwise(years)) < 0.95:
            continue
        names.append(name.split("_")[2])
        threshold = np.nanmedian(obs[years[4] : ix.get_loc("2024-12-31 00:00")])
        rows.append(bits(obs[None, :], threshold)[0])
        if len(rows) == 134:
            break
    if len(rows) != 134:
        raise ValueError(f"{len(rows)} DWD stations eligible")
    start = ix.get_loc("2025-01-15 00:00")
    return np.stack(rows), ix, names, start, start + 11 * 2160, 2160, 6, digests


def wind(old):
    errors, _ = old.src.data()
    periods = json.loads((old.OLD / "results/periods.json").read_bytes())
    ix = pd.date_range("2021-01-15", periods=23 * 2160, freq="10min")
    assert all(pd.Timestamp(p["cut"]) == ix[i * 2160] for i, p in enumerate(periods))
    x = np.stack([r.reindex(ix, fill_value=-1).to_numpy() for r in errors.values()])
    return x, ix, list(errors), 0, 11 * 2160, 2160, 6, {"sdwpf": sha(old.src.FILE)}
