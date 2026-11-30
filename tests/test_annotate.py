import copy
import json
import os
import subprocess
import sys
from math import comb, nextafter
from pathlib import Path

import pytest

from fleetcal.annotate import MAX_HORIZON, InputError, annotate


def _ticks(flags, scores=None, *, observed=True):
    scores = [None] * len(flags) if scores is None else scores
    output = []
    for index, (flag, score) in enumerate(zip(flags, scores, strict=True), 1):
        tick = {"tick": index, "observed": observed, "flag": flag}
        if score is not None:
            tick["native_score"] = score
        output.append(tick)
    return output


def _document(scope="flags"):
    return {
        "address_id": "compressor-7/pressure",
        "horizon": 3,
        "score_scope": scope,
        "detector_identity": "river.PageHinkley@0.26.1:sha256-demo",
        "reference_pool": {
            "cohort_id": "normal-bank-v1",
            "periods": [
                {"period_id": "ref-empty", "normal": True, "ticks": _ticks([False, False, False])},
                {
                    "period_id": "ref-flag",
                    "normal": True,
                    "detector_identity": "river.PageHinkley@0.26.1:sha256-demo",
                    "ticks": _ticks([False, True, False], [None, 5.0, None]),
                },
            ],
        },
        "query": {
            "cohort_id": "closed-query-v1",
            "periods": [
                {"period_id": "query-1", "normal": None, "ticks": _ticks([False, True, False], [1.25, 6.0, None])}
            ],
        },
    }


def test_complete_empty_flag_period_is_rank_one_but_missing_fails_closed():
    document = _document()
    document["query"]["periods"][0]["ticks"] = _ticks([False, False, False], [1.25, None, None])
    result = annotate(document)
    period = result["query"]["periods"][0]
    assert result["reference_pool"] == {
        "cohort_id": "normal-bank-v1",
        "period_count": 2,
        "empty_complete_periods": 1,
        "normal_required": True,
    }
    assert result["query"]["cohort_id"] == "closed-query-v1"
    assert period["closed_period_rank"] == 1 and period["p_value"] is None
    assert period["flag_count"] == 0
    assert period["ticks"][0]["native_score"] == 1.25
    assert "current_score_rank" not in period["ticks"][0]

    missing = copy.deepcopy(document)
    missing["query"]["periods"][0]["ticks"][1]["observed"] = False
    with pytest.raises(InputError, match="incomplete"):
        annotate(missing)


def test_period_ids_flags_and_detector_identity_are_preserved_or_rejected():
    document = _document()
    result = annotate(document)
    period = result["query"]["periods"][0]
    assert period["period_id"] == "query-1"
    assert [tick["flag"] for tick in period["ticks"]] == [False, True, False]
    assert [tick["tick"] for tick in period["ticks"]] == [1, 2, 3]
    assert period["ticks"][0]["native_score"] == 1.25
    assert "current_score_rank" not in period["ticks"][0]
    assert period["ticks"][1]["native_score"] == 6.0
    assert period["ticks"][1]["current_score_rank"] == 1 / 3
    assert result["assumption"]["scope"] == "diagnostic_only"

    duplicate_id = copy.deepcopy(document)
    duplicate_id["query"]["periods"][0]["period_id"] = "ref-empty"
    with pytest.raises(InputError, match="duplicate period_id"):
        annotate(duplicate_id)

    mismatch = copy.deepcopy(document)
    mismatch["query"]["periods"][0]["detector_identity"] = "other-detector"
    with pytest.raises(InputError, match="does not match"):
        annotate(mismatch)


@pytest.mark.parametrize("ticks", [[1, 1, 3], [2, 1, 3], [1, 3, 2]])
def test_duplicate_missing_or_out_of_order_tick_identity_fails_closed(ticks):
    document = _document()
    for item, tick in zip(document["query"]["periods"][0]["ticks"], ticks, strict=True):
        item["tick"] = tick
    with pytest.raises(InputError, match="duplicates, missing ticks, and out-of-order"):
        annotate(document)


def test_all_ticks_keeps_current_rank_separate_from_running_min_and_flags():
    document = _document("all_ticks")
    document["reference_pool"]["periods"] = [
        {"period_id": "ref-a", "normal": True, "ticks": _ticks([False] * 3, [1, 3, 2])},
        {"period_id": "ref-b", "normal": True, "ticks": _ticks([True, False, False], [5, 2, 4])},
    ]
    document["query"]["periods"][0]["ticks"] = _ticks([False, True, False], [4, 1, 6])
    result = annotate(document)
    period = result["query"]["periods"][0]
    assert [tick["current_score_rank"] for tick in period["ticks"]] == [2 / 3, 1.0, 1 / 3]
    assert [tick["running_min_rank"] for tick in period["ticks"]] == [2 / 3, 2 / 3, 1 / 3]
    assert [tick["flag"] for tick in period["ticks"]] == [False, True, False]
    assert [tick["p_value"] for tick in period["ticks"]] == [None, None, None]
    assert [tick["running_min_p_value"] for tick in period["ticks"]] == [None, None, None]
    assert period["closed_period_rank"] == 1 / 3 and period["p_value"] is None


@pytest.mark.parametrize("scope", ["flags", "all_ticks"])
def test_reviewed_tick_p_value_is_current_score_and_running_min_is_separate(scope):
    document = _document(scope)
    document["horizon"] = 2
    if scope == "flags":
        document["reference_pool"]["periods"] = [
            {"period_id": "ref-a", "normal": True, "ticks": _ticks([True, False], [5, None])},
            {"period_id": "ref-b", "normal": True, "ticks": _ticks([False, True], [None, 5])},
        ]
        document["query"]["periods"][0]["ticks"] = _ticks([True, True], [6, 1])
    else:
        document["reference_pool"]["periods"] = [
            {"period_id": "ref-a", "normal": True, "ticks": _ticks([False, False], [5, 0])},
            {"period_id": "ref-b", "normal": True, "ticks": _ticks([True, False], [5, 0])},
        ]
        document["query"]["periods"][0]["ticks"] = _ticks([True, False], [6, 1])

    diagnostic = annotate(document)
    reviewed = annotate(document, reviewed_exchangeable_full_periods=True)
    diagnostic_ticks = diagnostic["query"]["periods"][0]["ticks"]
    reviewed_period = reviewed["query"]["periods"][0]
    reviewed_ticks = reviewed_period["ticks"]
    assert [tick["current_score_rank"] for tick in reviewed_ticks] == [1 / 3, 1.0]
    assert [tick["running_min_rank"] for tick in reviewed_ticks] == [1 / 3, 1 / 3]
    assert [tick["p_value"] for tick in reviewed_ticks] == [1 / 3, 1.0]
    assert [tick["running_min_p_value"] for tick in reviewed_ticks] == [1 / 3, 1 / 3]
    assert reviewed_period["p_value"] == reviewed_period["closed_period_rank"] == 1 / 3
    assert [tick["p_value"] for tick in diagnostic_ticks] == [None, None]
    assert [tick["running_min_p_value"] for tick in diagnostic_ticks] == [None, None]


def test_ties_and_explicit_exchangeable_full_periods_switch():
    document = _document()
    document["reference_pool"]["periods"] = [
        {"period_id": "ref-empty", "normal": True, "ticks": _ticks([False] * 3)},
        {"period_id": "ref-a", "normal": True, "ticks": _ticks([True, False, False], [5, None, None])},
        {"period_id": "ref-b", "normal": True, "ticks": _ticks([False, True, False], [None, 5, None])},
    ]
    document["query"]["periods"][0]["ticks"] = _ticks([False, True, False], [None, 5, None])
    diagnostic = annotate(document)
    reviewed = annotate(document, reviewed_exchangeable_full_periods=True)
    diagnostic_tick = diagnostic["query"]["periods"][0]["ticks"][1]
    reviewed_tick = reviewed["query"]["periods"][0]["ticks"][1]
    assert diagnostic_tick["current_score_rank"] == 3 / 4
    assert diagnostic_tick["p_value"] is None
    assert reviewed_tick["current_score_rank"] == reviewed_tick["running_min_rank"] == 3 / 4
    assert reviewed_tick["p_value"] == 3 / 4
    assert reviewed_tick["running_min_p_value"] == 3 / 4
    assert reviewed["query"]["periods"][0]["p_value"] == 3 / 4
    assert reviewed["assumption"] == {
        "name": "exchangeable_full_periods",
        "source": "explicit_cli_switch",
        "scope": "marginal_across_exchangeable_whole_paths",
        "conditional_on_fixed_bank": False,
    }
    assert "candidate_tail" not in json.dumps(reviewed)
    assert "candidate_pvalue" not in json.dumps(reviewed)

    untrusted = copy.deepcopy(document)
    untrusted["assumption"] = "exchangeable_full_periods"
    with pytest.raises(InputError, match="CLI-only"):
        annotate(untrusted)


@pytest.mark.parametrize("bad_score", [True, "5", float("nan"), float("inf"), 10**400])
def test_invalid_native_score_types_fail_closed(bad_score):
    document = _document()
    document["query"]["periods"][0]["ticks"][1]["native_score"] = bad_score
    with pytest.raises(InputError, match="finite JSON number|finite"):
        annotate(document)


def test_json_integer_requires_exact_binary64_but_preserves_exact_large_values():
    exact = _document("all_ticks")
    exact["horizon"] = 2
    exact["reference_pool"]["periods"] = [
        {
            "period_id": "ref-large",
            "normal": True,
            "ticks": _ticks([False, False], [2**53, 2**53]),
        }
    ]
    exact["query"]["periods"][0]["ticks"] = _ticks([False, True], [2**53, 2**60])
    exact = json.loads(json.dumps(exact))
    result = annotate(exact)
    ticks = result["query"]["periods"][0]["ticks"]
    assert [tick["native_score"] for tick in ticks] == [2**53, 2**60]
    assert [tick["current_score_rank"] for tick in ticks] == [1.0, 0.5]
    assert result["query"]["periods"][0]["closed_period_rank"] == 0.5

    inexact = copy.deepcopy(exact)
    inexact["query"]["periods"][0]["ticks"][0]["native_score"] = 2**53 + 1
    inexact = json.loads(json.dumps(inexact))
    with pytest.raises(InputError, match="exactly representable as finite binary64"):
        annotate(inexact)


def test_invalid_bounds_health_and_required_scores_fail_closed():
    document = _document()
    document["horizon"] = 0
    with pytest.raises(InputError, match="horizon"):
        annotate(document)
    document["horizon"] = MAX_HORIZON + 1
    with pytest.raises(InputError, match="horizon"):
        annotate(document)

    document = _document()
    document["reference_pool"]["periods"][0]["normal"] = False
    with pytest.raises(InputError, match="explicitly true"):
        annotate(document)

    document = _document()
    del document["query"]["periods"][0]["ticks"][1]["native_score"]
    with pytest.raises(InputError, match="required when flag=true"):
        annotate(document)

    document = _document("all_ticks")
    with pytest.raises(InputError, match="required for score_scope=all_ticks"):
        annotate(document)

    document = _document()
    document["query"]["cohort_id"] = document["reference_pool"]["cohort_id"]
    with pytest.raises(InputError, match="must be different"):
        annotate(document)


def test_real_cli_subprocess_stdout_with_toy_data(tmp_path):
    path = tmp_path / "toy-журнал.json"
    path.write_text(json.dumps(_document(), ensure_ascii=False), encoding="utf-8")
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    command = [sys.executable, "-B", "-m", "fleetcal.annotate", str(path)]
    completed = subprocess.run(
        command,
        cwd=Path(__file__).parents[1],
        env=environment,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    output = json.loads(completed.stdout)
    assert completed.stderr == ""
    assert output["query"]["periods"][0]["ticks"][1]["current_score_rank"] == 1 / 3
    assert output["query"]["periods"][0]["p_value"] is None

    reviewed = subprocess.run(
        [*command, "--assume-exchangeable-full-periods"],
        cwd=Path(__file__).parents[1],
        env=environment,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert json.loads(reviewed.stdout)["query"]["periods"][0]["p_value"] == 1 / 3


def test_cli_rejects_nonstandard_nan_without_partial_stdout(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text('{"horizon": NaN}', encoding="utf-8")
    completed = subprocess.run(
        [sys.executable, "-B", "-m", "fleetcal.annotate", str(path)],
        cwd=Path(__file__).parents[1],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert completed.returncode == 2
    assert completed.stdout == ""
    assert "non-standard JSON numeric constant" in completed.stderr


def test_cli_rejects_malformed_utf8_without_traceback_or_partial_stdout(tmp_path):
    path = tmp_path / "bad-utf8.json"
    path.write_bytes(b"\xff")
    completed = subprocess.run(
        [sys.executable, "-B", "-m", "fleetcal.annotate", str(path)],
        cwd=Path(__file__).parents[1],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert completed.returncode == 2
    assert completed.stdout == ""
    assert "input is not valid UTF-8" in completed.stderr
    assert "Traceback" not in completed.stderr


_IID_OPTIONS = {"reviewed_iid_full_periods": True, "calibration_delta": 0.05}


@pytest.mark.parametrize("scope", ["flags", "all_ticks"])
def test_fixed_bank_current_running_and_closed_values_with_ties(scope):
    document = _document(scope)
    document["horizon"] = 4
    document["reference_pool"]["periods"] = [
        {"period_id": f"ref-{i}", "normal": True, "ticks": _ticks([True, False, False, False], [i, -1, -1, -1])}
        for i in range(1, 119)
    ]
    raw_ticks = _ticks([True, True, True, False], [120, 118, 0, -1])
    document["query"]["periods"][0].update(normal=False, ticks=raw_ticks)
    legacy = annotate(document, reviewed_exchangeable_full_periods=True)
    diagnostic = annotate(document)
    assert "fixed_bank" not in legacy and "fixed_bank" not in diagnostic
    result = annotate(document, **_IID_OPTIONS)
    assert result["assumption"]["scope"] == legacy["assumption"]["scope"]
    assert result["assumption"]["conditional_on_fixed_bank"] is False
    meta = result["fixed_bank"]
    assert meta["scope"] == "calibration_conditional_with_high_probability"
    assert meta["reference_periods"] == 118 and meta["calibration_delta"] == meta["report_level"] == 0.05
    assert meta["report_level_status"] == "possible_on_rank_grid"

    period = result["query"]["periods"][0]
    legacy_period = legacy["query"]["periods"][0]
    b0 = 1 - 0.05 ** (1 / 59)
    b1 = 1 - (0.05 * 59 / 118) ** (1 / 59)
    expected = [b0, b1, 1.0] + ([1.0] if scope == "all_ticks" else [])
    assert [tick["fixed_bank_p_value"] for tick in period["ticks"] if "p_value" in tick] == pytest.approx(expected)
    assert [tick["running_min_fixed_bank_p_value"] for tick in period["ticks"] if "p_value" in tick] == pytest.approx(
        [b0] * len(expected)
    )
    assert period["fixed_bank_p_value"] == pytest.approx(b0)
    assert period["p_value"] == legacy_period["p_value"] == 1 / 119
    assert period["normal"] is False and period["flag_count"] == 3
    for tick, original, legacy_tick in zip(period["ticks"], raw_ticks, legacy_period["ticks"], strict=True):
        assert {name: tick[name] for name in original} == original
        assert {name: tick[name] for name in legacy_tick} == legacy_tick
    if scope == "flags":
        assert period["ticks"][-1] == raw_ticks[-1]


def _one_tick_document(bank, query, scope="all_ticks"):
    document = _document(scope)
    document["horizon"] = 1
    document["reference_pool"]["periods"] = [
        {"period_id": f"ref-{i}", "normal": True, "ticks": _ticks([score is not None], [score])}
        for i, score in enumerate(bank)
    ]
    document["query"]["periods"] = [
        {"period_id": f"query-{i}", "ticks": _ticks([score is not None], [score])} for i, score in enumerate(query)
    ]
    return document


def test_fixed_bank_empty_flags_are_observed_not_missing():
    document = _one_tick_document([None] * 117 + [0], [None, 0, -1, 1], scope="flags")
    result = annotate(document, **_IID_OPTIONS)
    empty, tied, lower, higher = result["query"]["periods"]
    assert result["reference_pool"]["empty_complete_periods"] == 117
    assert empty["p_value"] == empty["fixed_bank_p_value"] == 1
    assert empty["ticks"] == [{"tick": 1, "observed": True, "flag": False}]
    assert tied["p_value"] == lower["p_value"] == 2 / 119
    assert tied["fixed_bank_p_value"] == lower["fixed_bank_p_value"] > 0.05
    assert higher["fixed_bank_p_value"] == result["fixed_bank"]["minimum_rank_grid_p_value"]
    document["reference_pool"]["periods"][0]["ticks"][0]["observed"] = False
    with pytest.raises(InputError, match="incomplete"):
        annotate(document, **_IID_OPTIONS)


@pytest.mark.parametrize("size,expected", [(19, False), (117, False), (118, True), (500, True)])
def test_fixed_bank_exact_bad_bank_probability_under_uniform_null(size, expected):
    # For any IID Uniform bank, the cutoff is its kth largest maximum, where
    # k depends only on (size, delta, level). The grid here enumerates ranks,
    # not sampled banks. The independent audit is the exact law of a fresh
    # Uniform maximum: bad bank iff its cutoff falls strictly below 1 - level.
    level = 0.05
    bank = [(i + 1) / (size + 1) for i in range(size)]
    scores = [nextafter(value, 1.0) for value in bank]
    result = annotate(_one_tick_document(bank, scores), **_IID_OPTIONS)
    periods = result["query"]["periods"]
    passing = [i for i, period in enumerate(periods) if period["fixed_bank_p_value"] <= level]
    k = len(passing)
    assert passing == list(range(size - k, size))
    assert (k > 0) is expected
    assert result["fixed_bank"]["report_level_status"] == (
        "possible_on_rank_grid" if expected else "unreachable_on_rank_grid"
    )
    if size == 19:
        assert periods[-1]["p_value"] == level < periods[-1]["fixed_bank_p_value"]
    if size == 118:
        assert k == 1
    if size == 500:
        assert k > 1
    bad_bank_probability = sum(comb(size, j) * level**j * (1 - level) ** (size - j) for j in range(k))
    assert bad_bank_probability <= 0.05
    if k:
        cutoff = bank[-k]
        check = annotate(_one_tick_document(bank, [cutoff, nextafter(cutoff, 1.0)]), **_IID_OPTIONS)
        tie, just_above = check["query"]["periods"]
        assert just_above["fixed_bank_p_value"] <= level < tie["fixed_bank_p_value"]


@pytest.mark.parametrize("key", ["reviewed_iid_full_periods", "calibration_delta", "report_level", "fixed_bank"])
def test_fixed_bank_does_not_take_assumptions_from_input(key):
    document = _document()
    document[key] = True
    with pytest.raises(InputError, match="CLI-only"):
        annotate(document)


@pytest.mark.parametrize(
    "options",
    [
        {"reviewed_exchangeable_full_periods": "false"},
        {"reviewed_exchangeable_full_periods": 1},
        {"reviewed_iid_full_periods": True},
        {"reviewed_iid_full_periods": "true", "calibration_delta": 0.05},
        {"calibration_delta": 0.05},
        {"report_level": 0.05},
        {**_IID_OPTIONS, "reviewed_exchangeable_full_periods": True},
        {**_IID_OPTIONS, "calibration_delta": True},
        {**_IID_OPTIONS, "calibration_delta": 1.0},
        {**_IID_OPTIONS, "report_level": float("nan")},
        {**_IID_OPTIONS, "report_level": float("inf")},
    ],
)
def test_fixed_bank_invalid_api_options_fail_closed(options):
    with pytest.raises(InputError):
        annotate(_document(), **options)


def test_fixed_bank_real_cli(tmp_path):
    path = tmp_path / "fixed-bank.json"
    path.write_text(json.dumps(_one_tick_document(list(range(118)), [118])), encoding="utf-8")
    command = [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.annotate", str(path)]
    iid = ["--assume-iid-full-periods", "--calibration-delta", "0.05"]

    def cli(*args):
        return subprocess.run(
            [*command, *args], cwd=Path(__file__).parents[1], capture_output=True, text=True, check=False
        )

    valid = cli(*iid, "--report-level", "0.04")
    assert valid.returncode == 0 and valid.stderr == ""
    output = json.loads(valid.stdout)
    assert output["fixed_bank"]["report_level_status"] == "unreachable_on_rank_grid"
    assert output["query"]["periods"][0]["p_value"] == 1 / 119
    assert output["query"]["periods"][0]["fixed_bank_p_value"] == pytest.approx(1 - 0.05 ** (1 / 59))
    for args in (
        ["--assume-iid-full-periods"],
        ["--calibration-delta", "0.05"],
        [*iid, "--assume-exchangeable-full-periods"],
        [*iid, "--report-level", "nan"],
    ):
        invalid = cli(*args)
        assert invalid.returncode == 2 and invalid.stdout == "" and "error:" in invalid.stderr
