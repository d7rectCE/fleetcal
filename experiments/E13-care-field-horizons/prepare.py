"""Extract the fixed CARE C feature subset with validation against the v6 index."""

import argparse
import hashlib
import json
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "E05J-real-score-transfer"
INFO = SOURCE / "input" / "care" / "Wind Farm C" / "event_info.csv"
INPUT = ROOT / "input"
CHANNELS = ("power_6_avg", "sensor_186_avg", "sensor_178_avg")
EXOGENOUS = ("wind_speed_236_avg", "sensor_7_avg")
COLUMNS = ("time_stamp", "asset_id", "id", "train_test", "status_type_id", *CHANNELS, *EXOGENOUS)

sys.path.insert(0, str(SOURCE))
from care_inputs import BLOCK, SIZE, RemoteZip


def event_index():
    info = pd.read_csv(INFO, sep=";", dtype={"asset_id": "Int64", "event_id": "Int64"}).dropna(subset=["event_id"])
    if info.event_id.duplicated().any() or info.event_label.value_counts().to_dict() != {"normal": 31, "anomaly": 27}:
        raise ValueError("Unexpected CARE v6 Farm C metadata")
    return info.sort_values("event_id")


def fetch_episode(archive, remote, episode_id, crc, pool):
    member = archive.getinfo(f"CARE_To_Compare/Wind Farm C/datasets/{episode_id}.csv")
    if member.CRC != crc:
        raise ValueError(f"CARE v6 central directory disagrees for {episode_id}")
    target = INPUT / f"{episode_id}.csv.gz"
    provenance = target.with_suffix(".json")
    if target.is_file() and provenance.is_file():
        stored = json.loads(provenance.read_text(encoding="utf-8"))
        if stored["crc"] == crc and stored["columns"] == list(COLUMNS):
            with target.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() == stored["sha256"]:
                    return {"episode": episode_id, "cached": True, "rows": stored["rows"]}
    start = perf_counter()
    ranges = range(
        member.header_offset // BLOCK * BLOCK, min(SIZE, member.header_offset + member.compress_size + 4096), BLOCK
    )
    for _ in pool.map(remote.ensure_range, ranges):
        pass
    transfer_seconds = perf_counter() - start
    start = perf_counter()
    with archive.open(member) as source:
        # The reader consumes the full CSV, so ZipFile checks the uncompressed member CRC.
        projected = pd.read_csv(source, sep=";", usecols=COLUMNS, dtype={"asset_id": "int32", "id": "int32"})
    subset = target.with_suffix(".part")
    projected.loc[:, list(COLUMNS)].to_csv(subset, index=False, compression={"method": "gzip", "mtime": 0})
    with subset.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    stored = {"episode": episode_id, "crc": crc, "columns": COLUMNS, "sha256": checksum, "rows": len(projected)}
    temp_metadata = provenance.with_suffix(".part.json")
    temp_metadata.write_text(json.dumps(stored, indent=2) + "\n", encoding="utf-8")
    subset.replace(target)
    temp_metadata.replace(provenance)
    return {
        "episode": episode_id,
        "cached": False,
        "rows": len(projected),
        "transfer_seconds": transfer_seconds,
        "extract_seconds": perf_counter() - start,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    selected = event_index().event_id.astype(int).tolist()
    if args.smoke:
        selected = selected[:3]
    inventory = pd.read_csv(
        SOURCE / "input" / "care-index.tsv", sep="\t", names=["member", "size", "compressed", "crc"], dtype={"crc": str}
    ).set_index("member")
    INPUT.mkdir(exist_ok=True)
    remote = RemoteZip()
    with zipfile.ZipFile(remote) as archive, ThreadPoolExecutor(max_workers=args.workers) as pool:
        for episode_id in selected:
            crc = int(inventory.loc[f"CARE_To_Compare/Wind Farm C/datasets/{episode_id}.csv", "crc"], 16)
            print(json.dumps(fetch_episode(archive, remote, episode_id, crc, pool)), flush=True)


if __name__ == "__main__":
    main()
