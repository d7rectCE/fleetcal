"""Fast offline checks of a review folder (chapter.md, refs.csv, evidence.csv, trace.json).

    python -X utf8 check_review.py path/to/review     full report, exit 1 on errors
    python -X utf8 check_review.py --hook             PostToolUse hook: reads the tool call
                                                      from stdin, exit 2 on errors
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

WATCHED = {"chapter.md", "refs.csv", "evidence.csv", "trace.json"}
CITE = re.compile(r"\[(@[^\]]+)\]")
KEY = re.compile(r"@([\w:.-]+)")
NUM = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?(?![\w])")
PLACEHOLDER = re.compile(r"TODO|TBD|XXX|\?\?\?|<[^>\n]{2,40}>|заполнить", re.I)
BOILER = ["важно отметить", "следует отметить", "стоит отметить", "необходимо отметить", "в современном мире",
          "на сегодняшний день", "играет ключевую роль", "играет важную роль", "данная работа", "в рамках данной"]
TEMPLATE_LABELS = ["Слабость:", "Сильная сторона:", "Ограничение:", "Цена –", "Сила работы", "Вывод прост", "Вариант прост"]
REPEATED_STARTS = {"это", "поэтому", "значит", "однако", "при", "здесь", "там"}
BACKSTAGE = ["прочитаны целиком", "прочитано целиком", "прочитаны полностью", "не читались", "не читалась", "не открывались",
             "текст не открылся", "отклонения от", "от исходного протокола", "глубина чтения", "глубины чтения",
             "запись свидетельств", "сверены с crossref", "сверены с", "предыдущих версий обзора", "в просмотренных разделах",
             "в прочитанных работах", "известна нам", "закрыты издателем", "после удаления дублей", "в версии обзора",
             "отбор шёл", "запрос отвергнут", "отвергнут", "поиск завершён", "поиск выполнен", "дату запроса", "дата запроса",
             "запрос 30.", "на эту дату", "версия 5 от"]


def read_csv(p):
    with open(p, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def strip_noise(s):
    s = re.sub(r"\$\$.*?\$\$", " ", s, flags=re.S)
    s = re.sub(r"\$[^$\n]*\$", " ", s)
    s = re.sub(r"arXiv:\S+", " ", s)
    s = re.sub(r"(?i)(таблиц\w*|рисун\w*|рис\.|раздел\w*|разд\.|подраздел\w*|формул\w*|табл\.|теорем\w*|предложени\w*"
               r"|следстви\w*|определени\w*|замечани\w*|условие|условия|услови\w*|пункт\w*|п\.|пример\w*|приложени\w*"
               r"|версии|версия|v|вопрос\w*|гипотез\w*|вывод\w*|задач\w*)\s*\(?[\d.,\s–-]+\)?", " ", s)
    s = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{4}\b", " ", s)
    s = re.sub(r"\b(19|20)\d\d\b(\s*г+\.?)?", " ", s)
    return s


def numbers(s):
    return {m.group(0).replace(",", ".") for m in NUM.finditer(strip_noise(CITE.sub(" ", s)))}


def sentences(text):
    body = re.sub(r"(?m)^#+ .*$", "", text)
    body = re.sub(r"\$\$.*?\$\$", " ", body, flags=re.S)
    out = []
    for block in re.split(r"\n\s*\n", body):
        for line in block.splitlines():
            line = line.strip()
            if line.startswith("|"):
                if not re.fullmatch(r"\|[\s:|-]+\|", line):
                    out.append(line)
                    line = ""
            if line:
                out.extend(re.split(r"(?<=[.!?])\s+(?=[А-ЯA-Z«])", line))
    return out


def main_check(folder):
    errors, warns = [], []
    need = {n: folder / n for n in WATCHED}
    missing = [n for n, p in need.items() if not p.exists()]
    if missing:
        return [f"missing files: {missing}"], warns
    text = need["chapter.md"].read_text(encoding="utf8")
    refs = {r["key"]: r for r in read_csv(need["refs.csv"])}
    evidence = read_csv(need["evidence.csv"])
    trace = json.loads(need["trace.json"].read_text(encoding="utf8"))
    policy = trace.get("policy", {})
    answer_label = trace.get("answer_label", "Ответ на")

    cited = [k for m in CITE.finditer(text) for k in KEY.findall(m.group(1))]
    for k in sorted(set(cited) - set(refs)):
        errors.append(f"cited but not in refs.csv: {k}")
    orphans = sorted(set(refs) - set(cited))
    for k in orphans:
        errors.append(f"in refs.csv but never cited: {k}")

    for r in refs.values():
        if r.get("read_depth") not in ("full", "partial", "abstract", "none"):
            errors.append(f"bad read_depth for {r['key']}: {r.get('read_depth')!r}")
        if not r.get("gost"):
            errors.append(f"empty gost string: {r['key']}")

    ev_by_ref = {}
    for e in evidence:
        for f in ("ref", "locator", "quote", "claim", "read_depth"):
            if not (e.get(f) or "").strip():
                errors.append(f"evidence {e.get('id')}: empty {f}")
        if e.get("ref") not in refs:
            errors.append(f"evidence {e.get('id')}: unknown ref {e.get('ref')}")
        ev_by_ref.setdefault(e.get("ref"), []).append(e)
    for k in sorted(set(cited) & set(refs)):
        if k not in ev_by_ref and refs[k].get("type") not in ("standard", "web"):
            errors.append(f"cited without any evidence row: {k}")

    for s in sentences(text):
        keys = [k for m in CITE.finditer(s) for k in KEY.findall(m.group(1))]
        if not keys or "<!--calc-->" in s:
            continue
        nums = numbers(s)
        if not nums:
            continue
        pool = " ".join(numbers_src for k in keys for e in ev_by_ref.get(k, [])
                        for numbers_src in (e["quote"], e["claim"])).replace(",", ".")
        lost = [n for n in nums if not re.search(rf"(?<![\d.]){re.escape(n)}(?![\d])", pool)]
        if lost:
            errors.append(f"numbers {lost} not in evidence of {keys}: {s[:110]}")

    for s in sentences(text):
        if "<!--calc-->" in s:
            continue
        for k in KEY.findall(" ".join(m.group(1) for m in CITE.finditer(s))):
            r = refs.get(k)
            if r and r.get("read_depth") in ("abstract", "none") and numbers(s):
                warns.append(f"number attributed to unread source {k}: {s[:90]}")

    def marked(item):
        """Trace ids are for this script only: they live in comments and never reach the reader."""
        return f"<!--id:{item}-->" in text

    for q in trace.get("questions", []):
        if f"<!--answer:{q['id']}-->" not in text:
            errors.append(f"no answer marker <!--answer:{q['id']}--> in chapter")
    concl = {c["id"]: c for c in trace.get("conclusions", [])}
    hyp_ids = {h["id"] for h in trace.get("hypotheses", [])}
    q_ids = {q["id"] for q in trace.get("questions", [])}
    for h in trace.get("hypotheses", []):
        if h.get("type") not in ("improvement", "exaptation", "invention"):
            errors.append(f"{h['id']}: type must be improvement, exaptation or invention")
        if not h.get("consequence"):
            errors.append(f"{h['id']}: no stated consequence of the domain problem")
        if not h.get("verdict"):
            errors.append(f"{h['id']}: no verdict")
        if len(h.get("refs", [])) < 2:
            errors.append(f"{h['id']}: fewer than two sources")
        for k in h.get("refs", []):
            if k not in refs:
                errors.append(f"{h['id']}: unknown ref {k}")
        if not any(h["id"] in c.get("hypotheses", []) for c in concl.values()):
            errors.append(f"{h['id']}: not used by any conclusion")
        if not marked(h["id"]):
            errors.append(f"{h['id']}: no <!--id:{h['id']}--> marker in the chapter")
    for c in concl.values():
        if not marked(c["id"]):
            errors.append(f"{c['id']}: no <!--id:{c['id']}--> marker in the chapter")
        for x in c.get("answers", []):
            if x not in q_ids:
                errors.append(f"{c['id']}: unknown question {x}")
        for x in c.get("hypotheses", []):
            if x not in hyp_ids:
                errors.append(f"{c['id']}: unknown hypothesis {x}")
    for q in q_ids:
        if not any(q in c.get("answers", []) for c in concl.values()):
            errors.append(f"{q}: not answered by any conclusion")
    for t in trace.get("tasks", []):
        if not t.get("from"):
            errors.append(f"{t['id']}: task does not follow from a conclusion")
        for x in t.get("from", []):
            if x not in concl:
                errors.append(f"{t['id']}: unknown conclusion {x}")
        if not marked(t["id"]):
            errors.append(f"{t['id']}: no <!--id:{t['id']}--> marker in the chapter")
    for c in concl:
        if not any(c in t.get("from", []) for t in trace.get("tasks", [])):
            warns.append(f"{c}: leads to no task")
    if not trace.get("prototype"):
        errors.append("trace.json: no prototype")
    elif trace["prototype"] not in refs:
        errors.append(f"prototype {trace['prototype']} not in refs.csv")
    if len(trace.get("analogues", [])) < 2:
        errors.append("trace.json: fewer than two analogues")

    for m in PLACEHOLDER.finditer(re.sub(r"<!--.*?-->", "", text)):
        errors.append(f"placeholder: {text[max(0, m.start() - 30):m.end() + 20]!r}")

    if refs:
        years = [int(r["year"]) for r in refs.values() if str(r.get("year", "")).isdigit()]
        recent_from = policy.get("recent_from", 2024)
        share = sum(y >= recent_from for y in years) / len(years)
        floor = policy.get("min_recent_share", 0.4)
        print(f"sources {len(refs)}, share {recent_from}+ {share:.0%} (floor {floor:.0%})")
        if share < floor:
            errors.append(f"share of {recent_from}+ sources {share:.0%} below {floor:.0%}")
        ladder = policy.get("rising_years", [2025, 2020, 2010])
        band = {y: sum(1 for v in years if v == y) for y in ladder}
        print("cited per year:", band)
        for a, b in zip(ladder, ladder[1:]):
            if band[a] <= band[b]:
                errors.append(f"cited works: {a} ({band[a]}) not above {b} ({band[b]})")

    visible = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    words = max(1, len(visible.split()))
    low = visible.lower()
    for b in BOILER:
        n = low.count(b)
        if n:
            warns.append(f"prose: '{b}' x{n}")
    n = low.count("таким образом")
    if n * 1000 / words > 1.0:
        warns.append(f"prose: 'таким образом' x{n}")

    for phrase in BACKSTAGE:
        if phrase in low:
            errors.append(f"working-process remark in the text: '{phrase}'; keep it in search_log.md or tell the user")

    # Real reviews label at most questions and hypotheses: Naveed 2025 has 0.6 labels per 1000 words.
    trace_ids = [x["id"] for group in ("questions", "hypotheses", "conclusions", "tasks") for x in trace.get(group, [])]
    shown = sum(len(re.findall(rf"(?<!\w){re.escape(i)}(?!\w)", visible)) for i in trace_ids)
    if shown:
        errors.append(f"internal ids visible to the reader: {shown}; keep them in <!--id:...--> comments")
    codes = re.findall(r"(?<![\w.])[А-ЯA-Z][а-яa-z]?\d{1,2}(?![\w.])", strip_noise(visible))
    if len(codes) * 1000 / words > 2:
        warns.append(f"prose: {len(codes)} coded labels, {len(codes) * 1000 / words:.1f} per 1000 words; use words")
    contrast = low.count(" а не ")
    if contrast * 1000 / words > 1.5:
        warns.append(f"prose: contrast 'а не' x{contrast}, say what is true without the negation")
    for label in TEMPLATE_LABELS:
        n = visible.count(label)
        if n:
            warns.append(f"prose: template label '{label}' x{n}")
    starts = Counter(s.split()[0] for s in re.split(r"(?<=[.!?])\s+", visible) if s.split() and s[0].isalpha())
    sentences_total = max(1, sum(starts.values()))
    for word, n in starts.most_common(6):
        if word.lower() in REPEATED_STARTS and n / sentences_total > 0.012:
            warns.append(f"prose: {n} sentences start with '{word}'")
    heads = re.findall(r"(?m)^#+ .*\?\s*$|(?:^|(?<=[.!?] ))(?:Что|Откуда|Почему|Как)[^.?!\n]{3,50}\?", visible)
    if len(heads) > 1:
        warns.append(f"prose: {len(heads)} rhetorical questions used as transitions")
    return errors, warns


def main():
    if "--hook" in sys.argv:
        try:
            data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            sys.exit(0)
        fp = (data.get("tool_input") or {}).get("file_path", "")
        path = Path(fp)
        if path.name not in WATCHED or not (path.parent / "chapter.md").exists():
            sys.exit(0)
        if path.parent.name == "templates":
            sys.exit(0)
        errors, _ = main_check(path.parent)
        if errors:
            print(f"check_review: {len(errors)} errors", file=sys.stderr)
            for e in errors[:25]:
                print(" -", e, file=sys.stderr)
            sys.exit(2)
        sys.exit(0)
    folder = Path(sys.argv[1])
    errors, warns = main_check(folder)
    for w in warns:
        print("WARN", w)
    for e in errors:
        print("ERROR", e)
    print(f"{len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
