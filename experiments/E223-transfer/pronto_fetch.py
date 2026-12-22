"""Export Cranfield operation log and link it to SCADA timestamp metadata."""

import argparse
import csv
import hashlib
import io
import json
import posixpath
import re
import struct
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3] / "tmp" / "drift-industrial"
ARCHIVE = "https://zenodo.org/api/records/1341583/files/PRONTO%20benchmark%20case%20study.zip/content"
ARCHIVE_SIZE = 1720560937
DIRECTORY_OFFSET = 1720480438
FILES = {
    "PRONTO-Operation-log.xlsx": (
        "Operation log.xlsx",
        "36676c5e73b91b0d029e96643d7b3f9d7748df802c367fe785cee16734a2ab82",
    ),
    "PRONTO-0626Testday5.csv": (
        "0626Testday5.csv",
        "7306e4911963e112cee20abc778d3c981c835c464ed04df71b22597c4b7e2fda",
    ),
    "PRONTO-0907Testday2.csv": (
        "0907Testday2.csv",
        "3ec29fa2f83745e1934d251a5e98be52039fb06a34358b4d378c5dc4ffb4ba45",
    ),
    "PRONTO-0911Testday3.csv": (
        "0911Testday3.csv",
        "1d210163647600b7bb4273e1a01476508b8390cb84fbeed189f1978d91c703af",
    ),
    "PRONTO-0912Testday4.csv": (
        "0912Testday4.csv",
        "c97fd28ea57dd99d6c2338061358a09a428e1ece17cf2b8fadee18376ed20a0f",
    ),
}
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EPOCH = datetime(1899, 12, 30)
SHEETS = {
    "Operation Log 0907": ("PRONTO-0907Testday2.csv", "K"),
    "Operation Log 0911": ("PRONTO-0911Testday3.csv", "K"),
    "Operation Log 0912": ("PRONTO-0912Testday4.csv", "L"),
    "Operation log 180626": ("PRONTO-0626Testday5.csv", "A"),
}
TEST_ID = re.compile(r"(?:0907|0911|0912)\s*Test", re.IGNORECASE)
RANGE_NOTE = re.compile(r"\bfrom\s+\d{1,2}:\d{2}\s+to\s+\d{1,2}:\d{2}\b", re.IGNORECASE)


def serial_date(value):
    return EPOCH + timedelta(seconds=round(float(value) * 86400))


def fetch_range(start, end):
    request = urllib.request.Request(ARCHIVE, headers={"Range": f"bytes={start}-{end}"})
    expected_range = f"bytes {start}-{end}/{ARCHIVE_SIZE}"
    size = end - start + 1
    with urllib.request.urlopen(request, timeout=60) as response:
        if response.status != 206 or response.headers.get("Content-Range") != expected_range:
            raise ValueError(f"Zenodo did not return the requested range {expected_range}")
        data = response.read(size + 1)
    if len(data) != size:
        raise ValueError("Incomplete or oversized Zenodo range")
    return data


def get_files(root):
    missing = {}
    for path, (member, expected) in FILES.items():
        target = root / path
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Unexpected bytes in {target}")
        else:
            missing[path] = (member, expected)
    if not missing:
        return

    directory = fetch_range(DIRECTORY_OFFSET, ARCHIVE_SIZE - 1)
    with ZipFile(io.BytesIO(directory)) as zip_file:
        entries = zip_file.infolist()
    for path, (member, expected) in missing.items():
        candidates = [info for info in entries if info.filename.endswith("/" + member)]
        if member.endswith(".csv"):
            candidates = [info for info in candidates if "/Process Data/" in info.filename]
        if not candidates or len({(info.CRC, info.file_size) for info in candidates}) != 1:
            raise ValueError(f"Missing or non-equivalent archive entries for {member}")
        info = candidates[0]
        start = info.header_offset + DIRECTORY_OFFSET
        prefix = fetch_range(start, start + 29)
        signature, *fields = struct.unpack("<I5H3I2H", prefix)
        if signature != 0x04034B50:
            raise ValueError(f"Unexpected local ZIP header for {member}")
        start += 30 + sum(fields[-2:])
        compressed = fetch_range(start, start + info.compress_size - 1)
        if info.compress_type == 8:
            data = zlib.decompress(compressed, -15)
        elif info.compress_type == 0:
            data = compressed
        else:
            raise ValueError(f"Unsupported ZIP compression for {member}")
        if len(data) != info.file_size or zlib.crc32(data) != info.CRC:
            raise ValueError(f"CRC or size mismatch for {member}")
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for {member}")
        with (root / path).open("xb") as file:
            file.write(data)


def read_sheets(path):
    with ZipFile(path) as book:
        workbook = ET.fromstring(book.read("xl/workbook.xml"))
        strings = [
            "".join(part.text or "" for part in item.iter(MAIN + "t"))
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        targets = {
            entry.attrib["Id"]: entry.attrib["Target"]
            for entry in ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        }
        for sheet in workbook.iter(MAIN + "sheet"):
            label = sheet.attrib["name"].rstrip()
            target = targets[sheet.attrib[REL + "id"]]
            member = target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
            rows = {}
            for row in ET.fromstring(book.read(member)).iter(MAIN + "row"):
                cells = {}
                for cell in row:
                    value = cell.findtext(MAIN + "v")
                    if value is None:
                        continue
                    column = re.match(r"[A-Z]+", cell.attrib["r"]).group()
                    cells[column] = strings[int(value)] if cell.get("t") == "s" else value
                if cells:
                    rows[int(row.attrib["r"])] = cells
            yield label, rows


def minute_index(path):
    metadata = None
    counts = defaultdict(list)
    sample_count = 0
    excel_time = path.name == "PRONTO-0626Testday5.csv"
    first = last = None
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.reader(file):
            if not row:
                continue
            field = row[0].strip()
            if field == "TIMESTAMP":
                metadata = len(row)
                continue
            if metadata is None or not field:
                continue
            try:
                stamp = serial_date(field) if excel_time else datetime.strptime(field, "%m/%d/%Y %H:%M")
            except ValueError:
                continue
            minute = stamp.replace(second=0, microsecond=0)
            first = stamp if first is None else first
            last = stamp
            counts[minute].append(sample_count)
            sample_count += 1
    if first is None:
        raise ValueError(f"No SCADA time column in {path}")
    return counts, {
        "columns_including_timestamp": metadata,
        "rows_with_parseable_timestamps": sample_count,
        "timestamp_precision": "second-rounded Excel day" if excel_time else "minute",
        "first_timestamp": first.isoformat(),
        "last_timestamp": last.isoformat(),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def action_kind(action, valve):
    text = action.lower()
    if "manual valve" in text:
        return {"V11": "air_blockage", "V10": "air_leakage", "U39": "diverted_flow"}.get(valve, "valve_unspecified")
    if "airflow" in text or "air flow" in text:
        return "airflow_setpoint"
    if "waterflow" in text or "water flow" in text:
        return "waterflow_setpoint"
    if "change the set point" in text:
        return "air_and_water_setpoint"
    if "start-up" in text:
        return "startup"
    if "shut-down" in text:
        return "shutdown"
    if "stabled" in text or "reaches the set point" in text:
        return "operator_status"
    return "other_logged_action"


def main(root):
    root.mkdir(parents=True, exist_ok=True)
    get_files(root)
    path = root / "PRONTO-Operation-log.xlsx"
    by_file = {}
    events = []
    notes = []
    for sheet, rows in read_sheets(path):
        source, action_column = SHEETS[sheet]
        day = datetime(2018, 6, 26) if action_column == "A" else serial_date(rows[1]["B"])
        minutes, by_file[source] = minute_index(root / source)
        region_seen = False
        current_test = None
        for number, cells in rows.items():
            if TEST_ID.match(cells.get("B", "")):
                current_test = cells["B"]
            for col, value in cells.items():
                if RANGE_NOTE.search(value):
                    notes.append({"sheet": sheet, "cell": f"{col}{number}", "text": value.strip()})
            time_columns = (action_column,) if action_column == "A" else ("C", action_column)
            for column in time_columns:
                raw = cells.get(column, "")
                if not re.fullmatch(r"0(?:\.\d+)?", raw):
                    continue
                stamp = day + timedelta(seconds=round(float(raw) * 86400))
                if column == "C":
                    if not region_seen:
                        action, kind = cells.get("D"), "initial_context"
                        region_seen = True
                    elif cells.get("D") == "Start Labview measurements":
                        action, kind = cells["D"], "measurement_start"
                    else:
                        action, kind = cells.get("D"), "measurement_end_marker"
                    valve = before = after = unit = None
                else:
                    if column == "K":
                        action = cells.get("J", "")
                        valve_match = re.search(r"\b(V1[01]|U39)\b", action)
                        valve = valve_match.group() if valve_match else None
                        change = cells.get("L", "").split(" to ", maxsplit=1)
                        before, after = change if len(change) == 2 else (None, None)
                        unit = cells.get("M")
                    elif column == "L":
                        action = cells.get("M", "")
                        valve = unit = None
                        before, after = cells.get("N"), cells.get("O")
                    else:
                        action = cells.get("B", "")
                        valve = unit = before = None
                        after = {"air": cells.get("C"), "water": cells.get("D")} if "C" in cells else None
                    kind = action_kind(action, valve)
                positions = minutes.get(stamp.replace(second=0, microsecond=0), [])
                events.append(
                    {
                        "sheet": sheet,
                        "row": number,
                        "time_cell": f"{column}{number}",
                        "excel_time": raw,
                        "reported_wall_time": stamp.isoformat(),
                        "kind": kind,
                        "action": action,
                        "valve": valve,
                        "before": before,
                        "after": after,
                        "unit": unit,
                        "nearby_test_context": current_test,
                        "source_cells": {f"{c}{number}": v for c, v in cells.items()},
                        "scada": {
                            "file": source,
                            "minute_has_samples": bool(positions),
                            "rows_zero_based": positions,
                            "unique_onset_sample": False,
                        },
                    }
                )
    events.sort(key=lambda row: (row["reported_wall_time"], row["row"], row["time_cell"]))
    simultaneous = Counter(
        (row["sheet"], row["reported_wall_time"])
        for row in events
        if row["kind"] not in {"initial_context", "measurement_start", "measurement_end_marker", "operator_status"}
    )
    for row in events:
        row["logged_actions_at_same_minute"] = simultaneous[row["sheet"], row["reported_wall_time"]]
    contents = {
        "source": "https://doi.org/10.5281/zenodo.1341583",
        "log_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "clock_note": (
            "Clock join by the same recorded wall-clock minute, with no assigned timezone. "
            "Operators record to the minute. 2017 SCADA exports also repeat minute labels. "
            "No independent evidence of within-minute onset, so no event is a unique exact sample. "
            "Multiple actions can share a minute. Source notes retain interval ambiguity."
        ),
        "event_count_by_kind": dict(Counter(row["kind"] for row in events)),
        "scada": by_file,
        "events": events,
        "ambiguous_notes": notes,
    }
    output = root / "PRONTO-events.json"
    payload = (json.dumps(contents, ensure_ascii=False, indent=2) + "\n").encode()
    if output.exists():
        if output.read_bytes() != payload:
            raise ValueError(f"Unexpected derived labels in {output}")
    else:
        with output.open("xb") as file:
            file.write(payload)
    print(json.dumps({"root": str(root), "events": len(events), "sha256": hashlib.sha256(payload).hexdigest()}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", nargs="?", type=Path, default=ROOT)
    main(cli.parse_args().root)
