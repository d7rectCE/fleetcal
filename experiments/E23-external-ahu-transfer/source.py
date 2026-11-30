"""Read an auditable, small numeric projection of the original Zenodo workbooks."""

import hashlib
import re
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from lxml import etree

CHECKSUMS = {
    "01": "0a8c01c505a794cb19ad1fff317215b0",
    "02": "fc0fe0368fe66440576300fc62bbbb53",
    "03": "0428232b08b7e080f22c8869c4b0757d",
    "04": "3da83a52ecea33e51a6b744b3d66d7a4",
    "05": "14e4e41dde0d0eff843868438c6d3c97",
}
ROOT = Path(__file__).resolve().parent
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
FIELDS = {
    "humidity": {"supplyairhum"},
    "fan_dps": {"dpssupfan", "dpsfan"},
    "fresh_temperature": {"freshtemp"},
    "fresh_humidity": {"freshhum"},
    "label": {"faultdetectiongroundtruth"},
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "md5").hexdigest()


def drop_node(node):
    node.clear()
    parent = node.getparent()
    while node.getprevious() is not None:
        del parent[0]


def shared_strings(book):
    if "xl/sharedStrings.xml" not in book.namelist():
        return []
    with book.open("xl/sharedStrings.xml") as stream:
        values = []
        for _, node in etree.iterparse(stream, events=("end",), tag=NS + "si"):
            values.append("".join(text.text or "" for text in node.iter(NS + "t")))
            drop_node(node)
        return values


def cell_value(cell, shared):
    value = cell.findtext(NS + "v")
    if cell.get("t") == "s" and value is not None:
        return shared[int(value)]
    if cell.get("t") == "inlineStr":
        return "".join(text.text or "" for text in cell.iter(NS + "t"))
    return value


def select_columns(header):
    normalized = {column: re.sub(r"[^a-z]", "", value.lower()) for column, value in header.items()}
    selected = {}
    for name, aliases in {"sample": {"sample"}, **FIELDS}.items():
        candidates = [column for column, key in normalized.items() if key in aliases]
        if name == "sample" and not candidates:
            continue
        if len(candidates) != 1:
            raise ValueError(f"{name}: {len(candidates)} matching columns")
        selected[name] = candidates[0]
    return selected


def projected_rows(book, sheet, shared):
    with book.open(sheet) as stream:
        rows = etree.iterparse(stream, events=("end",), tag=NS + "row")
        item = next(rows, None)
        if item is None:
            return None
        header = {
            cell.get("r").rstrip("0123456789"): value
            for cell in item[1].iterchildren(NS + "c")
            if (value := cell_value(cell, shared))
        }
        if not header:
            return None
        selected = select_columns(header)
        source = dict(zip(selected.values(), selected, strict=True))
        data = {field: [] for field in selected}
        last_row = int(item[1].get("r"))
        for _, row in rows:
            row_number = int(row.get("r"))
            if row_number <= last_row:
                raise ValueError("worksheet rows are out of order")
            if row_number > last_row + 1:
                for values in data.values():
                    values.extend([np.nan] * (row_number - last_row - 1))
            actual = {}
            for cell in row.iterchildren(NS + "c"):
                column = cell.get("r").rstrip("0123456789")
                if column in source:
                    value = cell_value(cell, shared)
                    try:
                        actual[source[column]] = float(value)
                    except (ValueError, TypeError):
                        pass
            for field, values in data.items():
                values.append(actual.get(field, np.nan))
            last_row = row_number
            drop_node(row)
    return {field: np.array(values, dtype=float) for field, values in data.items()}


def load(unit):
    workbook = ROOT / "input" / f"myData_AHU{unit}.xlsx"
    expected = CHECKSUMS[unit]
    checksum = digest(workbook)
    if checksum != expected:
        raise ValueError(f"MD5 {checksum}, expected {expected}")
    cache = workbook.with_name(f"projection-v1-{unit}-{checksum}.npz")
    if cache.exists():
        with np.load(cache) as projected:
            return dict(projected)
    with ZipFile(workbook) as book:
        shared = shared_strings(book)
        tables = []
        for sheet in book.namelist():
            if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", sheet):
                part = projected_rows(book, sheet, shared)
                if part is not None:
                    tables.append(part)
    if len(tables) != 1:
        raise ValueError(f"{len(tables)} data sheets")
    result = tables[0]
    sample = result.get("sample")
    if sample is not None and (
        not np.isfinite(sample).all() or np.any(sample != np.rint(sample)) or np.any(np.diff(sample) != 1)
    ):
        raise ValueError("explicit sample IDs are not a consecutive integer sequence")
    temporary = cache.with_suffix(".part")
    with temporary.open("wb") as stream:
        np.savez_compressed(stream, **result)
    temporary.replace(cache)
    return result
