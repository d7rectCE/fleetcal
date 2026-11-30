"""Check local inline Markdown links without network access or dependencies."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = [
    "README.md",
    "docs/README.md",
    "docs/method.md",
    "docs/methodology.md",
    "docs/reports/native-score-comparison.md",
    "docs/research/real-null-qualification-2026-11-30.md",
    "experiments/E147-native-library-benchmark/report/REPORT.md",
]
LINK = re.compile(r"!?\[[^\]\n]*\]\((<[^>]+>|[^)\n]+)\)")


def without_fences(text):
    result, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced:
            result.append(line)
    return "\n".join(result)


def anchors(text):
    found, counts = set(), {}
    for line in without_fences(text).splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            heading = re.sub(r"<[^>]*>", "", match[1]).lower()
            slug = "".join(c for c in heading if c.isalnum() or c in " _-").replace(" ", "-")
            n = counts.get(slug, 0)
            counts[slug] = n + 1
            found.add(f"{slug}-{n}" if n else slug)
    found.update(re.findall(r"(?:id|name)=[\"\']([^\"\']+)[\"\']", text))
    return found


def check_file(path):
    errors, checked = [], 0
    text = without_fences(path.read_text(encoding="utf-8"))
    for match in LINK.finditer(text):
        raw = match[1].strip().strip("<>")
        if ' "' in raw:
            raw = raw.split(' "', 1)[0]
        parts = urlsplit(raw)
        if parts.scheme or parts.netloc:
            continue
        checked += 1
        target = path.parent / unquote(parts.path) if parts.path else path
        if not target.exists():
            errors.append(f"{path}: missing {raw}")
        elif (
            parts.fragment
            and target.is_file()
            and target.suffix.lower() == ".md"
            and unquote(parts.fragment) not in anchors(target.read_text(encoding="utf-8"))
        ):
            errors.append(f"{path}: missing anchor {raw}")
    return checked, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", help="Markdown paths relative to repository root")
    args = parser.parse_args()
    checked, errors = 0, []
    for name in args.paths or DEFAULTS:
        count, failed = check_file(ROOT / name)
        checked += count
        errors.extend(failed)
    for error in errors:
        print(error)
    print(f"Checked {checked} local inline links; {len(errors)} errors. No HTTP requests.")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
