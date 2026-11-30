"""Check deterministic result-only rendering, without an experiment run."""

import json

import pytest
import report


def test_table_rejects_wrong_column_count():
    with pytest.raises(ValueError, match="widths"):
        report.table(("a", "b"), [(1,)])
    assert report.table(("a", "b"), [(1, 2)])[-1] == "| 1 | 2 |"


def test_stop_cannot_be_completed_report(tmp_path):
    (tmp_path / "run-receipt.json").write_text(json.dumps({"state": "STOP", "reason": "test stop"}), encoding="utf-8")
    output = report.render(tmp_path)
    assert "test stop" in output
    assert "Ни одна частичная таблица" in output
    assert "Завершённый runtime не заявляется" in output
    assert "Ordinary rank и эквивалентный" not in output


def test_commands_are_not_invented(tmp_path, monkeypatch):
    monkeypatch.setattr(report, "ROOT", tmp_path)
    assert "нет команды" in " ".join(report.command_lines({}, tmp_path))
    assert "отсутствует" in " ".join(report.command_lines({}, tmp_path))


def test_equivalence_compares_scenario_and_rejects_wrong_outcome():
    common = {
        "cohort": "0",
        "law": "iid",
        "detector": "mae",
        "scope": "all_chunks",
        "m": "19",
        "bank": "0",
        "K": "1",
        "scenario": "bias",
        "count": "2",
    }
    rows = [dict(common, method="period_rank"), dict(common, method="simple_threshold")]
    report.ordinary_equivalence(rows)
    rows[1]["count"] = "3"
    with pytest.raises(AssertionError, match="differ"):
        report.ordinary_equivalence(rows)


def test_alternatives_describe_cells_not_pooled_independent_trials():
    rows = [
        {"method": "period_rank", "scenario": "bias", "m": "1999", "early": "10", "post_change": "500", "n": "1000"}
        for _ in range(16)
    ]
    result = report.alternative_rows(rows)
    assert result == [("period_rank", "bias", 16, "0.01 / 0.01 / 0.01", "0.5 / 0.5 / 0.5")]


def test_wilks_status_is_visible_without_a_p_scale():
    base = {"scenario": "null", "method": "wilks", "scope": "all_chunks", "grid_floor": "", "reachable_grid": ""}
    rows = [
        dict(base, K="1", m="59", decision_status="reachable"),
        dict(base, K="100", m="1999", decision_status="unreachable"),
    ]
    result = report.grid_rows(rows)
    assert result[0][-1] == "reachable"
    assert result[1][-1] == "unreachable"
    assert result[0][-2] == "not a p-scale"
