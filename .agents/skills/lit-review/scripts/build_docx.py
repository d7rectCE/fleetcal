"""Build a .docx from chapter.md with native Word equations and numbered references.

    uv run --no-project --with python-docx --with latex2mathml --with lxml \
        python -X utf8 build_docx.py path/to/review --out result.docx [--template base.docx]

The template supplies page setup and footer; its body is discarded.

Markdown subset:
  # H1, ## H2, ### H3          "# ВВЕДЕНИЕ" is centred; "# 1 Обзор" is left-indented
  $$ tex $$ (1)               display equation with a number
  $tex$  **bold**  *italic*
  [@key1; @key2]              citation, numbered in order of first appearance
  - item                      list item, printed with a dash
  Таблица 1.1 – caption       line before a pipe table
  ![Рисунок 1.1 – caption](file.png)
  {{bibliography}}            numbered reference list
  <!-- comment -->            removed
"""
import argparse
import csv
import html
import os
import re
from pathlib import Path

import latex2mathml.converter
from docx import Document
from docx.oxml import parse_xml
from docx.shared import Cm
from lxml import etree

W_NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XSL_CANDIDATES = [r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL",
                  r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL",
                  r"C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL"]
FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
TEXT_WIDTH = 9355
transform = None


def get_transform():
    global transform
    if transform is None:
        xsl = next((p for p in XSL_CANDIDATES if os.path.exists(p)), None)
        if not xsl:
            raise SystemExit("MML2OMML.XSL not found: Microsoft Word is needed for equations")
        transform = etree.XSLT(etree.parse(xsl))
    return transform


def omml(tex, size):
    root = etree.fromstring(latex2mathml.converter.convert(tex))
    res = get_transform()(root).getroot()
    rpr = f'<w:rPr {W_NS}><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="{size}"/></w:rPr>'
    for r in res.iter(f"{{{M_NS}}}r"):
        pos = 1 if len(r) and r[0].tag == f"{{{M_NS}}}rPr" else 0
        r.insert(pos, etree.fromstring(rpr))
    return etree.tostring(res, encoding="unicode")


def run(text, size, bold=False, italic=False):
    if not text:
        return ""
    b = "<w:b/>" if bold else '<w:b w:val="0"/>'
    i = "<w:i/>" if italic else ""
    return (f'<w:r><w:rPr>{FONT}{b}{i}<w:sz w:val="{size}"/></w:rPr>'
            f'<w:t xml:space="preserve">{html.escape(text, quote=False)}</w:t></w:r>')


class Numbering:
    def __init__(self, refs):
        self.refs, self.order = refs, []

    def number(self, key):
        if key not in self.refs:
            raise SystemExit(f"unknown citation key: {key}")
        if key not in self.order:
            self.order.append(key)
        return self.order.index(key) + 1

    def format(self, keys):
        nums = sorted({self.number(k) for k in keys})
        parts, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            if j - i >= 2:
                parts.append(f"{nums[i]}–{nums[j]}")
            else:
                parts.extend(str(n) for n in nums[i:j + 1])
            i = j + 1
        return "[" + ", ".join(parts) + "]"


INLINE = re.compile(r"(\$[^$\n]+\$|\*\*.+?\*\*|\*[^*\n]+?\*|\[@[^\]]+\])")


def inline(text, nums, size, bold=False):
    out = []
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("$") and part.endswith("$") and len(part) > 2:
            out.append(omml(part[1:-1], size))
        elif part.startswith("**"):
            out.append(inline(part[2:-2], nums, size, bold=True))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(run(part[1:-1], size, bold, italic=True))
        elif part.startswith("[@"):
            out.append(run(nums.format(re.findall(r"@([\w:.-]+)", part)), size, bold))
        else:
            out.append(run(part, size, bold))
    return "".join(out)


def para(content, jc="both", first=709, before=0, after=0, keep=False, line=360, extra=""):
    keep_xml = "<w:keepNext/>" if keep else '<w:keepNext w:val="0"/>'
    return parse_xml(f'<w:p {W_NS} xmlns:m="{M_NS}"><w:pPr>{keep_xml}{extra}'
                     f'<w:spacing w:line="{line}" w:lineRule="auto" w:before="{before}" w:after="{after}"/>'
                     f'<w:ind w:firstLine="{first}"/><w:jc w:val="{jc}"/></w:pPr>{content}</w:p>')


def table(rows, nums):
    n = len(rows[0])
    grid = "".join(f'<w:gridCol w:w="{TEXT_WIDTH // n}"/>' for _ in range(n))
    borders = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                      for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    xml = [f'<w:tbl {W_NS} xmlns:m="{M_NS}"><w:tblPr><w:tblW w:w="5000" w:type="pct"/>'
           f'<w:tblBorders>{borders}</w:tblBorders><w:tblLayout w:type="autofit"/>'
           f'<w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           f"<w:tblGrid>{grid}</w:tblGrid>"]
    for ri, row in enumerate(rows):
        head = "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" if ri == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
        xml.append(f"<w:tr>{head}")
        for cell in row:
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr><w:p><w:pPr>'
                       f'<w:spacing w:line="240" w:lineRule="auto" w:before="0" w:after="0"/>'
                       f'<w:ind w:firstLine="0"/><w:jc w:val="left"/></w:pPr>'
                       f"{inline(cell.strip(), nums, 24, bold=ri == 0)}</w:p></w:tc>")
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    return parse_xml("".join(xml))


def split_row(line):
    return re.split(r"(?<!\\)\|", line.strip().strip("|"))


def build(folder, out, template, media_root):
    with open(folder / "refs.csv", encoding="utf8", newline="") as f:
        refs = {r["key"]: r for r in csv.DictReader(f)}
    text = (folder / "chapter.md").read_text(encoding="utf8")
    text = re.sub(r"[ \t]*<!--.*?-->[ \t]*", " ", text, flags=re.S)
    text = re.sub(r"(?m)^ +| +$", "", text)
    text = re.sub(r"(?m)^(\d+\.|-) +", r"\1 ", text)
    doc = Document(str(template)) if template else Document()
    body = doc.element.body
    sect = body.sectPr
    for child in list(body):
        if child is not sect:
            body.remove(child)
    if not template:
        s = doc.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(1.5), Cm(2), Cm(2)

    nums = Numbering(refs)
    add = lambda el: sect.addprevious(el)  # noqa: E731
    lines = text.splitlines()
    i, first_h1 = 0, True
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("# "):
            title = ln[2:].strip()
            brk = "" if first_h1 else "<w:pageBreakBefore/>"
            first_h1 = False
            numbered = title[0].isdigit()
            add(para(run(title, 28, bold=True), jc="left" if numbered else "center", first=709 if numbered else 0,
                     after=240, keep=True, extra=brk))
        elif ln.startswith("## "):
            add(para(inline(ln[3:].strip(), nums, 28, bold=True), jc="left", before=240, after=120, keep=True))
        elif ln.startswith("### "):
            add(para(inline(ln[4:].strip(), nums, 28, bold=True), jc="left", before=120, keep=True))
        elif ln.startswith("$$"):
            buf = ln
            while not re.search(r"\$\$\s*(\(\S+\))?\s*$", buf[2:]) and i + 1 < len(lines):
                i += 1
                buf += " " + lines[i].strip()
            m = re.match(r"\$\$(.*)\$\$\s*(\(\S+\))?\s*$", buf, flags=re.S)
            tabs = (f'<w:tabs><w:tab w:val="center" w:pos="{TEXT_WIDTH // 2}"/>'
                    f'<w:tab w:val="right" w:pos="{TEXT_WIDTH}"/></w:tabs>')
            content = "<w:r><w:tab/></w:r>" + omml(m.group(1).strip(), 28)
            if m.group(2):
                content += "<w:r><w:tab/></w:r>" + run(m.group(2), 28)
            add(para(content, jc="left", first=0, before=120, after=120, extra=tabs))
        elif ln.startswith("![") and ln.endswith(")"):
            m = re.match(r"!\[(.*)\]\((.*)\)", ln)
            p = doc.add_paragraph()
            p.alignment = 1
            p.add_run().add_picture(str((media_root / m.group(2)).resolve()), width=Cm(15))
            p.paragraph_format.keep_with_next = True
            add(p._p)
            add(para(inline(m.group(1), nums, 28), jc="center", first=0, after=120))
        elif ln.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i].strip())
                i += 1
            rows = [split_row(r) for r in block if not re.fullmatch(r"\|[\s:|-]+\|", r)]
            add(table(rows, nums))
            add(para("", first=0, line=240))
            continue
        elif ln.startswith("- "):
            add(para(run("– ", 28) + inline(ln[2:].strip(), nums, 28)))
        elif ln.strip() == "{{bibliography}}":
            add(para(run("@@BIB@@", 28)))
        elif re.match(r"Таблица \d", ln):
            add(para(inline(ln, nums, 28), jc="left", first=0, before=120, keep=True))
        else:
            add(para(inline(ln, nums, 28)))
        i += 1

    for p in list(body.iterchildren()):
        if p.tag.endswith("}p") and "@@BIB@@" in "".join(p.itertext()):
            for n, key in enumerate(nums.order, 1):
                p.addprevious(para(run(f"{n}. {refs[key]['gost']}", 28)))
            body.remove(p)
    unused = sorted(set(refs) - set(nums.order))
    if unused:
        print("not cited, left out of the list:", unused)
    doc.save(str(out))
    print(f"saved {out}: {len(nums.order)} references")
    (folder / "ref_numbers.csv").write_text("n,key\n" + "".join(f"{n},{k}\n" for n, k in enumerate(nums.order, 1)),
                                            encoding="utf8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out", required=True)
    ap.add_argument("--template")
    a = ap.parse_args()
    folder = Path(a.folder)
    build(folder, Path(a.out), Path(a.template) if a.template else None, folder)


if __name__ == "__main__":
    main()
