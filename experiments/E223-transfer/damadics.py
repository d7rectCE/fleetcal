"""Load measured Lublin actuator channels and the documented intervention starts."""

import hashlib
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import numpy as np

SOURCE = "https://iair.mchtr.pw.edu.pl/Damadics"
TABLE_URL = "https://iair.mchtr.pw.edu.pl/content/download/161/809/file/damadics-lublin-data-description.zip"
TABLE_FILE = "damadics-lublin-data-description.zip"
TABLE_SHA256 = "ee6f4083fae635c34bd6e33b068553a401e9e182e50f0914c5956f3073b7625a"
DATA_SHA256 = {
    "Lublin_all_data_part1.zip": "4fea6d279b1077bc51a15a21170144125e9e973214de57b1f8b622e16ba774a3",
    "Lublin_all_data_part2.zip": "5e23c3b0e5adcb50541704024846d54f33bc374e1fd36f50b1043a663dfba803",
    "Lublin_all_data_part3.zip": "2e961f290e3a7fdd3ebf3e2688af207cd1affef065aae13e3fb68755f7ee9628",
    "Lublin_all_data_part4.zip": "d8a61f82c3b66df5f566bc8c78060db678cc886ab94f4059bab5de3b68784cf2",
}

# Data description, p. 3, Table 1. Original 1-based column, tag and unit.
ACTUATORS = {
    1: (
        "thin_juice_inflow",
        (
            (2, "P51_05", "kPa"),
            (3, "P51_06", "kPa"),
            (4, "T51_01", "°C"),
            (5, "F51_01", "m³/h"),
            (7, "LC51_03X", "%"),
            (8, "LC51_03PV", "%"),
            (9, "TC51_05", "°C"),
            (10, "T51_08", "°C"),
            (11, "D51_01", "°Bx"),
            (12, "D51_02", "°Bx"),
            (13, "F51_02", "t/h"),
            (14, "PC51_01", "kPa"),
            (15, "T51_06", "°C"),
            (16, "P51_03", "kPa"),
            (17, "T51_07", "°C"),
        ),
    ),
    2: (
        "thick_juice_outflow",
        (
            (18, "P57_03", "kPa"),
            (19, "P57_04", "kPa"),
            (20, "T57_03", "°C"),
            (21, "FC57_03PV", "m³/h"),
            (23, "FC57_03X", "%"),
        ),
    ),
    3: (
        "boiler_water_inflow",
        (
            (24, "P74_00", "kPa"),
            (25, "P74_01", "kPa"),
            (26, "T74_00", "°C"),
            (27, "F74_00", "t/h"),
            (29, "LC74_20X", "%"),
            (30, "LC74_20PV", "%"),
            (31, "F74_30", "t/h"),
            (32, "P74_30", "kPa"),
            (33, "T74_30", "°C"),
        ),
    ),
}

# Data description, p. 5, Tables 3–5. Item, actuator, date, tag, start, end.
# A missing end is unspecified by the authors. Keep the table's endpoint as written.
INTERVENTIONS = (
    (1, 1, "2001-10-30", "f18", 58800, 59800),
    (2, 1, "2001-11-09", "f16", 57275, 57550),
    (3, 1, "2001-11-09", "f18", 58830, 58930),
    (4, 1, "2001-11-09", "f18", 58520, 58625),
    (5, 1, "2001-11-17", "f18", 54600, 54700),
    (6, 1, "2001-11-17", "f16", 56670, 56770),
    (7, 1, "2001-11-20", "f17", 37780, 38400),
    (8, 2, "2001-11-17", "f17", 53780, 53794),
    (9, 2, "2001-11-17", "f17", 54193, 54215),
    (10, 2, "2001-11-17", "f19", 55482, 55517),
    (11, 2, "2001-11-17", "f19", 55977, 56015),
    (12, 2, "2001-11-17", "f19", 57030, 57072),
    (13, 2, "2001-11-20", "f17", 44400, None),
    (14, 3, "2001-10-30", "f18", 57340, 57890),
    (15, 3, "2001-11-09", "f16", 60650, 60700),
    (16, 3, "2001-11-09", "f16", 60870, 60960),
    (17, 3, "2001-11-17", "f16", 57475, 57530),
    (18, 3, "2001-11-17", "f16", 57675, 57800),
    (19, 3, "2001-11-17", "f19", 58150, 58325),
)


def verify(path, expected):
    with path.open("rb") as file:
        actual = hashlib.file_digest(file, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return actual


def intervention_metadata(day, address):
    selected = [
        {
            "item": item,
            "type": kind,
            "start": start,
            "reported_end": end,
            "recorded_flow_fault_free": address == 2 and kind == "f19",
        }
        for item, actuator, date, kind, start, end in INTERVENTIONS
        if (date, actuator) == (day, address)
    ]
    return sorted(selected, key=lambda event: event["start"])


def load(root: Path) -> Iterator[tuple[str, np.ndarray, list[tuple[int, str]], dict]]:
    """Yield every observed day for each actuator. Marks use source seconds as indices."""
    doc_sha = verify(root / TABLE_FILE, TABLE_SHA256)
    members = {}
    for name, expected in DATA_SHA256.items():
        path = root / name
        verify(path, expected)
        with ZipFile(path) as archive:
            for entry in archive.namelist():
                filename = PurePosixPath(entry).name
                if not filename.endswith(".txt"):
                    continue
                day = datetime.strptime(filename, "%d%m%Y.txt").date().isoformat()
                if day in members:
                    raise ValueError(f"Duplicate measured day {day}")
                members[day] = (name, entry)
    if len(members) != 25 or not {row[2] for row in INTERVENTIONS} <= members.keys():
        raise ValueError("Incomplete measured DAMADICS days")

    seconds = np.arange(86400)
    for day, (name, entry) in sorted(members.items()):
        with ZipFile(root / name) as archive:
            raw = archive.read(entry)
        values = np.loadtxt(raw.splitlines(), dtype=np.float64)
        if values.shape != (86400, 33) or not np.array_equal(values[:, 0], seconds):
            raise ValueError(f"Incorrect measured dimensions or time grid for {day}")
        values[~np.isfinite(values)] = np.nan
        day_sha = hashlib.sha256(raw).hexdigest()
        for address, (process, channels) in ACTUATORS.items():
            incidents = intervention_metadata(day, address)
            meta = {
                "date": day,
                "actuator": address,
                "process": process,
                "channels": [{"column_one_based": column, "tag": tag, "unit": unit} for column, tag, unit in channels],
                "sample_rate_hz": 1,
                "event_precision": "published integer sample; seconds since midnight; timezone unspecified",
                "source": SOURCE,
                "label_reference": {
                    "url": TABLE_URL,
                    "page": 5,
                    "table": address + 2,
                    "f19_note": (
                        "For actuator 2, the source states that the recorded flow is fault-free. "
                        "The fault was introduced into the flow control loop only."
                    ),
                },
                "interventions": incidents,
                "ends": {
                    str(incident["start"]): (None if incident["reported_end"] is None else incident["reported_end"] + 1)
                    for incident in incidents
                },
                "end_convention": "The published final sample is treated as inclusive; ends is exclusive.",
                "sha256": {"archive": DATA_SHA256[name], "day_member": day_sha, "data_description": doc_sha},
            }
            marks = [(incident["start"], incident["type"]) for incident in incidents]
            yield (
                f"DAMADICS-{day}-actuator-{address}",
                values[:, [column - 1 for column, _, _ in channels]],
                marks,
                meta,
            )
