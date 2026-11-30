"""Validate this registry against unchanged local sources, without simulation imports."""

import csv
import hashlib
import json
import re
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    snapshot = json.loads((HERE / "SOURCE_SNAPSHOT.json").read_text(encoding="utf-8"))
    sources = snapshot["files"]
    for rel, meta in sources.items():
        assert digest(ROOT / rel) == meta["sha256"], f"Source changed: {rel}"
    claims = list(csv.DictReader((HERE / "claims.csv").open(encoding="utf-8-sig")))
    assert (HERE / "claims.csv").read_bytes().startswith(b"\xef\xbb\xbf")
    assert len(claims) == 35 and len({c["claim_id"] for c in claims}) == 35
    assert all(all(value for value in c.values()) for c in claims)
    evidence = json.loads((HERE / "evidence.json").read_text(encoding="utf-8"))
    pdf_meta = json.loads((HERE / "pdf_inventory.json").read_text(encoding="utf-8"))["files"]
    pdf_pages = {}
    for entry in pdf_meta:
        assert digest(ROOT / entry["path"]) == entry["sha256"]
        if "duplicate_of" in entry:
            assert digest(ROOT / entry["duplicate_of"]) == entry["sha256"]
            continue
        with pymupdf.open(ROOT / entry["path"]) as document:
            for page in entry["extracted_pages"]:
                original = document[page - 1].get_text()
                extracted = (HERE / "extracted" / f"{entry['sha256'][:12]}_p{page:02d}.txt").read_text(encoding="utf-8")
                assert original == extracted
                pdf_pages[(entry["path"], page)] = " ".join(original.split())

    def validate_quote(entry):
        if entry["locator"].startswith("PDF"):
            page = int(entry["locator"].split()[-1])
            assert entry["quote"] in pdf_pages[(entry["path"], page)]
        else:
            line = int(entry["locator"].split()[-1])
            assert (ROOT / entry["path"]).read_text(encoding="utf-8-sig").splitlines()[line - 1] == entry["quote"]

    csv_cache = {}
    csv_rows = 0
    for entry in evidence.values():
        if entry["kind"] == "document_or_implementation":
            validate_quote(entry)
        elif entry["kind"] == "csv":
            seen = set()
            for selected in entry["selected"]:
                rel = selected["path"]
                if rel not in csv_cache:
                    csv_cache[rel] = list(csv.DictReader((ROOT / rel).open(encoding="utf-8-sig")))
                row = csv_cache[rel][selected["csv_line"] - 2]
                assert row == selected["row"], (rel, selected["csv_line"])
                key = tuple(
                    row.get(k)
                    for k in [
                        "config",
                        "base",
                        "scene",
                        "cohort",
                        "variant",
                        "variant_a",
                        "variant_b",
                        "method",
                        "detector",
                        "q",
                        "nominal_budget",
                    ]
                )
                assert key not in seen, (rel, key)
                seen.add(key)
                if row.get("count") and row.get("rate") and row.get("n"):
                    assert abs(float(row["count"]) / int(row["n"]) - float(row["rate"])) < 1e-12
                csv_rows += 1
        else:
            assert entry["kind"] == "targeted_raw_aggregation"
            assert all(rel in sources and (ROOT / rel).is_file() for rel in entry["files"])
            for row in entry["values"]:
                if "rate" in row:
                    assert row["count"] / row["N"] == row["rate"]
                    assert row["CI95_Wilson"][0] <= row["rate"] <= row["CI95_Wilson"][1]
    for c in claims:
        validate_quote(c)
        ids = json.loads(c["evidence_ids"])
        assert json.loads(c["evidence_details"]) == {e: evidence[e] for e in ids}
        assert all((ROOT / p).is_file() for p in json.loads(c["affected_documents"]))
    for path in [HERE / "README.md", HERE / "MAPPING.md", HERE / "claims.csv"]:
        content = path.read_text(encoding="utf-8-sig")
        assert "???" not in content and "\ufffd" not in content, path
        if path.name == "README.md":
            for link in re.findall(r"\]\(([^)]+)\)", content):
                target = path.parent / link.split("#")[0]
                if target != HERE / "validation.json":
                    assert target.exists(), (path, link)
    # Specific contrasts guard against accidental selection of only the control arm.
    k = evidence["K_partial"]["selected"]
    assert len(k) == 6 and {x["row"]["variant"] for x in k} == {"raw", "pca_fixed"}
    assert evidence["old_level"]["values"][-1]["count"] == 23
    assert [r["count"] for r in evidence["old_tolerance"]["values"]] == [198, 663]
    summary = {
        "validation_passed": True,
        "claims": len(claims),
        "source_files": len(sources),
        "raw_files_targeted": sum(rel.endswith(".npz") for rel in sources),
        "documents_and_numeric_artifacts": sum(not rel.endswith(".npz") for rel in sources),
        "csv_evidence_rows": csv_rows,
        "pdf_paths": len(pdf_meta),
        "unique_pdf_contents": len({p["sha256"] for p in pdf_meta}),
        "pdf_pages_checked": len(pdf_pages),
        "all_quotes_and_local_paths_verified": True,
        "source_hashes_unchanged": True,
        "claims_utf8_bom": True,
        "simulation_calls": 0,
        "independent_acceptance": False,
        "limitations": [
            "No full repeat of old payload audits",
            "No new primary-literature reading or web search",
            "No mentor approval inferred",
            "No new software tests or simulation runs",
        ],
    }
    (HERE / "validation.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    assert (HERE / "validation.json").is_file()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
