"""Bind a period to a calibration bank for a predeclared operating regime."""

from collections.abc import Mapping
from dataclasses import replace
from types import MappingProxyType

from fleetcal.period import PeriodCalibration, PeriodMonitor, PeriodResult


class RegimeCalibration:
    """Separate normal banks for the same detector and decision policy.

    Fix the category from context available before the first detector score.
    Each bank requires its own justification of calibration validity. An
    unrecognized category or one with too little history does not borrow data
    from other categories. An explicitly registered empty bank is supported
    as a category but has insufficient reference.
    """

    __slots__ = ("_banks", "_unavailable")

    def __init__(self, banks: Mapping[str, PeriodCalibration]):
        banks = dict(banks)
        if not banks or any(not isinstance(name, str) or not name for name in banks):
            raise ValueError("banks must contain one or more non-empty regime names")
        first = next(iter(banks.values()))
        policy = first.horizon, first.level, first.minimum_observations
        if any((bank.horizon, bank.level, bank.minimum_observations) != policy for bank in banks.values()):
            raise ValueError("regime banks must share horizon, level and minimum_observations")
        self._banks = MappingProxyType(banks)
        self._unavailable = PeriodCalibration(
            (), horizon=first.horizon, level=first.level, minimum_observations=first.minimum_observations
        )

    def monitor(self, regime: str | None) -> PeriodMonitor:
        """Start a period with one bank. None denotes an unknown category."""
        bank = self._banks.get(regime) if regime is not None else None
        return _RegimeMonitor(regime, bank if bank is not None else self._unavailable, supported=bank is not None)


class _RegimeMonitor(PeriodMonitor):
    __slots__ = ("_regime", "_supported")

    def __init__(self, regime: str | None, calibration: PeriodCalibration, *, supported: bool):
        super().__init__(calibration)
        self._regime = regime
        self._supported = supported

    def result(self) -> PeriodResult:
        result = super().result()
        return replace(result, regime=self._regime, status=result.status if self._supported else "unsupported_regime")
