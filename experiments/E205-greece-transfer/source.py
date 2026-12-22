"""Verify and project the public XLSX without loading whole worksheets."""

import hashlib
import math
import re
from collections import Counter
from datetime import datetime, timedelta
from zipfile import ZipFile

import numpy as np
from lxml import etree

ADDRESSES = tuple(f"WT{i:02}" for i in range(1, 11))
HOUR = timedelta(hours=1)
HORIZON = 720
START = datetime(2020, 1, 1)
FIT_END = datetime(2020, 2, 15)
MARCH = datetime(2020, 3, 1)
TEST_START = datetime(2020, 4, 1)
TEST_END = TEST_START + 3 * HORIZON * HOUR
SOURCE_SHA256 = "f5e451b72aa9ee5422cd40ce27a977dc65b17b60aab28c2aa056d82261720426"
SOURCE_MD5 = "a586c4d972bc4804a8de29c75870905e"
TECHNICAL = {102, 879, 604, 620, 942}
SCADA = ("Timestamp", "Ambient WindSpeed Avg. [m/s]", "Grid Production Power Avg. [W]")
LOG = ("Code", "Detected", "Reset/Run", "Duration", "Event type")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
COLUMN = re.compile(r"[A-Z]+")
HOUR_COLUMNS = (
    "address",
    "block",
    "hour",
    "start",
    "close",
    "wind_m_s",
    "power_w",
    "lag_wind_m_s",
    "lag_power_w",
    "forecast_w",
    "loss",
    "reference",
)
EVENT_COLUMNS = ("address", "start", "end", "codes", "records", "source_rows")
LOG_AUDIT_COLUMNS = (
    "address",
    "sheet",
    "row",
    "code",
    "event_type",
    "detected_source",
    "reset_source",
    "duration_source",
    "start",
    "end",
    "disposition",
)


def verify_source(path):
    with path.open("rb") as stream:
        md5, sha = hashlib.md5(usedforsecurity=False), hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            md5.update(chunk)
            sha.update(chunk)
    if path.stat().st_size != 180707378 or md5.hexdigest() != SOURCE_MD5 or sha.hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Original workbook does not match the preregistered checksums: {path}")


def xml_elements(stream, name):
    for _, node in etree.iterparse(stream, tag=NS + name, resolve_entities=False, no_network=True):
        yield node
        node.clear()
        while node.getprevious() is not None:
            del node.getparent()[0]


class Workbook:
    def __init__(self, book):
        self.book = book
        self.strings = []
        root = etree.fromstring(book.read("xl/workbook.xml"))
        relationships = etree.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        targets = {elem.get("Id"): elem.get("Target") for elem in relationships}
        self.paths = {}
        for sheet in root.iter(NS + "sheet"):
            target = targets[sheet.get(REL)]
            self.paths[sheet.get("name")] = target.lstrip("/") if target.startswith("/") else "xl/" + target
        settings = root.find(NS + "workbookPr")
        date1904 = settings is not None and settings.get("date1904") in ("1", "true")
        self.origin = datetime(1904, 1, 1) if date1904 else datetime(1899, 12, 30)

    def __enter__(self):
        self.shared_file = self.book.open("xl/sharedStrings.xml")
        self.shared = xml_elements(self.shared_file, "si")
        return self

    def __exit__(self, *_):
        self.shared.close()
        self.shared_file.close()

    def cell(self, cell):
        if cell is None:
            return None
        kind = cell.get("t")
        value = cell.findtext(NS + "v")
        if kind == "s":
            index = int(value)
            while len(self.strings) <= index:
                self.strings.append("".join(t.text or "" for t in next(self.shared).iter(NS + "t")))
            return self.strings[index]
        if kind == "inlineStr":
            return "".join(t.text or "" for t in cell.iter(NS + "t"))
        if kind == "e" or value is None:
            return None
        return float(value) if kind in (None, "n") else value

    def rows(self, name, headers):
        with self.book.open(self.paths[name]) as stream:
            rows = xml_elements(stream, "row")
            first = next(rows)
            by_label = {self.cell(cell): COLUMN.match(cell.attrib["r"])[0] for cell in first.iterchildren(NS + "c")}
            columns = tuple(by_label[header] for header in headers)
            for row in rows:
                row_number = row.attrib["r"]
                yield row_number, tuple(self.cell(row.find(f"{NS}c[@r='{column}{row_number}']")) for column in columns)

    def timestamp(self, value):
        if value is None or value == "":
            return None
        if isinstance(value, float):
            return self.origin + timedelta(seconds=round(86400 * value))
        clock = datetime.fromisoformat(value.strip())
        if clock.tzinfo is not None:
            raise ValueError("Unexpected timezone in workbook: keep the original clock semantics")
        return clock


def numeric(value):
    if value is None or value == "":
        return None
    try:
        result = float(value)
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def hours(book, address, stop, early_only):
    by_time = {}
    previous = None
    stats = Counter()
    for row, (time, wind, power) in book.rows(f"{address}_data.csv", SCADA):
        clock = book.timestamp(time)
        if clock is None:
            stats["no_timestamp"] += 1
            continue
        if not (START <= clock < datetime(2020, 7, 1)):
            raise ValueError(f"{address} row {row}: time outside published range")
        if early_only and previous is not None and clock < previous:
            raise RuntimeError(f"{address} row {row}: pilot timestamps unexpectedly unsorted")
        previous = clock
        if clock >= stop:
            if early_only:
                break
            continue
        if clock in by_time:
            stats["duplicate_rows"] += 1
        slots = by_time.setdefault(clock, (set(), set()))
        wind = numeric(wind)
        power = numeric(power)
        if wind is not None and wind >= 0:
            slots[0].add(wind)
        if power is not None:
            slots[1].add(power)
    size = int((stop - START) / HOUR)
    grouped = [[[], []] for _ in range(size)]
    for clock, channels in sorted(by_time.items()):
        group = grouped[(clock - START) // HOUR]
        for key, values in enumerate(channels):
            if len(values) == 1:
                group[key].append(next(iter(values)))
            elif len(values) > 1:
                stats[("conflicting_wind", "conflicting_power")[key]] += 1
    matrix = np.full((size, 2), np.nan)
    for index, group in enumerate(grouped):
        for channel, values in enumerate(group):
            if len(values) >= 3:
                matrix[index, channel] = math.fsum(values) / len(values)
    return matrix, dict(stats)


def optional(value):
    return float(value) if np.isfinite(value) else None


def fit_hours(matrix, address, parser_diagnostics):
    wind, power = matrix.T
    lag_wind = np.r_[np.nan, wind[:-1]]
    lag_power = np.r_[np.nan, power[:-1]]
    features = np.column_stack((np.ones(len(power)), lag_power / 1000, lag_wind, lag_wind**2, lag_wind**3))
    available = np.isfinite(features).all(axis=1)
    pairs = available & np.isfinite(power)
    index = np.arange(len(power))
    first = (FIT_END - START) // HOUR
    second = (MARCH - START) // HOUR
    fit = pairs & (index < first)
    validation = pairs & (index >= first) & (index < second)
    info = {"fit_n": int(fit.sum()), "validation_n": int(validation.sum()), "parser": parser_diagnostics}
    forecast = np.full_like(power, np.nan)
    loss = np.full_like(power, np.nan)
    if fit.sum() >= 500 and validation.sum() >= 168:
        coef, _, rank, _ = np.linalg.lstsq(features[fit], power[fit], rcond=None)
        info["rank"] = int(rank)
        forecast[available] = features[available] @ coef
        errors = np.abs(forecast - power)
        scale = np.quantile(errors[validation], 0.95, method="linear")
        info.update(
            {
                "q95_w": optional(scale),
                "coefficients": coef.tolist(),
                "validation_mae_w": float(errors[validation].mean()),
                "validation_persistence_mae_w": float(np.abs(lag_power - power)[validation].mean()),
                "validation_clipped": int(np.count_nonzero(errors[validation] > scale)),
            }
        )
        if rank == features.shape[1] and np.isfinite(scale) and scale > 0:
            loss = np.minimum(1, errors / scale)
    if not np.isfinite(loss[:second]).any():
        info["unavailable"] = True
        forecast.fill(np.nan)
    march_end = (TEST_START - START) // HOUR
    ref_indices = set(np.flatnonzero(np.isfinite(loss[second:march_end]))[:HORIZON] + second)
    info["reference_n"] = len(ref_indices)
    result = []
    for i in range(second, len(power)):
        clock = START + i * HOUR
        block, step = divmod(i - march_end, HORIZON) if i >= march_end else (-1, i - second)
        result.append(
            dict(
                zip(
                    HOUR_COLUMNS,
                    (
                        address,
                        block + 1,
                        step + 1,
                        clock.isoformat(),
                        (clock + HOUR).isoformat(),
                        optional(wind[i]),
                        optional(power[i]),
                        optional(lag_wind[i]),
                        optional(lag_power[i]),
                        optional(forecast[i]),
                        optional(loss[i]),
                        int(i in ref_indices),
                    ),
                    strict=True,
                )
            )
        )
    return result, info


def extract_hours(path, pilot=False):
    actions = ADDRESSES[:3] if pilot else ADDRESSES
    stop = MARCH if pilot else TEST_END
    with ZipFile(path) as book, Workbook(book) as source:
        rows, metadata = [], {}
        for address in actions:
            matrix, diagnostics = hours(source, address, stop, early_only=pilot)
            address_rows, info = fit_hours(matrix, address, diagnostics)
            rows.extend(address_rows)
            metadata[address] = info
    return rows, metadata


def duration(value):
    if isinstance(value, float):
        return timedelta(days=value)
    if isinstance(value, str) and re.fullmatch(r"\d+:\d\d:\d\d(?:\.\d+)?", value.strip()):
        hr, minute, second = map(float, value.split(":"))
        return timedelta(hours=hr, minutes=minute, seconds=second)
    return timedelta(0)


def reset_timestamp(book, value, stats):
    try:
        return book.timestamp(value)
    except ValueError:
        if not isinstance(value, str):
            raise
        for pattern in ("%m/%d/%Y %I:%M:%S.%f %p", "%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %I:%M %p"):
            try:
                stamp = datetime.strptime(value.strip(), pattern)
            except ValueError:
                continue
            stats["reset_am_pm"] += 1
            stats["reset_minute_precision"] += int(pattern == "%m/%d/%Y %I:%M %p")
            return stamp
        raise


def extract_events(path):
    result, metadata, audit = [], {}, []
    with ZipFile(path) as book, Workbook(book) as source:
        for address in ADDRESSES:
            selected = []
            stats = Counter()
            sheet = f"{address}_logs.csv"
            for row, (code, detected, reset, elapsed, kind) in source.rows(sheet, LOG):
                code = numeric(code)
                if str(kind).strip().upper() not in ("A", "ALARM LOG (A)"):
                    continue
                stats["alarm_rows"] += 1
                if code not in TECHNICAL:
                    continue
                stats["selected"] += 1
                reason = "reset"
                begin = end = None
                try:
                    begin = source.timestamp(detected)
                    end = reset_timestamp(source, reset, stats)
                    if begin is not None and end is None:
                        end = begin + duration(elapsed)
                        stats["duration_fallback"] += int(end > begin)
                        reason = "duration"
                except (ValueError, OverflowError):
                    reason = "unparseable_clock"
                if begin is None or end is None or end <= begin:
                    stats["unresolved"] += 1
                    if reason != "unparseable_clock":
                        reason = "unresolved_bounds"
                else:
                    selected.append((begin, end, int(code), int(row)))
                audit.append(
                    dict(
                        zip(
                            LOG_AUDIT_COLUMNS,
                            (
                                address,
                                sheet,
                                row,
                                int(code),
                                kind,
                                detected,
                                reset,
                                elapsed,
                                begin.isoformat() if begin is not None else None,
                                end.isoformat() if end is not None else None,
                                reason,
                            ),
                            strict=True,
                        )
                    )
                )
            merged = []
            for begin, end, code, row in sorted(selected):
                if merged and begin <= merged[-1][1]:
                    previous, previous_end, codes, member_rows = merged[-1]
                    merged[-1] = (previous, max(previous_end, end), codes | {code}, [*member_rows, row])
                else:
                    merged.append((begin, end, {code}, [row]))
            for begin, end, codes, member_rows in merged:
                result.append(
                    dict(
                        zip(
                            EVENT_COLUMNS,
                            (
                                address,
                                begin.isoformat(),
                                end.isoformat(),
                                "|".join(map(str, sorted(codes))),
                                len(member_rows),
                                "|".join(map(str, sorted(member_rows))),
                            ),
                            strict=True,
                        )
                    )
                )
            stats["merged"] = len(merged)
            metadata[address] = dict(stats)
    return result, metadata, audit
