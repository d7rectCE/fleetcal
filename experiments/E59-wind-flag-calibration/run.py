"""Frozen E59 field replay and known-null control. Run from the code checkout."""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import river
from e59_report import report
from scipy.stats import binomtest

from fleetcal import CandidateCalibration, ValidationDay, validate_transfer

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
spec = importlib.util.spec_from_file_location("e58", ROOT.parent / "E58-object-validation/run.py")
e58 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e58)
from paths import continuous_score, field_data, native_flags

SEEDS = (75900, 75901)
EDGES = (4, 7, 10, 13)
LABELS = ("<4", "4–7", "7–10", "10–13", "≥13")


def write(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf8")


def null_check(seed, n, m):
    rng = np.random.default_rng(seed)
    scales = np.arange(3.0, 16.0, 3)
    bins = rng.integers(5, size=8760)
    fit = abs(rng.normal(size=len(bins))) * scales[bins]
    thresholds = [np.repeat(np.quantile(fit, 0.9), 5), np.array([np.quantile(fit[bins == k], 0.9) for k in range(5)])]
    reference = [[], []]
    totals = [0, 0]
    for i in range(m + n):
        bands = rng.integers(5, size=192)
        loss = abs(rng.normal(size=192)) * scales[bands]
        _, flags = continuous_score(loss, 30, 0.005, 50.0, 0.9999)
        flags[:168] = False
        if i == m:
            cals = [CandidateCalibration(bank) for bank in reference]
        for k, q in enumerate(thresholds):
            scores = np.maximum(0, loss[flags] - q[bands[flags]])
            if i < m:
                reference[k].append(scores.tolist())
            else:
                totals[k] += any(cals[k].score_candidate(j, x).period_tail <= 0.05 for j, x in enumerate(scores, 1))
    return {
        label: {"count": count, "n": n, "reference": m, "ci": list(binomtest(count, n).proportion_ci())}
        for label, count in zip(("global", "wind"), totals, strict=True)
    }


def evaluate_turbine(turbine):
    f, checks = field_data(turbine)
    if not np.isfinite(f.loc[f.loss.notna(), "lag_wind"]).all():
        raise ValueError("an observed loss lacks lagged wind")
    f["band"] = np.digitize(f.lag_wind, EDGES)
    fit = f.loc["2020"].loc[lambda x: x.healthy_soft & x.loss.notna()]
    band_fit = fit.groupby("band").loss.agg(count="size", q90=lambda x: x.quantile(0.9))
    global_q = float(fit.loss.quantile(0.9))
    for band in range(5):
        cutoff = band_fit.loc[band, "q90"] if band in band_fit.index and band_fit.loc[band, "count"] >= 80 else global_q
        np.testing.assert_allclose(f.loc[f.band == band, "upper"], cutoff)
    proxy = f.loss.resample("D").count().ge(20) & ~f.soft_event.resample("D").max()
    cutoff, episodes = e58.early_events(f)
    flags = native_flags(f.loss)
    if flags.index.normalize().has_duplicates:
        raise ValueError("standardization requires at most one source flag per UTC day")
    scores = pd.DataFrame(
        {
            "global": f.corridor,
            "wind": (f.loss - f.upper).clip(lower=0),
            "mean6": f.raw6,
        }
    ).loc[flags.index]
    dev = proxy.loc["2021-07":"2021-12"].loc[lambda x: x].index
    dates = proxy.loc["2022"].loc[lambda x: x].index
    dev_ref = e58.reference(scores["global"], proxy.loc["2021-01":"2021-06"].loc[lambda x: x].index)
    dev_cal = CandidateCalibration(dev_ref.values())
    target = sum(
        dev_cal.score_candidate(1, v).period_tail <= 0.05 for t, v in scores["global"].items() if t.normalize() in dev
    )
    counts = {}
    for setting in e58.PH_GRID:
        series = flags if setting == 50 else native_flags(f.loc[:"2021", "loss"], setting)
        counts[setting] = int(dev.isin(series.index.normalize()).sum())
    tuned = min(counts, key=lambda k: (abs(counts[k] - target), -k))
    baseline = e58.grouped(flags if tuned == 50 else native_flags(f.loss, tuned))
    s = scores.loc["2023":].copy()
    s["loss"] = f.loss
    s["wind_ms"] = f.lag_wind
    s["band"] = f.band
    s["upper"] = f.upper
    s["native_score"] = flags
    refs = {}
    for label in scores:
        ref = e58.reference(scores[label], dates)
        refs[label] = {d: [v if np.isfinite(v) else None for v in values] for d, values in ref.items()}
        cal = CandidateCalibration(refs[label].values())
        ranks = [cal.score_candidate(1, v if np.isfinite(v) else None) for v in s[label]]
        s[label + "_period"] = [r.period_tail for r in ranks]
        s[label + "_candidate"] = [r.candidate_tail for r in ranks]
    summaries, day_records = {}, []
    for yr in ("2023", "2024"):
        daily = []
        for t, x in f.loc[yr].groupby(pd.Grouper(freq="D")):
            d = t.date()
            times = s.loc[t : t + pd.Timedelta(hours=23)]
            sl = int(times.index[0].hour) if len(times) else None
            row = {
                "day": str(d),
                "normal": bool(proxy.loc[t]),
                "missing": int(x.loss.isna().sum()),
                "slot": sl,
                "band": None if sl is None else int(times.band.iloc[0]),
                "baseline": next(iter(baseline.get(d, {})), None),
                "episodes": episodes.get(d, []),
            }
            for label in scores:
                row[label] = sl if sl is not None and times[label + "_period"].iloc[0] <= 0.05 else None
            daily.append((t, x, row, times))
            day_records.append(row)
        comparisons = {}
        for method, other in (("global", "baseline"), ("wind", "baseline"), ("wind", "global"), ("mean6", "baseline")):
            evaluations = []
            for t, x, row, times in daily:
                values = {ts.hour: float(v) if np.isfinite(v) else None for ts, v in times[method].items()}
                slots = tuple("observed" if np.isfinite(v) else "missing" for v in x.loss)
                baseline_slots = () if row[other] is None else (row[other],)
                evaluations.append(
                    ValidationDay(t.date(), slots, row["normal"], values, baseline_slots, row["episodes"])
                )
            intervals = []
            for seed in SEEDS:
                val = validate_transfer(refs[method], evaluations, seed=seed)
                intervals.append(
                    {
                        "seed": seed,
                        "rate": val.normal_rate_interval,
                        "burden": val.burden_difference_interval,
                        "gain": val.detection_difference_interval,
                        "comparable": val.comparable_burden,
                        "supported": val.supported_gain,
                    }
                )
            assert all(z.first_alert == item[2][method] for z, item in zip(val.days, daily, strict=True))
            comparisons[f"{method}/{other}"] = {
                "normal": val.normal_days,
                "alerts": val.normal_alert_days,
                "baseline_alerts": val.baseline_normal_alert_days,
                "hits": sum(z.hits for z in val.days),
                "baseline_hits": sum(z.baseline_hits for z in val.days),
                "episodes": sum(z.episodes for z in val.days),
                "possible": sum(z.native_opportunities for z in val.days),
                "delays": [v for z in val.days for v in z.delays],
                "intervals": intervals,
            }
        summaries[yr] = comparisons
    daily = pd.DataFrame(day_records)
    s["normal"] = proxy.reindex(s.index.normalize()).to_numpy()
    s["early_window"] = [any(a <= t.hour < b for a, b in episodes.get(t.date(), [])) for t in s.index]
    # Retrospective labels only, attached after all alert decisions are frozen.
    outcomes = []
    for year in ("2023", "2024"):
        blocks = f.loc[year, "loss"].resample("6h").agg(["mean", "count"])
        high = blocks["count"].eq(6) & blocks["mean"].gt(cutoff)
        persistent = high & (high.shift(fill_value=False) | high.shift(-1, fill_value=False))
        outcomes.append(
            pd.Series(
                np.select(
                    [blocks["count"].lt(6), persistent, high],
                    ["incomplete", "persistent", "single_high"],
                    default="below_cutoff",
                ),
                index=blocks.index,
            )
        )
    s["episode_context"] = pd.concat(outcomes).reindex(s.index.floor("6h")).to_numpy()
    assert s.loc[s.early_window, "episode_context"].eq("persistent").all()
    s.to_csv(OUT / f"WT0{turbine}-flags.csv", index_label="utc")
    write(f"WT0{turbine}-days.json", day_records)
    write(f"WT0{turbine}-reference.json", {k: {str(d): v for d, v in ref.items()} for k, ref in refs.items()})
    diag = diagnose(f, s, daily, proxy)
    if turbine == 2:
        # Match the earlier frozen release decisions on every day, including quiet days.
        original = json.loads((ROOT.parent / "E58-object-validation/results/PH-75800-days.json").read_text())
        assert [
            (d["day"], d["first_alert"], d["baseline_alert"], d["normal_proxy"], d["episode_windows"]) for d in original
        ] == [
            (d["day"], d["global"], d["baseline"], d["normal"], [list(e) for e in d["episodes"]]) for d in day_records
        ]
    return {
        "checks": checks,
        "q90": global_q,
        "episode_cutoff": cutoff,
        "fit": band_fit.to_dict("index"),
        "bank": len(dates),
        "tuning": {"target": target, "counts": counts, "threshold": tuned},
        "summaries": summaries,
        "diagnosis": diag,
    }


def diagnose(frame, flags, daily, proxy):
    years = {}
    for yr in ("2023", "2024"):
        days = daily[daily.normal & daily.day.str.startswith(yr)]
        s = flags.loc[yr].loc[lambda x: x.normal]
        hours = frame.loc[yr].dropna(subset=["loss"])
        hours = hours.loc[proxy.reindex(hours.index.normalize()).to_numpy()]
        issued = s.loc[s.global_period <= 0.05]
        groups = {"no_flag": {"days": len(days) - len(s), "alerts": 0}}
        for k, key in enumerate(LABELS):
            selected = s[s.band == k]
            groups[key] = {
                "days": len(selected),
                "hours": int((hours.band == k).sum()),
                "alerts": int((selected.global_period <= 0.05).sum()),
                "median": float(selected.loss.median()) if len(selected) else None,
                "q90": float(selected.loss.quantile(0.9)) if len(selected) else None,
            }
        assert sum(x["days"] for x in groups.values()) == len(days)
        years[yr] = {
            "days": len(days),
            "alerts": len(issued),
            "overlap": int(issued.early_window.sum()),
            "contexts": issued.episode_context.value_counts().to_dict(),
            "median_alert_loss": float(issued.loss.median()) if len(issued) else None,
            "groups": groups,
        }
    old, new = years.values()
    standardized = 0
    for key, g in old["groups"].items():
        later = new["groups"][key]
        if g["days"] and not later["days"]:
            standardized = None
            break
        if g["days"]:
            standardized += g["days"] / old["days"] * later["alerts"] / later["days"]
    return {"years": years, "standardized": standardized}


def main(smoke):
    if smoke:
        from replay import smoke_checks

        smoke_checks()
        for method in null_check(SEEDS[0], 60, 40).values():
            assert 0 <= method["count"] <= 60
        print("Smoke passed")
        return
    OUT.mkdir(exist_ok=True)
    result = {
        "versions": {
            "python": sys.version,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "river": river.__version__,
        }
    }
    for turbine in (2, 3):
        result[f"WT0{turbine}"] = evaluate_turbine(turbine)
        print(f"WT0{turbine} complete", flush=True)
    result["null"] = {s: null_check(s, 10000, 1999) for s in SEEDS}
    write("audit.json", result)
    report(result, ROOT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    main(parser.parse_args().smoke)
