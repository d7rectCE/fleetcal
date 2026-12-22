"""Paired synthetic paths for the fixed E227 microexperiments."""

from collections.abc import Iterator

import numpy as np
from scipy.signal import lfilter

HORIZON = 720
BURN_IN = 256
START = 257
STOP = 513
PULSE_STOP = 281
RAMP_TICKS = 64
NOISES = ("gaussian", "t3")
PHIS = (0.0, 0.5, 0.9)
CHANGES = (
    ("null", 0),
    ("spike", 8),
    ("level", 1),
    ("level", 2),
    ("level", 4),
    ("level", 8),
    ("ramp", 4),
    ("scale", 2),
    ("scale", 4),
    ("scale", 8),
    ("pulse", 4),
)


def _rng(seed, noise_index, phi_index):
    return np.random.default_rng(np.random.SeedSequence([seed, noise_index, phi_index]))


def _baseline(rng, n, noise, phi):
    shape = n, BURN_IN + HORIZON
    if noise == "gaussian":
        innovations = rng.standard_normal(shape)
    else:
        innovations = rng.standard_t(3, size=shape) / np.sqrt(3.0)
    observations = lfilter([1.0], [1.0, -phi], innovations, axis=1)
    return observations[:, BURN_IN:]


def _change(data, kind, size):
    changed = data.copy(order="C")
    start = START - 1
    window = slice(start, STOP - 1)
    if kind == "spike":
        changed[:, start] += size
    elif kind == "level":
        changed[:, window] += size
    elif kind == "ramp":
        first = start + RAMP_TICKS
        changed[:, start:first] += size * np.arange(1, RAMP_TICKS + 1) / RAMP_TICKS
        changed[:, first : STOP - 1] += size
    elif kind == "scale":
        changed[:, window] *= size
    elif kind == "pulse":
        changed[:, start : PULSE_STOP - 1] += size
    return changed


def cases(seed: int, n: int) -> Iterator[tuple[dict, np.ndarray]]:
    """Yield the 66 cases in paired groups, then the two independent stress nulls."""
    for noise_index, noise in enumerate(NOISES):
        prefix = "g" if noise == "gaussian" else "t"
        for phi_index, phi in enumerate(PHIS):
            data = _baseline(_rng(seed, noise_index, phi_index), n, noise, phi)
            for kind, size in CHANGES:
                yield (
                    {
                        "id": f"{prefix}{phi_index}_{kind}{size}",
                        "phi": phi,
                        "noise": noise,
                        "kind": kind,
                        "size": size,
                        "start": START,
                        "stop": PULSE_STOP if kind == "pulse" else STOP,
                    },
                    _change(data, kind, size),
                )

    walk = _rng(seed, 2, 0).standard_normal((n, HORIZON)).cumsum(axis=1)
    yield (
        {
            "id": "random_walk",
            "phi": 1.0,
            "noise": "walk",
            "kind": "null",
            "size": 0,
            "start": START,
            "stop": STOP,
        },
        walk,
    )

    rng = _rng(seed, 3, 0)
    observations = rng.standard_normal((n, HORIZON))
    phase = rng.uniform(0.0, 2 * np.pi, size=(n, 1))
    observations += 2 * np.sin(2 * np.pi * np.arange(HORIZON) / 24 + phase)
    yield (
        {
            "id": "seasonal",
            "phi": 0.0,
            "noise": "seasonal",
            "kind": "null",
            "size": 0,
            "start": START,
            "stop": STOP,
        },
        observations,
    )
