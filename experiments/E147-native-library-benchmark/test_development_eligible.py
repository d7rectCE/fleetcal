"""Regression checks for the post-audit technical supplement, without source data."""

import numpy as np
import pytest
from development_eligible import _check_alerts, _prepare_destination, _single_chunk_scores


def test_explicit_chunk_axis_prevents_cross_window_broadcasting():
    expected = np.array([[0.1, 1.0], [0.2, 2.0], [0.3, 3.0], [0.4, 4.0]])
    raw = expected[:, None, :]
    assert not np.allclose(raw, expected)  # The original check compared unrelated rows.
    assert np.array_equal(_single_chunk_scores(raw, 4), expected)


@pytest.mark.parametrize("shape", [(4, 2), (4, 2, 2), (1, 4, 2), (3, 1, 2)])
def test_wrong_shape_cannot_silently_broadcast(shape):
    with pytest.raises(ValueError, match="scores"):
        _single_chunk_scores(np.ones(shape), 4)


def test_unavailable_is_not_an_eligible_score():
    with pytest.raises(ValueError, match="finite"):
        _single_chunk_scores(np.full((4, 1, 2), np.nan), 4)


def test_alert_detector_axis_is_not_chunk_axis():
    flags = np.zeros((4, 1, 2), dtype=bool)
    flags[2, 0, 1] = True
    _check_alerts(flags, flags[:, :, 1], 4)
    with pytest.raises(ValueError, match="axes"):
        _check_alerts(flags, flags[:, 0, 1], 4)
    with pytest.raises(AssertionError, match="mismatch"):
        _check_alerts(flags, np.zeros((4, 1), dtype=bool), 4)


def test_receipt_cannot_be_overwritten(tmp_path):
    destination = tmp_path / "correction"
    _, receipt = _prepare_destination(destination)
    receipt.write_text('{"state":"STOP"}', encoding="utf-8")
    with pytest.raises(RuntimeError, match="do not overwrite"):
        _prepare_destination(destination)
    assert receipt.read_text(encoding="utf-8") == '{"state":"STOP"}'
