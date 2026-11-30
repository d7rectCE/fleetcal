"""Acquire the compact, independently checksummed Hill of Towie release files."""

import hashlib
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

RELEASE = "22662930"
INPUT = Path(__file__).resolve().parent / "input"
FILES = {
    "README.md": (5930, "567004f1e3f81b3ad81f397272dc31b0"),
    "Hill_of_Towie_AeroUp_install_dates.csv": (629, "6145283b4d93c00b7f614143f6f27972"),
    "Hill_of_Towie_turbine_metadata.csv": (2239, "bb9673e7adb522b7e15a62f3e7ada6c8"),
    "Hill_of_Towie_alarms_description.csv": (428, "65117a1d5740da6af2653147be471692"),
    "Hill_of_Towie_data_dictionary.md": (14886, "8b34bcd19813feda5e45834763d46c0b"),
    "Hill_of_Towie_ShutdownDuration.zip": (19_834_579, "089be3c24d6fa80f2d652f244b51e470"),
}


def fetch(item):
    name, (length, expected) = item
    target = INPUT / name
    if target.is_file():
        with target.open("rb") as stream:
            if target.stat().st_size == length and hashlib.file_digest(stream, "md5").hexdigest() == expected:
                return name
    url = f"https://zenodo.org/records/{RELEASE}/files/{quote(name)}?download=1"
    with urllib.request.urlopen(url, timeout=90) as response:
        if response.status != 200:
            raise ValueError(f"{name}: expected full file, got HTTP {response.status}")
        body = response.read(length + 1)
    if len(body) != length or hashlib.md5(body).hexdigest() != expected:
        raise ValueError(f"{name}: response does not match release size and checksum")
    partial = INPUT / (name + ".part")
    partial.write_bytes(body)
    partial.replace(target)
    return name


def main():
    INPUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as executor:
        for name in executor.map(fetch, FILES.items()):
            print(f"{name}: published MD5 verified", flush=True)


if __name__ == "__main__":
    main()
