"""Калибровка готовых детекторов дрейфа и контроль ложных тревог по парку моделей."""

from fleetcal.calib import calibrate, pvalues_from_max
from fleetcal.detectors import DETECTORS, DetectorSpec, first_cross, path_max

__all__ = ["DETECTORS", "DetectorSpec", "calibrate", "first_cross", "path_max", "pvalues_from_max"]
