"""Recover selected fields from the paginated 2023–2024 Greenbyte export."""

import csv
from io import BytesIO

import pandas as pd

FIELDS = ("# Date and time", "Wind speed (m/s)", "Power (kW)")


def header(stream, member):
    utc = False
    for _ in range(41):
        line = stream.readline().decode("utf-8-sig", errors="replace").strip()
        utc |= line.casefold() == "# time zone: utc"
        if line.startswith((FIELDS[0] + ",", f'"{FIELDS[0]}",')):
            if not utc:
                raise ValueError(f"{member}: UTC declaration required")
            columns = next(csv.reader([line]))
            if any(columns.count(field) != 1 for field in FIELDS):
                raise ValueError(f"{member}: ambiguous telemetry header")
            return [columns.index(field) for field in FIELDS]
    raise ValueError(f"{member}: telemetry header not found")


def reconstruct(archive, member, year):
    """Keep first observations only after checking every cumulative block."""
    times = pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", inclusive="left", freq="10min").strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    grid = {value.encode("ascii"): i for i, value in enumerate(times)}
    output = BytesIO()
    output.write((",".join(FIELDS) + "\n").encode())
    first_count, block_length, rows = 0, 0, 0
    blocks = []
    with archive.open(member) as stream:
        timestamp, wind, power = header(stream, member)
        limit = max(timestamp, wind, power) + 1
        for line in stream:
            if b'"' in line:
                fields = [part.encode() for part in next(csv.reader([line.decode("utf-8-sig")]))]
            else:
                fields = line.split(b",", limit)
            if len(fields) < limit:
                raise ValueError(f"{member}: incomplete telemetry row {rows + 1}")
            position = grid.get(fields[timestamp])
            if position == 0 and block_length:
                blocks.append(block_length)
                block_length = 0
            if position != block_length:
                raise ValueError(f"{member}: row {rows + 1} is off the expected cumulative UTC grid")
            measurements = (fields[wind].strip(), fields[power].strip())
            if position == first_count:
                output.write(b",".join((fields[timestamp], *measurements)) + b"\n")
                first_count += 1
            elif any(value not in (b"NaN", b"") for value in measurements):
                raise ValueError(f"{member}: later copy at {fields[timestamp]!r} contains a measurement")
            rows += 1
            block_length += 1
    blocks.append(block_length)
    if len(blocks) < 2 or blocks != [*range(blocks[0], len(grid), blocks[0]), len(grid)]:
        raise ValueError(f"{member}: cumulative lengths do not match the export structure")
    if first_count != len(grid):
        raise ValueError(f"{member}: incomplete 10-minute year")
    output.seek(0)
    return pd.read_csv(output), {
        "export_rows": rows,
        "export_blocks": len(blocks),
        "export_block_increment": blocks[0],
        "export_duplicate_rows": rows - first_count,
        "export_later_measured_rows": 0,
        "export_reconstructed_rows": first_count,
    }
