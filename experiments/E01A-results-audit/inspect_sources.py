"""Read existing documents only; outputs are confined to this new audit directory."""

import hashlib
import json
from datetime import datetime
from pathlib import Path

import pymupdf as fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PDF_PATHS = [
    "отчеты/Обзор_литературы_испр.pdf",
    "отчеты/Отчет_проверка_методики.pdf",
    "code/docs/reports/review.pdf",
    "code/docs/reports/feasibility.pdf",
    "code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf",
]
TARGET_PAGES = {
    PDF_PATHS[0]: [7, 20, 21, 22, 24, 25, 29, 30, 31, 32, 33, 34, 35, 37, 39],
    PDF_PATHS[1]: [8, 10, 11, 14, 15, 17, 19, 20, 22, 23, 24, 25, 26, 27, 29, 32],
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    seen = {}
    inventory = []
    for rel in PDF_PATHS:
        path = ROOT / rel
        digest = sha(path)
        entry = {"path": rel, "sha256": digest, "bytes": path.stat().st_size}
        if digest in seen:
            entry["duplicate_of"] = seen[digest]
        else:
            seen[digest] = rel
            with fitz.open(path) as doc:
                entry["pages"] = len(doc)
                entry["page_index"] = [
                    {"page": i + 1, "first_lines": p.get_text().splitlines()[:5]} for i, p in enumerate(doc)
                ]
                extracted = HERE / "extracted"
                extracted.mkdir(exist_ok=True)
                entry["extracted_pages"] = TARGET_PAGES[rel]
                for number in TARGET_PAGES[rel]:
                    page = doc[number - 1]
                    (extracted / f"{digest[:12]}_p{number:02d}.txt").write_text(page.get_text(), encoding="utf-8")
                if len(doc) == 34:
                    doc[28].get_pixmap(matrix=fitz.Matrix(1.4, 1.4)).save(extracted / "feasibility_p29.png")
        inventory.append(entry)
    (HERE / "pdf_inventory.json").write_text(
        json.dumps(
            {"read_at_local": datetime.now().astimezone().isoformat(), "files": inventory}, ensure_ascii=False, indent=2
        ),
        encoding="utf-8",
    )
    for entry in inventory:
        print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    main()
