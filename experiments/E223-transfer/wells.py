"""Read Petrobras 3W signals converted by the adjacent wells_fetch.py."""

import json
from collections.abc import Iterator
from pathlib import Path

import numpy as np


def _class_name(label: int) -> str:
    if label == 0:
        return "normal"
    if 1 <= label <= 9:
        return f"event_{label}"
    if 101 <= label <= 109:
        return f"transient_{label - 100}"
    raise ValueError(f"unknown 3W class {label}")


def load(root: Path) -> Iterator[tuple[str, np.ndarray, list[tuple[int, str]], dict]]:
    """Yield the full signals and changes between consecutive labeled classes."""
    converted = root / "converted"
    index_path = converted / "index.json"
    if not index_path.is_file():
        raise FileNotFoundError(f"{index_path} is missing; run wells_fetch.py to prepare the fixed 3W selection")
    for entry in json.loads(index_path.read_text(encoding="utf-8")):
        with np.load(converted / entry["file"], allow_pickle=False) as archive:
            values = archive["values"]
            meta = json.loads(archive["metadata"].item())
        name = entry["name"]
        if (
            values.dtype != np.float64
            or values.shape != (entry["rows"], len(meta["fields"]))
            or meta["name"] != name
            or meta["source_sha256"] != entry["source_sha256"]
        ):
            raise ValueError(f"inconsistent converted 3W instance: {name}")
        marks = []
        prior_label = None
        expected_start = 0
        for start, stop, label in meta["label_runs"]:
            if start != expected_start or not start < stop <= len(values):
                raise ValueError(f"inconsistent 3W label run: {name}")
            if prior_label is not None and label is not None and label != prior_label:
                marks.append((start, _class_name(label)))
            prior_label = label
            expected_start = stop
        if expected_start != len(values):
            raise ValueError(f"3W label runs do not cover signal: {name}")
        yield name, values, marks, meta
