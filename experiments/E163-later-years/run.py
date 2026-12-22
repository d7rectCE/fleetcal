"""Unretuned transfer to two later calendar years on previously unused SCADA data."""

import functools
import hashlib
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from fleetcal.online import DualBudgetMonitor

HERE = Path(__file__).resolve().parent
SC = HERE.parent / "E03-scada-residuals"
RE = HERE.parent / "E162-turbine-replay"
sys.path.insert(0, str(SC))
sys.path.insert(0, str(HERE.parent / "monitoring_tools"))
import blocks
import scada

spec = importlib.util.spec_from_file_location("replay", RE / "run.py")
re = importlib.util.module_from_spec(spec)
spec.loader.exec_module(re)
EXPORTS = json.loads((HERE / "archives.json").read_bytes())
NAMES = [f"Kelmarsh_{i:02d}" for i in range(1, 7)] + [f"Penmanshiel_{i:02d}" for i in range(11, 16)]
FIELDS = ["Timestamp start", "Timestamp end", "Status", "Message", "IEC category"]
YEARS = (2023, 2024)


def path(site, year):
    if year < 2023:
        return next((SC / "data").glob(site + "*2022" + ("*11-15" if site == "Penmanshiel" else "") + "*.zip"))
    return HERE / "data" / next(n for _, n, _, _ in EXPORTS if n.startswith(site) and str(year) in n)


def extract(site, k, year, events_only=False):
    with zipfile.ZipFile(path(site, year)) as z:
        members = scada.member_index(z, site)
        key = members["status", k]
        raw = scada.read_member(z, key, "Timestamp start", FIELDS)
        status, audit = scada.status_intervals(raw)
        assert audit["event_rows"] > 0
        status = status.loc[status.start.dt.year == year].copy()
        if events_only:
            return status
        raw = scada.read_member(z, members["turbine_data", k], scada.TIME, [scada.TIME, scada.WIND, scada.POWER])
        size = len(raw)
        # Identical triples at the same UTC string are immaterial to both masks.
        raw = raw.drop_duplicates().reset_index(drop=True)
        prior, original = scada.hourly_telemetry(raw, year, 2050)
        valid = raw[[scada.WIND, scada.POWER]].notna().any(axis=1)
        hourly, check = scada.hourly_telemetry(raw.loc[valid].reset_index(drop=True), year, 2050)
        assert hourly.valid_samples.ge(prior.valid_samples).all()
        check.update(
            size=size,
            old_conflict=original["conflicting_times"],
            old_hours=int(prior.power_kw.notna().sum()),
            new_hours=int(hourly.power_kw.notna().sum()),
            unique_empty=int((~valid).sum()),
        )
        return status, hourly, check, audit


def historic(s):
    f = pd.read_csv(SC / "results" / (s + ".csv.gz"))
    f.index = pd.to_datetime(f.utc_hour, utc=True)
    return f


def replay(all_data, year):
    f = all_data.loc[all_data.index.year <= year]
    y = f.index.year.to_numpy()
    assert f.index.is_unique and f.index.is_monotonic_increasing
    assert (f.index[1:] - f.index[:-1] == pd.Timedelta(hours=1)).all()
    starts = np.concatenate([np.flatnonzero(y == a)[0] + 720 * np.arange(12) for a in (2020, 2021, year)])
    ok = f.telemetry.to_numpy(dtype=bool)
    x = re.design(f.lag_wind.to_numpy(), f.lag_power_pu.to_numpy())
    target = f.power_pu.to_numpy()
    assert np.isfinite(x[ok]).all() and np.isfinite(target[ok]).all()
    return re.panel(x, target, ok, f.healthy_strict.to_numpy(dtype=bool), starts, y == 2019)


def compute(s):
    site, number = s.split("_")
    k = int(number)
    f = historic(s)
    old = replay(f, 2022)
    check = blocks.load(RE / "results" / (s + ".npz"))
    for name, val in check.items():
        np.testing.assert_allclose(val, old[name], atol=1.0e-10)
    prior = extract(site, k, 2022, True)
    fields = ["lag_wind", "lag_power_pu", "power_pu", "telemetry", "healthy_strict"]
    frames = [f[fields]]
    result = {}
    for year in YEARS:
        events, hourly, qa, ea = extract(site, k, year)
        current = scada.prepare_features(hourly, pd.concat([prior, events], ignore_index=True), 2050)
        frames.append(current[fields])
        prior = events
        data = replay(pd.concat(frames), year)
        np.testing.assert_allclose(data["score"][:24], old["score"][:24], atol=1.0e-12)
        for key, val in data.items():
            result[f"{year}_{key}"] = val
        result[f"{year}_quality"] = np.array(
            [
                qa["size"],
                qa["unique_empty"],
                qa["old_conflict"],
                qa["conflicting_times"],
                qa["old_hours"],
                qa["new_hours"],
                ea["event_rows"],
                ea["event_unparsed_start"],
                len(events),
            ]
        )
    return result


def summarize(fetch):
    groups = []
    coverage = []
    assets = []
    records = [fetch(s + ".npz") for s in NAMES]
    for year in YEARS:
        r = np.stack([d[f"{year}_trace"] for d in records])
        count = np.stack([d[f"{year}_counts"][:, 0:2] for d in records])
        mon = DualBudgetMonitor(NAMES, 12)
        for j in range(12):
            b = mon.close(j + 1, dict(zip(NAMES, r[:, j, 6, 2], strict=True)))
            assert not any(v.alert for v in b)
        for mask, n in [("strict", 1), ("telemetry", 0)]:
            for cov in re.COVER:
                for role, section in [("bank", count[:, :24, n]), ("test", count[:, 24:, n])]:
                    v = section * 100 >= 720 * cov
                    coverage.append(
                        {
                            "year": year,
                            "role": role,
                            "mask": mask,
                            "coverage": cov,
                            "total": int(v.sum()),
                            "common": int(v.all(axis=0).sum()),
                            "min": int(v.sum(axis=1).min()),
                            "max": int(v.sum(axis=1).max()),
                        }
                    )
        for site in ("Kelmarsh", "Penmanshiel", "both"):
            names = [ix for ix, v in enumerate(NAMES) if site == "both" or v.startswith(site)]
            t = r[names]
            hours = t[:, :, :, 0].sum(axis=1)
            assert hours.min() > 0 and np.all(hours == hours[:, 0, None])
            mae = t[:, :, :, 1].sum(axis=1) / hours
            for j, policy in enumerate(re.POL):
                cost = mae[:, j]
                gain = 1 - cost.mean() / mae[:, 1].mean()
                omit = 1 - (cost.sum() - cost) / (mae[:, 1].sum() - mae[:, 1])
                groups.append(
                    {
                        "year": year,
                        "site": site,
                        "policy": policy,
                        "mae": float(cost.mean()),
                        "gain": float(gain),
                        "vs_last": float(1 - cost.mean() / mae[:, 0].mean()),
                        "win": int((cost < mae[:, 1]).sum()),
                        "fits": int(t[:, :, j, 5].sum()),
                        "request": int(t[:, :, j, 3].sum()),
                        "hours": int(hours[:, j].sum()),
                        "lo": float(omit.min()),
                        "hi": float(omit.max()),
                    }
                )
                if site == "both":
                    for i, k in enumerate(names):
                        assets.append(
                            {
                                "year": year,
                                "address": NAMES[k],
                                "policy": policy,
                                "mae": float(cost[i]),
                                "hours": int(hours[i, j]),
                                "fits": int(t[i, :, j, 5].sum()),
                            }
                        )
    test = [g for g in groups if g["site"] != "both" and g["policy"] == "q90"]
    verdict = (
        "fail"
        if any(g["gain"] > 0 and g["fits"] for g in test)
        else ("pass" if all(g["fits"] for g in test) else "open")
    )
    return {"records": groups, "coverage": coverage, "assets": assets, "verdict": verdict, "pandas": pd.__version__}


@functools.lru_cache(maxsize=1)
def smoke():
    re.smoke()
    for year in (2022, 2023, 2024):
        test = pd.DataFrame(
            {
                scada.TIME: [f"{year}-01-01 00:00:00"] * 3,
                scada.WIND: [5.0, np.nan, 5.0],
                scada.POWER: [150.0, np.nan, 150.0],
            }
        )
        _, a = scada.hourly_telemetry(test, year, 2050)
        _, b = scada.hourly_telemetry(test.dropna(subset=[scada.WIND, scada.POWER], how="all"), year, 2050)
        assert a["conflicting_times"] == 1 and b["conflicting_times"] == 0
    for _, file, n, md5 in EXPORTS:
        f = HERE / "data" / file
        assert f.stat().st_size == n
        with f.open("rb") as stream:
            assert hashlib.file_digest(stream, "md5").hexdigest() == md5
    assert len(EXPORTS) == 4 and len(NAMES) == 11


if __name__ == "__main__":
    inputs = [
        HERE / "archives.json",
        SC / "scada.py",
        RE / "run.py",
        blocks.BASE / "fleetcal/online.py",
        *[path(site, y) for site in ("Kelmarsh", "Penmanshiel") for y in [2022, 2023, 2024]],
        *[SC / "results" / (s + ".csv.gz") for s in NAMES],
        *[RE / "results" / (s + ".npz") for s in NAMES],
    ]
    blocks.run(HERE, smoke, [(s + ".npz", (s,)) for s in NAMES], compute, summarize, inputs, workers=3, group=3)
