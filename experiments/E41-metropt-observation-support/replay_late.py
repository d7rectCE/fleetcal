"""Replay the frozen E41 policies on 25 March onward in the verified complete CSV."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from replay_support import (
    CSV,
    EVENTS,
    FIT_END,
    POLICIES,
    RESULTS,
    START,
    STEP,
    TEST_END,
    Calendar,
    bank_group,
    detector_paths,
    offset,
    previous_panel,
    profile,
    profile_keys,
    replay,
    strict_threshold,
    verify,
)

PREFIX_BYTES = 923_088_467
PREFIX_SHA = "633e3f099e7a1a3ac2a9a7e47f5c0ecfc6bd423cbccdefc76481f7106aced75a"


def check_source():
    if not CSV.is_file():
        raise FileNotFoundError("Late E41 requires the complete verified MetroPT v1 CSV")
    verify(CSV)
    digest = hashlib.sha256()
    with CSV.open("rb") as stream:
        remaining = PREFIX_BYTES
        while remaining:
            block = stream.read(min(remaining, 1024**2))
            if not block:
                raise ValueError("Frozen E41 prefix exceeds source length")
            digest.update(block)
            remaining -= len(block)
        if digest.hexdigest() != PREFIX_SHA or stream.read(19) != b"2022-03-25 00:00:00":
            raise ValueError("The published export differs from the verified E41 prefix")


def check_frozen_banks(values, mode):
    early = pd.read_csv(RESULTS / "full" / "banks.csv").query(
        "profile == 'mode' and detector == 'cusum' and minutes == 60 and scope == 'group' and level == 0.05"
    )
    fit = offset(FIT_END) // STEP
    end = offset(Calendar().bank_end) // STEP
    count = 3600 // STEP
    key = profile_keys(mode[:end])["mode"]
    normalized, _ = profile(values[:end], key, FIT_END)
    blocks = normalized[fit:].reshape(-1, count, values.shape[1])
    path = detector_paths(blocks, count, require_consecutive=False)["cusum"]
    synchronous = np.where(np.isfinite(path).all(axis=2, keepdims=True), path, -np.inf)
    coverage = np.isfinite(blocks).mean(axis=1) >= 0.75
    starts = offset(FIT_END) + np.arange(len(blocks)) * 3600
    context = previous_panel(values[:end], starts)
    verified = []
    for policy in POLICIES:
        _, banks, _ = bank_group(slice(None), policy, path, synchronous, coverage, len(blocks), context)
        for state, bank in banks.items():
            cutoff = strict_threshold(bank, 0.05)
            expected = early[(early.policy == policy) & (early.context == state)]
            if len(expected) != 1 or len(bank) != expected.bank.iloc[0]:
                raise ValueError(f"Changed calibration bank for {policy}, context {state}")
            np.testing.assert_allclose(cutoff, expected.threshold.iloc[0], rtol=1e-12, atol=1e-12)
            verified.append({"policy": policy, "context": state, "bank": len(bank), "threshold": cutoff})
    return verified


def matched_addresses(output):
    settings = ["profile", "detector", "minutes", "policy", "start_second"]
    data = pd.read_csv(
        output / "windows.csv.gz", usecols=[*settings, "scope", "available", "proxy_null", "flag_second"]
    )
    addresses = data[data.scope.eq("bonferroni") & data.proxy_null].assign(flag=lambda frame: frame.flag_second.notna())
    panels = addresses.groupby(settings, as_index=False).agg(complete=("available", "all"), flags=("flag", "sum"))
    join = [key for key in settings if key != "policy"]
    base = panels[panels.policy.eq("legacy")].drop(columns="policy")
    other = panels[panels.policy.ne("legacy")].merge(base, on=join, validate="many_to_one", suffixes=("", "_legacy"))
    common = other.complete & other.complete_legacy
    other = other.assign(
        common=common, common_flags=other["flags"] * common, common_flags_legacy=other["flags_legacy"] * common
    )
    others = other.groupby(settings[:-1], as_index=False)[["common", "common_flags", "common_flags_legacy"]].sum()
    others.to_csv(output / "paired_address.csv", index=False)


def main():
    check_source()
    telemetry = Path(CSV).parent.parent / "results"
    metadata = json.loads((telemetry / "telemetry.json").read_text(encoding="utf8"))
    if metadata["md5"] != "83c713c0f8a6c2f24418cca999b2a8eb" or metadata["inversions"]:
        raise ValueError("Full telemetry needs the verified CSV and time audit")
    late_incident = metadata["events"][2]
    if (late_incident["start"], late_incident["end"]) != tuple(value.isoformat() for value in EVENTS[2][:2]):
        raise ValueError("The telemetry audit and the late incident definition disagree")
    late_end = pd.Timestamp(metadata["last"]).normalize() + pd.Timedelta(days=1)
    if late_end <= EVENTS[2][1]:
        raise ValueError("The audited full telemetry does not cover the late incident")
    output = RESULTS / "late"
    output.mkdir(exist_ok=True)
    with np.load(telemetry / "telemetry-10s.npz") as observed:
        values, mode = observed["means"], observed["mode"]
    if len(values) != offset(late_end) // STEP or len(mode) != len(values):
        raise ValueError("Full replay grid disagrees with the telemetry audit")
    with np.load(RESULTS / "telemetry.npz") as early:
        n = offset(TEST_END) // STEP
        np.testing.assert_array_equal(values[:n], early["means"])
        np.testing.assert_array_equal(mode[:n], early["mode"])
    banks = check_frozen_banks(values, mode)
    replay(values, mode, output, False, calendar=Calendar(test_start=TEST_END, test_end=late_end), incidents=EVENTS[2:])
    matched_addresses(output)
    manifest = {
        "source_md5": metadata["md5"],
        "prefix_sha256": PREFIX_SHA,
        "start": TEST_END.isoformat(),
        "end": late_end.isoformat(),
        "frozen_primary_banks": banks,
        "late_incident_observations": late_incident,
        "source_start": START.isoformat(),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
