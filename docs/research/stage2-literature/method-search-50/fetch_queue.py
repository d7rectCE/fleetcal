"""Retrieve reading candidates and record the actual access depth for each one."""

import csv
import html
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "fulltext"
FIELDS = ("id", "question", "priority", "title", "access", "origin", "local", "detail")
PDF_TOOL = shutil.which("pdftotext") or "C:/Program Files/Git/mingw64/bin/pdftotext.exe"
LIMIT = 20 * 1024**2


def get(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "fleetcal academic bibliography", "Accept-Encoding": "identity"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        content = response.read(LIMIT + 1)
        if len(content) > LIMIT:
            raise ValueError("response exceeds the 20 MiB reading limit")
        return content, response.geturl()


def scrub(value):
    return html.unescape(re.sub(r"<[^>]+>", " ", value))


def title_tokens(title):
    return set(re.findall(r"[a-z0-9]{3,}", title.casefold()))


def parse_article(content, title):
    text = content.decode("utf-8", errors="replace")
    text = re.sub(r"<(script|style)\b[^>]*>[\s\S]*?</\1>", " ", text, flags=re.IGNORECASE)
    heading = re.findall(r"<h[1-3]\b[^>]*>([\s\S]*?)</h[1-3]>", text, flags=re.IGNORECASE)
    abstract_here = any("abstract" in scrub(item).casefold() for item in heading)
    token_set = title_tokens(title)
    body = " ".join(scrub(text).split())
    if not token_set or len(token_set & title_tokens(body)) < 0.70 * len(token_set):
        return "unverified_page"
    # The worker does not certify that an HTML page contains all the sections.
    return "html_for_manual_review" if abstract_here else "landing_page"


def fetch(row):
    item = {key: row[key] for key in ("id", "question", "priority", "title")}
    issues = []
    urls = tuple(dict.fromkeys(url for url in (row["full_text_candidate"], row["source"]) if url))
    for url in urls:
        try:
            content, origin = get(url)
            if content.startswith(b"%PDF"):
                pdf = CACHE / f"{row['id']}.pdf"
                extract = pdf.with_suffix(".txt")
                pdf.write_bytes(content)
                if Path(PDF_TOOL).is_file():
                    subprocess.run([PDF_TOOL, "-enc", "UTF-8", str(pdf), str(extract)], check=True, timeout=30)
                    sample = extract.read_text(encoding="utf-8")[:25000]
                    words = title_tokens(row["title"])
                    match = len(words & title_tokens(sample)) >= 0.65 * len(words)
                    if not match:
                        issues.append("PDF title differs or text has poor extraction")
                    access = "pdf_for_reading" if match else "pdf_check_identity"
                else:
                    access = "pdf_needs_extraction"
                return {**item, "access": access, "origin": origin, "local": pdf.name, "detail": " | ".join(issues)}
            access = parse_article(content, row["title"])
            if access != "unverified_page":
                page = CACHE / f"{row['id']}.html"
                page.write_bytes(content)
                return {**item, "access": access, "origin": origin, "local": page.name, "detail": " | ".join(issues)}
            issues.append("page does not identify the expected title")
        except (OSError, ValueError, subprocess.SubprocessError, urllib.error.URLError) as exc:
            issues.append(str(exc).splitlines()[0][:180])
    return {**item, "access": "needs_access_check", "origin": "", "local": "", "detail": " | ".join(issues)}


def save(status):
    partial = ROOT / "access.tmp"
    with partial.open("w", encoding="utf8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(value for _, value in sorted(status.items()))
    partial.replace(ROOT / "access.csv")


def main():
    with (ROOT / "queue.tsv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    if len(rows) != 50 or len({row["id"] for row in rows}) != 50:
        raise ValueError("expected exactly 50 distinct reading slots")
    CACHE.mkdir(exist_ok=True)
    state = {row["id"]: {key: row.get(key, "") for key in FIELDS} | {"access": "queued"} for row in rows}
    save(state)
    with ThreadPoolExecutor(max_workers=5) as executor:
        jobs = [executor.submit(fetch, row) for row in sorted(rows, key=lambda row: row["priority"])]
        for job in as_completed(jobs):
            item = job.result()
            state[item["id"]] = item
            save(state)
            print(f"{item['id']} {item['access']}", flush=True)


if __name__ == "__main__":
    main()
