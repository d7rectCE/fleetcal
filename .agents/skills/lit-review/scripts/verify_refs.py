"""Check every row of refs.csv against Crossref, DataCite or arXiv.

A DOI that resolves is not enough: altered authors or titles pass that test,
so the title, first-author surname and year are compared too.
Results are cached in .verify_cache.json next to refs.csv.

    python -X utf8 verify_refs.py path/to/review
Exit code 1 if anything mismatches or is unresolved.
"""
import csv
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lit_tools import lookup, prefetch_arxiv  # noqa: E402

TITLE_MIN = 0.85
SKIP_TYPES = {"standard", "software", "dataset-url", "book-no-id", "web"}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^\w ]+", " ", s).split()


def title_score(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def surname(name):
    """Family name from 'Family, Given', 'Given Family' or 'Family G.'; 'et al' is ignored."""
    name = re.sub(r"\bet al\.?", "", name.strip())
    if "," in name:
        name = name.split(",")[0]
    parts = norm(name)
    while len(parts) > 1 and len(parts[-1]) <= 2:
        parts.pop()
    return parts[-1] if parts else ""


def check(row, meta):
    problems = []
    score = title_score(row["title"], meta["title"])
    if score < TITLE_MIN:
        problems.append(f"title {score:.2f}: registry says {meta['title']!r}")
    mine = [a for a in row["authors"].split(";") if a.strip()]
    theirs = meta.get("authors") or []
    if mine and theirs:
        if surname(mine[0]) != surname(theirs[0]):
            problems.append(f"first author: {surname(mine[0])} vs {surname(theirs[0])}")
        if len(mine) >= 2 and len(theirs) >= 2:
            mine_s = {surname(a) for a in mine}
            theirs_s = {surname(a) for a in theirs}
            missing = mine_s - theirs_s
            if missing:
                problems.append(f"authors not in registry: {sorted(missing)}")
    if row["year"] and meta.get("year"):
        gap = int(row["year"]) - int(meta["year"])
        # an arXiv record carries the preprint year; publication may come years later, never earlier
        late_publication = gap > 0 and not row["doi"] and row["arxiv"]
        if abs(gap) > 1 and not late_publication:
            problems.append(f"year {row['year']} vs {meta['year']}")
    return problems


def main():
    folder = Path(sys.argv[1])
    cache_path = folder / ".verify_cache.json"
    cache = json.loads(cache_path.read_text(encoding="utf8")) if cache_path.exists() else {}
    with open(folder / "refs.csv", encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    out, bad = [], 0
    prefetch_arxiv([r["arxiv"] for r in rows if r["arxiv"] and not r["doi"] and r["arxiv"] not in cache])
    for r in rows:
        ident = r["doi"] or r["arxiv"]
        if r["type"] in SKIP_TYPES and not ident:
            out.append({"key": r["key"], "result": "manual", "detail": r["url"] or "no identifier"})
            continue
        if not ident:
            out.append({"key": r["key"], "result": "NO_ID", "detail": "add a DOI, arXiv id or a skip type"})
            bad += 1
            continue
        if ident not in cache:
            try:
                cache[ident] = lookup(doi=r["doi"], arxiv=r["arxiv"])
            except (urllib.error.URLError, TimeoutError) as e:
                out.append({"key": r["key"], "result": "NETWORK", "detail": str(e)})
                bad += 1
                continue
            time.sleep(0.34)
        meta = cache[ident]
        if not meta:
            out.append({"key": r["key"], "result": "NOT_FOUND", "detail": ident})
            bad += 1
            continue
        problems = check(r, meta)
        out.append({"key": r["key"], "result": "MISMATCH" if problems else "ok", "detail": " | ".join(problems)})
        bad += bool(problems)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf8")
    with open(folder / "verify_report.csv", "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "result", "detail"])
        w.writeheader()
        w.writerows(out)
    counts = {}
    for o in out:
        counts[o["result"]] = counts.get(o["result"], 0) + 1
    print("verify:", counts)
    for o in out:
        if o["result"] not in ("ok", "manual"):
            print(f"  {o['key']}: {o['result']} {o['detail']}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
