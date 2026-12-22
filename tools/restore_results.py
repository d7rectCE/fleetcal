"""Restore selected arrays from the pinned FleetCal experiment snapshot; never replace existing results."""

import argparse
import csv
import hashlib
import re
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "experiments/archives"
URL = "https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/"


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise SystemExit(f"SHA-256 mismatch; check {path}. Existing results will not be overwritten.")


def restore(root, ids, local=None, check=False):
    archives = {name: h for h, name in (line.split() for line in (MANIFEST / "SHA256SUMS").read_text().splitlines())}
    selected = defaultdict(dict)
    found = set()
    with (MANIFEST / "arrays.tsv").open(encoding="ascii", newline="") as manifest:
        for row in csv.DictReader(manifest, delimiter="\t"):
            name, path = row["archive"], row["path"]
            if not re.fullmatch(r"fleetcal-[\w-]+\.zip", name) or name not in archives:
                raise SystemExit(f"Unknown archive: {name}")
            if not re.fullmatch(r"experiments/E\d+[A-Z]*-[\w-]+/results/[\w./-]+\.np[yz]", path):
                raise SystemExit(f"Unexpected path: {path}")
            code = path.split("/")[1].split("-")[0]
            if ids and code not in ids:
                continue
            found.add(code)
            target = root / path
            if ".." in target.parts or target.resolve() != target:
                raise SystemExit(f"Unsafe output path: {target}")
            selected[name][path] = row["sha256"]
    if ids - found:
        raise SystemExit(f"Not in this release: {sorted(ids - found)}. See experiments/CATALOG.md.")
    for name, members in selected.items():
        missing = {}
        for path, digest in members.items():
            if (root / path).exists():
                verify(root / path, digest)
            else:
                missing[path] = digest
        if missing and check:
            raise SystemExit(f"Missing: {next(iter(missing))}")
        if missing:
            print(f"{name}: restoring {len(missing)} files", flush=True)
            with tempfile.TemporaryDirectory() as tmp:
                archive = (local or Path(tmp)) / name
                if local is None:
                    with urlopen(URL + name, timeout=120) as src, archive.open("xb") as out:
                        shutil.copyfileobj(src, out)
                verify(archive, archives[name])
                with ZipFile(archive) as z:
                    for path, digest in missing.items():
                        dest = root / path
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
                            candidate = Path(stage) / "verified"
                            with z.open(path) as src, candidate.open("xb") as out:
                                shutil.copyfileobj(src, out)
                            verify(candidate, digest)
                            dest.hardlink_to(candidate)
    print(f"OK: {sum(map(len, selected.values()))} arrays in {len(found)} series")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", nargs="*", help="Series IDs, e.g. E155B E157")
    parser.add_argument("--all", action="store_true", help="Restore all release arrays")
    parser.add_argument("--check", action="store_true", help="Only verify files already on disk")
    parser.add_argument("--local", type=Path, help="Use ZIP files in this directory instead of GitHub")
    args = parser.parse_args()
    if bool(args.series) == args.all:
        parser.error("Choose either one or more series IDs or --all")
    restore(ROOT, {code.upper() for code in args.series}, args.local, args.check)
