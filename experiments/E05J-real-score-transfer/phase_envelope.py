"""Real calendar-bank experiment for the supremum of two period p-values."""

from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from replay import TAU, H, fit_norm, interfere, meter_panels, score, wind_panels

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
LEVELS = (0.005, 0.05, 0.10)


def phase(year, offset):
    month = (datetime(year, 1, 1) + timedelta(hours=offset)).month
    return int(4 <= month <= 9)


def make_banks(panels):
    fit, maxima = {}, defaultdict(list)
    for panel in panels:
        norm = fit_norm(panel.reference, panel.reference_hour, False)
        fit[panel.key, panel.family] = norm
        for year, start, values, hours in panel.calibration:
            peak = score(norm, values, hours)[1].max()
            halves = (phase(year, start), -1)
            for site in (panel.site, ""):
                for category in halves:
                    maxima[panel.family, site, category].append(peak)
    return fit, {key: np.sort(bank) for key, bank in maxima.items()}


def evaluate(panels, fit, banks):
    for panel in panels:
        norm = fit[panel.key, panel.family]
        for year, start, values, hours in panel.test:
            category = phase(year, start)
            for scenario in ("historical", "scale"):
                current = interfere(values, norm.center[0], norm.spread[0], scenario)
                path = score(norm, current, hours)[1]
                peak = path.max()
                for site in (panel.site, ""):
                    references = [banks.get((panel.family, site, group), np.array([])) for group in (0, 1, -1)]
                    tail = [empirical_tail(bank, peak) for bank in references]
                    for q in LEVELS:
                        cutoff = [strict_threshold(bank, q) for bank in references]
                        options = (
                            ("common", tail[2], cutoff[2]),
                            ("matched", tail[category], cutoff[category]),
                            ("envelope", max(tail[:2]), max(cutoff[:2])),
                            ("minimum_diagnostic", min(tail[:2]), min(cutoff[:2])),
                        )
                        for config, p, limit in options:
                            hits = np.flatnonzero(path > limit)
                            found = int(hits[0]) if len(hits) else H
                            assert (found < H) == (p <= q)
                            yield {
                                "device": panel.key,
                                "family": panel.family,
                                "site": panel.site,
                                "pool": "site_family" if site else "family",
                                "begin": start,
                                "category": category,
                                "q": q,
                                "system": config,
                                "p": p,
                                "supported": np.isfinite(limit),
                                "scenario": scenario,
                                "alarm": found < H,
                                "after_change": TAU <= found < H,
                                "first": found,
                            }


def main():
    data = [*wind_panels(False), *meter_panels(False)]
    fit, banks = make_banks(data)
    replay = pd.DataFrame(evaluate(data, fit, banks))
    directory = ROOT / "results"
    directory.mkdir(exist_ok=True)
    replay.to_csv(directory / "phase-envelope.csv", index=False)
    print(f"{len(data)} physical series and {len(replay)} replay outcomes", flush=True)


if __name__ == "__main__":
    main()
