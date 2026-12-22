"""Run from code with pytest experiments/E283-fleet-priority/test_priority.py."""

import json
import runpy
from pathlib import Path

import pytest

folder = Path(__file__).resolve().parent
view = runpy.run_path(str(folder / "demo.py"))["view"]
priority = runpy.run_path(str(folder / "run.py"))


def test_pilot():
    priority["pilot"]()


@pytest.mark.parametrize("archive", ["wind", "28101", "28102"])
def test_views(archive):
    data = (folder / "results" / f"{archive}.jsonl").read_text("utf8").splitlines()
    for item in (data[0], data[len(data) // 2], data[-1]):
        row = json.loads(item)
        blind = view(row["date"], archive)
        assert "target_events" not in blind and "early" not in blind
        assert view(row["date"], archive, True)["target_events"] == row["targets"]
        assert all(set(c) == {"id", "channel", "t", "score", "scaled", "sd", "p"} for c in blind["cards"])


def test_historical_tie():
    row = view("2024-01-23", "wind", True)
    assert row["equal_priority"]["rank"] == ["Penmanshiel-12", "Penmanshiel-13"]
    assert list(row["target_events"]) == ["Penmanshiel-12"]
    with pytest.raises(ValueError):
        view("2019-01-01")


def test_duplicate_events():
    c = priority["card"]
    q = priority["group"]("d", [c("A", 30, 60, 1, "1/10"), c("B", 30, 60, 1, "1/10")], {"A": ["a"]}, ["A", "B"], [])
    got = priority["assess"]([q, q])
    for rule in got["rules"].values():
        assert rule["unique_hits"] == 0.75 and rule["hits"] == 1
