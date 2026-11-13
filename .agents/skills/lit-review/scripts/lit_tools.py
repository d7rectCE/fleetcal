"""Scholarly data helpers for /lit-review. Stdlib only.

Run with UTF-8 mode on Windows:  python -X utf8 lit_tools.py <command> ...

  counts  publications per year for a topic, with normalisation
  search  find candidate papers (OpenAlex)
  citing  forward snowballing: works citing a given work
  lookup  metadata for one DOI or arXiv id
  fetch   download an arXiv/open-access PDF and extract text
  fill    fill empty metadata columns and the gost column of refs.csv
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = "lit-review-skill/1.0 (mailto:{})".format(os.environ.get("LIT_EMAIL", "anonymous@example.org"))
OPENALEX = "https://api.openalex.org"
REF_FIELDS = ["key", "type", "authors", "title", "venue", "year", "volume", "issue", "pages", "doi", "arxiv", "url",
              "status", "read_depth", "cluster", "gost"]


def get(url, retries=4, accept=None, first_delay=1.0):
    """GET with backoff on 429 and transient errors."""
    headers = {"User-Agent": UA}
    if accept:
        headers["Accept"] = accept
    key = os.environ.get("OPENALEX_API_KEY")
    if key and url.startswith(OPENALEX):
        url += ("&" if "?" in url else "?") + "api_key=" + key
    delay = first_delay
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            raise
        except urllib.error.URLError:
            if attempt == retries - 1:
                raise
            time.sleep(delay)
            delay *= 2
    raise RuntimeError("unreachable")


def get_json(url, **kw):
    return json.loads(get(url, **kw).decode("utf8"))


def group_by_year(filters):
    url = f"{OPENALEX}/works?filter={urllib.parse.quote(filters, safe=':,|')}&group_by=publication_year&per_page=200"
    data = get_json(url)
    return {int(g["key"]): g["count"] for g in data["group_by"] if str(g["key"]).isdigit()}


def phrase(q):
    """Force a phrase search: shells strip quotes, and an unquoted query matches the words separately."""
    q = q.strip().strip('"')
    return f'"{q}"'


def cmd_counts(a):
    span = f"publication_year:{a.start}-{a.end}"
    extra = f",type:{a.type}" if a.type else ""
    series = {}
    for spec in a.query:
        label, _, q = spec.rpartition("=")
        label = label or q
        series[label] = group_by_year(f"title_and_abstract.search:{phrase(q)},{span}{extra}")
        time.sleep(0.3)
    total = group_by_year(span + extra)
    control = group_by_year(f"title_and_abstract.search:{phrase(a.control)},{span}{extra}") if a.control else {}
    fields = ["year", *series, "total", *[f"{s}_per100k" for s in series]]
    if control:
        fields += ["control", *[f"{s}_per_control_pct" for s in series]]
    rows = []
    for y in range(a.start, a.end + 1):
        row = {"year": y, "total": total.get(y, 0)}
        for s, c in series.items():
            n = c.get(y, 0)
            row[s] = n
            row[f"{s}_per100k"] = round(n / total[y] * 1e5, 2) if total.get(y) else ""
            if control:
                row[f"{s}_per_control_pct"] = round(n / control[y] * 100, 3) if control.get(y) else ""
        if control:
            row["control"] = control.get(y, 0)
        rows.append(row)
    out = open(a.out, "w", newline="", encoding="utf8") if a.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
    if a.out:
        out.close()
        print(f"saved {a.out}; query date {time.strftime('%Y-%m-%d')}; the current year is partial")


def abstract(inv):
    if not inv:
        return ""
    words = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in words)


def work_row(w):
    loc = (w.get("primary_location") or {}).get("source") or {}
    return {"id": w["id"].rsplit("/", 1)[-1], "year": w.get("publication_year"), "cited": w.get("cited_by_count"),
            "type": w.get("type"), "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
            "title": w.get("title"), "venue": loc.get("display_name"),
            "authors": "; ".join(x["author"]["display_name"] for x in w.get("authorships", [])[:6])}


def print_rows(rows, out):
    if out:
        with open(out, "w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["id"])
            w.writeheader()
            w.writerows(rows)
        print(f"saved {len(rows)} rows to {out}")
    else:
        for r in rows:
            print(json.dumps(r, ensure_ascii=False))


def cmd_search(a):
    f = f"title_and_abstract.search:{phrase(a.query)},publication_year:{a.start}-{a.end}"
    url = f"{OPENALEX}/works?filter={urllib.parse.quote(f, safe=':,|')}&sort={a.sort}&per_page={a.n}"
    print_rows([work_row(w) for w in get_json(url)["results"]], a.out)


def cmd_citing(a):
    wid = a.work
    if wid.startswith("10."):
        wid = get_json(f"{OPENALEX}/works/doi:{wid}?select=id")["id"].rsplit("/", 1)[-1]
    url = f"{OPENALEX}/works?filter=cites:{wid}&sort=publication_date:desc&per_page={a.n}"
    print_rows([work_row(w) for w in get_json(url)["results"]], a.out)


ARXIV_NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
_arxiv_cache = {}


def clean_arxiv(aid):
    return re.sub(r"v\d+$", "", re.sub(r"^arxiv:", "", aid.strip(), flags=re.I))


def parse_arxiv_entry(entry):
    ns = ARXIV_NS
    jr = entry.find("x:journal_ref", ns)
    doi = entry.find("x:doi", ns)
    return {"title": " ".join(entry.find("a:title", ns).text.split()),
            "authors": [a.find("a:name", ns).text for a in entry.findall("a:author", ns)],
            "year": int(entry.find("a:published", ns).text[:4]),
            "updated": entry.find("a:updated", ns).text[:10],
            "journal_ref": jr.text if jr is not None else "", "doi": doi.text if doi is not None else ""}


def prefetch_arxiv(ids, chunk=40):
    """Load many ids in one request each; arXiv throttles individual calls hard."""
    todo = sorted({clean_arxiv(i) for i in ids if i} - set(_arxiv_cache))
    for start in range(0, len(todo), chunk):
        part = todo[start:start + chunk]
        url = ("https://export.arxiv.org/api/query?max_results=" + str(len(part)) + "&id_list="
               + ",".join(urllib.parse.quote(i) for i in part))
        raw = get(url, retries=6, first_delay=10.0)
        for entry in ET.fromstring(raw).findall("a:entry", ARXIV_NS):
            eid = entry.find("a:id", ARXIV_NS).text
            if entry.find("a:title", ARXIV_NS) is None or "/abs/" not in eid:
                continue
            _arxiv_cache[clean_arxiv(eid.split("/abs/")[1])] = parse_arxiv_entry(entry)
        time.sleep(3.5)
    for i in todo:
        _arxiv_cache.setdefault(i, None)


def arxiv_meta(aid):
    aid = clean_arxiv(aid)
    if aid not in _arxiv_cache:
        prefetch_arxiv([aid])
    return _arxiv_cache[aid]


def crossref_meta(doi):
    try:
        m = get_json(f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}")["message"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    parts = (m.get("published-print") or m.get("issued") or {}).get("date-parts") or [[None]]
    return {"title": (m.get("title") or [""])[0],
            "authors": [" ".join(x for x in (p.get("given"), p.get("family")) if x) or p.get("name", "")
                        for p in m.get("author", [])],
            "year": parts[0][0], "venue": (m.get("container-title") or [""])[0], "volume": m.get("volume", ""),
            "issue": m.get("issue", ""), "pages": m.get("page", ""), "type": m.get("type", "")}


def datacite_meta(doi):
    try:
        d = get_json(f"https://api.datacite.org/dois/{urllib.parse.quote(doi, safe='/')}")["data"]["attributes"]
    except urllib.error.HTTPError:
        return None
    return {"title": (d.get("titles") or [{}])[0].get("title", ""),
            "authors": [c.get("name", "") for c in d.get("creators", [])],
            "year": d.get("publicationYear"), "venue": d.get("publisher", ""), "type": "dataset"}


def lookup(doi="", arxiv=""):
    if doi:
        meta = crossref_meta(doi) or datacite_meta(doi)
        if meta:
            return meta
    return arxiv_meta(arxiv) if arxiv else None


def cmd_lookup(a):
    s = a.id.strip()
    meta = lookup(doi=s) if s.startswith("10.") else lookup(arxiv=s)
    print(json.dumps(meta, ensure_ascii=False, indent=1) if meta else "NOT FOUND")
    sys.exit(0 if meta else 1)


def pdf_to_text(pdf, txt):
    if not shutil.which("pdftotext"):
        sys.exit("pdftotext not on PATH; use: uv run --no-project --with pypdf python -c ... to extract text")
    subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(txt)], check=True)


def cmd_fetch(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pid = re.sub(r"[^\w.-]+", "_", a.id)
    txt = out / f"{pid}.txt"
    if txt.exists() and txt.stat().st_size > 2000:
        print(f"cached {txt} ({txt.stat().st_size} bytes)")
        return
    if a.id.startswith("10."):
        email = os.environ.get("LIT_EMAIL")
        if not email:
            sys.exit("set LIT_EMAIL to use Unpaywall for DOI fetches, or pass --url")
        info = get_json(f"https://api.unpaywall.org/v2/{a.id}?email={email}")
        best = info.get("best_oa_location") or {}
        url = a.url or best.get("url_for_pdf")
        if not url:
            sys.exit(f"no open-access PDF for {a.id}")
    else:
        url = a.url or f"https://arxiv.org/pdf/{a.id}"
    pdf = out / f"{pid}.pdf"
    pdf.write_bytes(get(url))
    if pdf.read_bytes()[:4] != b"%PDF":
        pdf.unlink()
        sys.exit(f"not a PDF: {url}")
    pdf_to_text(pdf, txt)
    print(f"saved {txt} ({txt.stat().st_size} bytes)")


def initials(given):
    return " ".join(p[0] + "." for p in re.split(r"[\s-]+", given) if p)


def split_name(name):
    """Return (family, initials) from 'Given Family' or 'Family, Given'."""
    if "," in name:
        fam, given = [x.strip() for x in name.split(",", 1)]
    else:
        bits = name.split()
        fam, given = (bits[-1], " ".join(bits[:-1])) if len(bits) > 1 else (name, "")
    return fam, initials(given)


def fmt_gost(r, access_date):
    """Reference in the style of ГОСТ Р 7.0.100-2018."""
    names = [split_name(n) for n in r["authors"].split(";") if n.strip()]
    head = ", ".join(f"{f} {i}".strip() for f, i in names[:3])
    resp = ", ".join(f"{i} {f}".strip() for f, i in names[:3])
    if len(names) > 3:
        head += " [et al.]"
        resp += " [et al.]"
    title = r["title"].rstrip(". ")
    if r["status"] == "preprint":
        title += " : preprint"
    s = f"{head}. {title}" if names else title
    if names:
        s += f" / {resp}"
    tail = []
    if r["venue"]:
        s += f" // {r['venue'].rstrip('.')}"
    if r["year"]:
        tail.append(str(r["year"]))
    if r["volume"]:
        tail.append(f"Vol. {r['volume']}" + (f", No. {r['issue']}" if r["issue"] else ""))
    elif r["issue"]:
        tail.append(f"No. {r['issue']}")
    if r["pages"]:
        tail.append(f"P. {r['pages'].replace('-', '–')}")
    if r["doi"]:
        tail.append(f"DOI: {r['doi']}")
    if r["arxiv"]:
        tail.append(f"arXiv:{r['arxiv']}")
    if r["url"] and not r["doi"]:
        tail.append(f"URL: {r['url']} (дата обращения: {access_date})")
    return (s + ". – " + ". – ".join(tail) + ".").replace("..", ".")


def cmd_fill(a):
    path = Path(a.refs)
    with open(path, encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in REF_FIELDS:
            r.setdefault(k, "")
    prefetch_arxiv([r["arxiv"] for r in rows if r["arxiv"] and not r["doi"]])
    for r in rows:
        if (r["doi"] or r["arxiv"]) and not (r["title"] and r["authors"] and r["year"]):
            try:
                meta = lookup(doi=r["doi"], arxiv=r["arxiv"])
            except (urllib.error.URLError, TimeoutError) as e:
                print(f"SKIPPED {r['key']}: {e}")
                continue
            time.sleep(0.34)
            if not meta:
                print(f"NOT FOUND: {r['key']}")
                continue
            r["title"] = r["title"] or meta["title"]
            r["authors"] = r["authors"] or "; ".join(meta["authors"])
            r["year"] = r["year"] or meta["year"]
            for k in ("venue", "volume", "issue", "pages"):
                r[k] = r[k] or meta.get(k, "") or ""
            r["doi"] = r["doi"] or meta.get("doi", "")
        if not r["gost"] and r["title"]:
            r["gost"] = fmt_gost(r, a.date)
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REF_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"updated {len(rows)} rows in {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("counts")
    p.add_argument("--query", action="append", required=True, help='label="phrase" or "phrase"; quote phrases')
    p.add_argument("--control", help='reference term, e.g. \'"machine learning"\'')
    p.add_argument("--start", type=int, default=2010)
    p.add_argument("--end", type=int, default=int(time.strftime("%Y")))
    p.add_argument("--type", default="", help="e.g. article")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_counts)
    p = sub.add_parser("search")
    p.add_argument("--query", required=True)
    p.add_argument("--start", type=int, default=2024)
    p.add_argument("--end", type=int, default=int(time.strftime("%Y")))
    p.add_argument("--sort", default="cited_by_count:desc")
    p.add_argument("-n", type=int, default=50)
    p.add_argument("--out")
    p.set_defaults(fn=cmd_search)
    p = sub.add_parser("citing")
    p.add_argument("work", help="DOI or OpenAlex id")
    p.add_argument("-n", type=int, default=50)
    p.add_argument("--out")
    p.set_defaults(fn=cmd_citing)
    p = sub.add_parser("lookup")
    p.add_argument("id")
    p.set_defaults(fn=cmd_lookup)
    p = sub.add_parser("fetch")
    p.add_argument("id", help="arXiv id or DOI")
    p.add_argument("--out", required=True)
    p.add_argument("--url", help="direct PDF url")
    p.set_defaults(fn=cmd_fetch)
    p = sub.add_parser("fill")
    p.add_argument("--refs", required=True)
    p.add_argument("--date", default=time.strftime("%d.%m.%Y"))
    p.set_defaults(fn=cmd_fill)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
