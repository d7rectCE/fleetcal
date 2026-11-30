import pytest

from fleetcal import PeriodCalibration, RegimeCalibration


def test_unknown_regime_never_borrows_calibration():
    bank = PeriodCalibration(range(19), horizon=2, level=0.05, null_basis="exchangeable_maxima")
    short = PeriodCalibration(range(18), horizon=2, level=0.05)
    provided = {"day": bank, "night": short, "maintenance": PeriodCalibration([], horizon=2, level=0.05)}
    regimes = RegimeCalibration(provided)
    provided["unknown"] = bank
    for name in ("unknown", None):
        monitor = regimes.monitor(name)
        assert not monitor.observe(100)
        assert not monitor.observe(200)
        result = monitor.result()
        assert result.status == "unsupported_regime"
        assert result.regime == name
        assert result.observations == 2
        assert result.p_value is None
        assert result.tail is None
    for name in ("night", "maintenance"):
        monitor = regimes.monitor(name)
        assert not monitor.observe(100)
        assert monitor.result().status == "insufficient_reference"
    monitor = regimes.monitor("day")
    assert monitor.observe(100)
    assert monitor.result().p_value == 0.05
    assert monitor.result().regime == "day"
    with pytest.raises(AttributeError):
        monitor.calibration = short
    monitor.reset()
    assert monitor.result().regime == "day"
    assert monitor.calibration is bank


def test_regime_banks_must_share_the_monitoring_policy():
    with pytest.raises(ValueError, match="non-empty"):
        RegimeCalibration({})
    bank = PeriodCalibration([], horizon=2, level=0.05)
    other = PeriodCalibration([], horizon=1, level=0.05)
    with pytest.raises(ValueError, match="share horizon"):
        RegimeCalibration({"day": bank, "night": other})
