"""Сборка отчёта по ГОСТ 7.32 из tables.json и рисунков paper/fig.

python -X utf8 paper/make_docx.py [число страниц]
"""

import json
import sys
from pathlib import Path

import latex2mathml.converter
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_BREAK,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

HERE = Path(__file__).resolve().parent
T = json.loads((HERE / "tables.json").read_text(encoding="utf8"))
XSL = etree.XSLT(
    etree.parse(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL")
)
PAGES = sys.argv[1] if len(sys.argv) > 1 else "00"

FIGS = [
    "pipeline",
    "example",
    "h1",
    "h2",
    "tail",
    "tails",
    "h3",
    "h4",
    "fleet",
    "season",
]
FIG_FILES = {
    "pipeline": "fig01_pipeline",
    "example": "fig02_example",
    "h1": "fig03_h1",
    "h2": "fig05_h2",
    "tail": "fig04_tail",
    "tails": "fig06_tails",
    "h3": "fig07_h3",
    "h4": "fig08_h4",
    "fleet": "fig09_fleet",
    "season": "fig10_season",
}
TABS = [
    "grid",
    "runs",
    "h1",
    "h2",
    "sens",
    "tails",
    "h3",
    "h4",
    "fleet",
    "season",
    "nuis",
    "summary",
    "pipe",
]


def fig(name):
    return FIGS.index(name) + 1


def tab(name):
    return TABS.index(name) + 1


REFS = {
    "page1954": "Page E. S. Continuous inspection schemes / E. S. Page // Biometrika. – 1954. – Vol. 41, No. 1/2. – P. 100–115. – DOI: 10.2307/2333009.",
    "gama2004": "Gama J., Medas P., Castillo G. [et al.]. Learning with Drift Detection / J. Gama, P. Medas, G. Castillo [et al.] // Lecture Notes in Computer Science. – 2004. – P. 286–295. – DOI: 10.1007/978-3-540-28645-5_29.",
    "bifet2007": "Bifet A., Gavaldà R. Learning from Time-Changing Data with Adaptive Windowing / A. Bifet, R. Gavaldà // Proceedings of the 2007 SIAM International Conference on Data Mining. – 2007. – P. 443–448. – DOI: 10.1137/1.9781611972771.42.",
    "river": "online-ml. River: online machine learning in Python / online-ml // GitHub. – 2026. – URL: https://github.com/online-ml/river (дата обращения: 10.11.2026).",
    "kunsch1989": "Künsch H. R. The jackknife and the bootstrap for general stationary observations / H. R. Künsch // Annals of Statistics. – 1989. – Vol. 17, No. 3. – P. 1217–1241. – DOI: 10.1214/aos/1176347265.",
    "politis1994": "Politis D. N., Romano J. P. The stationary bootstrap / D. N. Politis, J. P. Romano // Journal of the American Statistical Association. – 1994. – Vol. 89, No. 428. – P. 1303–1313. – DOI: 10.1080/01621459.1994.10476870.",
    "politis2004": "Politis D. N., White H. Automatic block-length selection for the dependent bootstrap / D. N. Politis, H. White // Econometric Reviews. – 2004. – Vol. 23, No. 1. – P. 53–70. – DOI: 10.1081/ETC-120028836.",
    "buhlmann1997": "Bühlmann P. Sieve bootstrap for time series / P. Bühlmann // Bernoulli. – 1997. – Vol. 3, No. 2. – P. 123–148. – DOI: 10.2307/3318584.",
    "mathieu2020panel": "Mathieu S., Sachs R. v., Delouille V. [et al.]. Nonparametric robust monitoring of time series panel data : preprint / S. Mathieu, R. v. Sachs, V. Delouille [et al.]. – 2020. – arXiv:2010.11826.",
    "phipson2010": "Phipson B., Smyth G. K. Permutation P-values should never be zero: calculating exact P-values when permutations are randomly drawn / B. Phipson, G. K. Smyth // Statistical Applications in Genetics and Molecular Biology. – 2010. – Vol. 9, No. 1. – DOI: 10.2202/1544-6115.1585.",
    "bickel2008": "Bickel P. J., Sakov A. On the choice of m in the m out of n bootstrap and confidence bounds for extrema / P. J. Bickel, A. Sakov // Statistica Sinica. – 2008. – Vol. 18, No. 3. – P. 967–985.",
    "podkopaev2022": "Podkopaev A., Ramdas A. Tracking the risk of a deployed model and detecting harmful distribution shifts / A. Podkopaev, A. Ramdas // International Conference on Learning Representations (ICLR 2022). – 2022. – arXiv:2110.06177.",
    "benjamini1995": "Benjamini Y., Hochberg Y. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing / Y. Benjamini, Y. Hochberg // Journal of the Royal Statistical Society. Series B. – 1995. – Vol. 57, No. 1. – P. 289–300. – DOI: 10.1111/j.2517-6161.1995.tb02031.x.",
    "dandapanthula2025": "Dandapanthula S., Ramdas A. Multiple testing in multi-stream sequential change detection : preprint / S. Dandapanthula, A. Ramdas. – 2025. – arXiv:2501.04130.",
    "cleveland1990": "Cleveland R. B., Cleveland W. S., McRae J. E., Terpenning I. STL: A Seasonal-Trend Decomposition Procedure Based on Loess / R. B. Cleveland [et al.] // Journal of Official Statistics. – 1990. – Vol. 6, No. 1. – P. 3–73.",
    "wilson1927": "Wilson E. B. Probable inference, the law of succession, and statistical inference / E. B. Wilson // Journal of the American Statistical Association. – 1927. – Vol. 22, No. 158. – P. 209–212. – DOI: 10.1080/01621459.1927.10502953.",
    "shin2024": "Shin J., Ramdas A., Rinaldo A. E-detectors: a nonparametric framework for sequential change detection / J. Shin, A. Ramdas, A. Rinaldo // New England Journal of Statistics in Data Science. – 2024. – Vol. 2, No. 2. – P. 229–260. – arXiv:2203.03532.",
    "timans2025": "Timans A., Verma R., Nalisnick E. [et al.]. On Continuous Monitoring of Risk Violations under Unknown Shift / A. Timans, R. Verma, E. Nalisnick [et al.] // Conference on Uncertainty in Artificial Intelligence (UAI 2025). – 2025. – arXiv:2506.16416.",
}
CITED: list[str] = []


def cite(*keys) -> str:
    nums = []
    for k in keys:
        if k not in CITED:
            CITED.append(k)
        nums.append(CITED.index(k) + 1)
    return "[" + ", ".join(str(n) for n in sorted(nums)) + "]"


# ------------------------------------------------------------------ документ и стили
doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = (
    Cm(3),
    Cm(1.5),
    Cm(2),
    Cm(2),
)
sec.different_first_page_header_footer = True

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.font.size = Pt(14)
pf = st.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
pf.first_line_indent = Cm(1.25)
pf.space_after = Pt(0)
pf.space_before = Pt(0)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for lvl, size in ((1, 14), (2, 14)):
    hs = doc.styles[f"Heading {lvl}"]
    hs.font.name = "Times New Roman"
    hs.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    hs.element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    hs.element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        hs.element.rPr.rFonts.attrib.pop(qn(attr), None)
    hs.font.size = Pt(size)
    hs.font.bold = True
    hs.font.italic = False
    hs.font.color.rgb = RGBColor(0, 0, 0)
    hp = hs.paragraph_format
    hp.first_line_indent = Cm(1.25)
    hp.space_before = Pt(12 if lvl == 2 else 0)
    hp.space_after = Pt(12)
    hp.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    hp.keep_with_next = True
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT

# номер страницы внизу по центру, на титуле не показывается
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.paragraph_format.first_line_indent = Cm(0)


def field(par, instr):
    r = par.add_run()
    for kind, text in (
        ("begin", None),
        (None, instr),
        ("separate", None),
        ("end", None),
    ):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
            r._r.append(el)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = text
            r._r.append(it)
    return r


field(footer, "PAGE")


def para(
    text="", bold=False, align=None, indent=True, size=None, italic=False, keep=False
):
    p = doc.add_paragraph()
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "left":
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if keep:
        p.paragraph_format.keep_with_next = True
    if text:
        add_rich(p, text, bold=bold, size=size, italic=italic)
    return p


def omml(latex: str):
    node = XSL(etree.fromstring(latex2mathml.converter.convert(latex))).getroot()
    if "\\" in "".join(node.itertext()):
        raise ValueError(f"формула не распознана: {latex}")
    return node


def add_rich(p, text, bold=False, size=None, italic=False):
    """Текст с вставками $...$ (формулы Word в строке)."""
    parts = text.split("$")
    for i, part in enumerate(parts):
        if not part:
            continue
        if i % 2:
            p._p.append(omml(part))
        else:
            r = p.add_run(part)
            r.bold = bold
            r.italic = italic
            if size:
                r.font.size = Pt(size)


EQ = [0]


def eq(latex: str):
    """Формула по центру, номер справа в круглых скобках."""
    EQ[0] += 1
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    ts = p.paragraph_format.tab_stops
    ts.add_tab_stop(Cm(8.25), WD_TAB_ALIGNMENT.CENTER)
    ts.add_tab_stop(Cm(16.5), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run("\t")
    p._p.append(omml(latex))
    p.add_run(f"\t({EQ[0]})")
    return EQ[0]


def heading(text, level=1, center=False, new_page=True):
    h = doc.add_heading(text, level=level)
    if center:
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.paragraph_format.first_line_indent = Cm(0)
    h.paragraph_format.page_break_before = new_page and level == 1
    return h


def figure(name, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(6)
    p.add_run().add_picture(
        str(HERE / "fig" / f"{FIG_FILES[name]}.png"), width=Cm(16.5)
    )
    c = para(f"Рисунок {fig(name)} — {caption}", align="center", indent=False)
    c.paragraph_format.space_after = Pt(12)
    c.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE


def set_cell(cell, text, bold=False, align="center", size=11):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.LEFT
    )
    add_rich(p, str(text), bold=bold, size=size)


def table(
    name, caption, header, rows, widths=None, size=11, first_left=True, note=None
):
    c = para(f"Таблица {tab(name)} — {caption}", align="left", indent=False, keep=True)
    c.paragraph_format.space_before = Pt(6)
    c.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    c.paragraph_format.space_after = Pt(3)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        set_cell(t.rows[0].cells[j], h, bold=True, size=size)
    for i, row in enumerate(rows, 1):
        for j, val in enumerate(row):
            set_cell(
                t.rows[i].cells[j],
                val,
                align="left" if (j == 0 and first_left) else "center",
                size=size,
            )
    tr = t.rows[0]._tr
    trpr = tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trpr.append(th)
    if widths:
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
    if note:
        n = para(note, indent=False, size=11)
        n.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        n.paragraph_format.space_before = Pt(3)
    sp = doc.add_paragraph()
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    return t


def bullets(items):
    for it in items:
        p = para("– " + it)
        p.paragraph_format.first_line_indent = Cm(1.25)


# ------------------------------------------------------------------ титульный лист
for _ in range(4):
    para(indent=False)
para("ОТЧЁТ", bold=True, align="center", indent=False)
para("О НАУЧНО-ИССЛЕДОВАТЕЛЬСКОЙ РАБОТЕ", bold=True, align="center", indent=False)
para(indent=False)
para(
    "КАЛИБРОВКА ГОТОВЫХ ДЕТЕКТОРОВ ДРЕЙФА И КОНТРОЛЬ ЛОЖНЫХ ТРЕВОГ ПРИ МОНИТОРИНГЕ ПАРКА МОДЕЛЕЙ",
    bold=True,
    align="center",
    indent=False,
)
para(
    "(промежуточный: проверка осуществимости методики на синтетических данных)",
    align="center",
    indent=False,
)
for _ in range(6):
    para(indent=False)
para("Девятов Артём Ярославович РИМ-160901", align="right", indent=False)
para("Руководитель: М. В. Ронкин", align="right", indent=False)

# ------------------------------------------------------------------ реферат
heading("РЕФЕРАТ", center=True)
para(f"Отчёт {PAGES} с., {len(FIGS)} рис., {len(TABS)} табл., {len(REFS)} источн.")
para(
    "МОНИТОРИНГ МОДЕЛЕЙ, ДРЕЙФ ДАННЫХ, ЛОЖНЫЕ ТРЕВОГИ, ПАРК МОДЕЛЕЙ, CUSUM, БУТСТРЕП, AR-SIEVE, "
    "МНОЖЕСТВЕННАЯ ПРОВЕРКА ГИПОТЕЗ, ДОПУСК, АВТОКОРРЕЛЯЦИЯ"
)
para(
    "Объект исследования: мониторинг ошибки множества прогнозных моделей, работающих одновременно (парк моделей). "
    "Цель этапа: до работы с промышленными данными проверить на синтетике, можно ли перевести статистику готового "
    "детектора дрейфа в p-значение так, чтобы на автокоррелированной ошибке удерживалось заданное число ложных "
    "тревог на парк за период, и что это даёт по сравнению с простыми решениями."
)
para(
    "Штатные пороги детекторов рассчитаны на независимую ошибку. При автокорреляции 0,6 они дают 66,5 ложной "
    "тревоги на парк из 100 моделей за 30 суток при допустимых 0,05; ADWIN из библиотеки river с настройками по "
    "умолчанию даёт 61. Калибровка траектории детектора блочным бутстрепом, рекомендуемая литературой, на нужных парку "
    "малых уровнях завышает частоту ложных тревог в 7–26 раз: из кусков референсной выборки нельзя собрать всплеск сильнее "
    "наблюдённого. Бутстреп на основе авторегрессионной модели референсной выборки (AR-sieve) удерживает уровень с точностью "
    "до 1,2–3 раз, а с подобранными t-инновациями – и на ошибке с тяжёлыми хвостами."
)
para(
    "При одинаковом фактическом уровне CUSUM обнаруживает сдвиг ошибки на 1 sd в 2–4 раза быстрее теста средней "
    "в непересекающихся окнах. Допуск снижает долю тревог на безвредных изменениях до 0–0,1 % против 16–99 % у "
    "простого правила по скользящему среднему. Вычитание медианы по парку убирает пачки ложных тревог от общего "
    "события (с 2,19 до 0,10 на парк). Всего выполнено 1634 части расчёта (около 13,7 ч на трёх процессах), "
    "результаты воспроизводимы. На основе результатов зафиксирован пайплайн для работы с "
    "промышленными данными."
)

# ------------------------------------------------------------------ содержание
heading("СОДЕРЖАНИЕ", center=True)
toc = doc.add_paragraph()
toc.paragraph_format.first_line_indent = Cm(0)
field(toc, 'TOC \\o "1-2" \\h \\z \\u')

# ------------------------------------------------------------------ обозначения
heading("ОБОЗНАЧЕНИЯ И СОКРАЩЕНИЯ", center=True)
for term, defin in [
    (
        "парк",
        "множество моделей, ошибка каждой из которых отслеживается своим детектором",
    ),
    ("$K$", "число моделей в парке"),
    (
        "период",
        "календарный отрезок мониторинга, здесь $H$ = 720 ч (30 сут почасовых ошибок)",
    ),
    (
        "референсная выборка",
        "отрезок ошибки модели после обучения без изменений, здесь $n$ = 2000 ч, по нему оценивается норма",
    ),
    (
        "$\\alpha$",
        "допустимое среднее число ложных тревог на парк за период, здесь 0,05",
    ),
    (
        "$\\alpha/K$",
        "уровень на одну модель при поправке Бонферрони: 0,05; 0,005; 0,0005 для $K$ = 1, 10, 100",
    ),
    ("E[V]", "ожидаемое число ложных тревог на парк за период"),
    ("$\\varphi$", "коэффициент автокорреляции ошибки первого порядка"),
    ("sd", "стандартное отклонение ошибки; сдвиги и допуск заданы в sd"),
    ("$\\delta$", "сдвиг среднего ошибки или допуск, sd"),
    ("скор", "статистика детектора, растущая при ухудшении модели"),
    ("CUSUM", "накопленная сумма отклонений, детектор Пейджа"),
    ("EWMA", "экспоненциально взвешенное скользящее среднее"),
    ("MBB, SB", "блочный (moving block) и стационарный бутстреп"),
    ("AR-sieve", "бутстреп на основе авторегрессионной модели референсной выборки"),
    (
        "t-инновации",
        "случайные возмущения AR-модели, распределённые по закону Стьюдента",
    ),
    (
        "штатный порог",
        "порог, рассчитанный в предположении независимой ошибки, или настройка детектора по умолчанию",
    ),
    ("BH", "процедура Бенджамини–Хохберга"),
    ("STL", "разложение ряда на тренд, сезонность и остаток"),
]:
    p = para(indent=False)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_rich(p, term)
    add_rich(p, " — " + defin)

# ------------------------------------------------------------------ введение
heading("ВВЕДЕНИЕ", center=True)
para(
    "В промышленности и энергетике прогнозные модели работают парками: по модели на турбину, счётчик или участок "
    "сети. За ошибкой каждой модели следит детектор дрейфа, а его порог подбирается так, чтобы он редко ошибался "
    "на одной модели. На парке ложные тревоги складываются: если каждый детектор зря срабатывает раз в полгода, "
    "100 моделей дают около 17 ложных тревог в месяц. Порог нужно задавать на парк, а не на модель, и для этого "
    "нужен фактический уровень каждого детектора на реальной, автокоррелированной ошибке."
)
para(
    "Предлагаемый метод – надстройка над готовыми детекторами. Пользователь задаёт допустимое среднее число ложных "
    "тревог на весь парк за период, например 0,05 в месяц. Для каждой модели надстройка по её референсной выборке строит "
    "распределение максимума скора детектора в периоде без изменений и переводит текущее значение скора в "
    "p-значение. Тревога поднимается, если p-значение меньше α/K; тогда исправные модели дают в среднем не больше "
    "α ложных тревог за период, а число настоящих тревог не ограничено."
)
para("Обзор литературы сформулировал четыре гипотезы, которые проверяются в отчёте:")
bullets(
    [
        "гипотеза 1 (проблема): штатные пороги на автокоррелированной ошибке дают ложные тревоги чаще заявленного;",
        "гипотеза 2 (калибровка): бутстреп референсной выборки удерживает заданный уровень вплоть до α/K;",
        "гипотеза 3 (задержка): при одинаковом уровне детектор с памятью находит ухудшение раньше теста средней;",
        "гипотеза 4 (допуск): проверка существенного ухудшения снижает число тревог на безвредные изменения.",
    ]
)
para(
    "Отчёт построен так: раздел 1 описывает постановку и данные, раздел 2 – каждый применённый метод, раздел 3 – "
    "техническую реализацию, раздел 4 – результаты экспериментов, раздел 5 – пайплайн, которого работа будет "
    f"придерживаться дальше. Итоговая схема пайплайна показана на рисунке {fig('pipeline')}. Все результаты получены "
    "на синтетических данных с известными точками изменения: только на них фактический уровень ложных тревог можно "
    "посчитать точно."
)
figure(
    "pipeline",
    "Пайплайн, к которому привели эксперименты: оранжевые блоки – калибровка детектора, голубые – подготовка ошибки",
)

# ------------------------------------------------------------------ 1 постановка
heading("1 Постановка задачи и данные")
heading("1.1 Парк моделей и поток ошибок", level=2)
para(
    "Парк состоит из $K$ моделей. Для модели $k$ в момент $t$ наблюдается ошибка $e_{k,t}$, например абсолютная "
    "ошибка почасового прогноза. Референсная выборка – $n$ значений ошибки после обучения, когда модель заведомо исправна. "
    "Мониторинг идёт календарными периодами длины $H$; референсная выборка и период не пересекаются. Ухудшение модели – рост "
    "среднего ошибки; в отклонениях от референсной выборки"
)
eq("z_t=\\frac{e_t-\\hat{\\mu}}{\\hat{\\sigma}},")
para(
    "где $\\hat{\\mu}$ и $\\hat{\\sigma}$ – среднее и стандартное отклонение референсной выборки. Все детекторы ниже работают с "
    "$z_t$, поэтому сдвиги и допуск выражены в долях sd ошибки.",
    indent=False,
)
heading("1.2 Мера ложных тревог", level=2)
para(
    "Мерой служит ожидаемое число ложных тревог на парк за период E[V]. Если p-значение модели $p_k$ валидно, то "
    "есть при исправной модели $P(p_k \\le u) \\le u$, правило Бонферрони «тревога, если $p_k \\le \\alpha/K$» даёт"
)
eq(
    "\\mathrm{E}[V]=\\sum_{k\\in\\mathcal{H}_0}P\\left(p_k\\le\\frac{\\alpha}{K}\\right)\\le\\alpha"
)
para(
    "при любой зависимости между моделями, где $\\mathcal{H}_0$ – множество исправных моделей. Мера понятна "
    "инженеру: это число тревог, которые придётся разобрать зря. Вероятность хотя бы одной ложной тревоги и доля "
    "ложных среди тревог (FDR) отличаются от неё; на первой тревоге при непрерывном мониторинге FDR вырождается в "
    f"единицу {cite('dandapanthula2025')}, поэтому мера названа явно. Отношение фактической частоты $p_k \\le \\alpha/K$ "
    "к номиналу $\\alpha/K$ далее называется «факт/номинал»; значение 1 означает точную калибровку.",
    indent=False,
)
heading("1.3 Синтетические данные", level=2)
para(
    "Ошибка исправной модели моделируется авторегрессией первого порядка с единичной дисперсией:"
)
eq(
    "x_t=\\varphi x_{t-1}+\\sqrt{1-\\varphi^2}\\,\\varepsilon_t,\\quad \\varepsilon_t\\sim N(0,1)\\ \\text{или}\\ t_3/\\sqrt{3}"
)
para(
    "Шум $t_3$ – распределение Стьюдента с тремя степенями свободы, оно задаёт тяжёлые хвосты, типичные для "
    "ошибок прогноза. Ухудшение – сдвиг среднего на $\\delta$ с момента $\\tau$. В отдельных экспериментах "
    "добавлены суточная сезонность, общий для парка фактор и изменения дисперсии или автокорреляции без роста "
    f"среднего. Сетка условий приведена в таблице {tab('grid')}.",
    indent=False,
)
table(
    "grid",
    "Эксперименты и сетка условий",
    ["Эксперимент", "Что проверяет", "Сетка условий"],
    [
        [
            "Е1",
            "гипотеза 1: штатные пороги",
            "φ = 0; 0,3; 0,6; 0,8; 0,9; 0,95; шум гаусс и t3",
        ],
        [
            "Е2",
            "гипотеза 2: уровень калибровки",
            "φ = 0…0,95; схемы iid, MBB, SB, AR-sieve, AR-sieve с t-инновациями; референсная выборка 500, 2000, 8000; длина блока ×0,5 и ×2; t3; второй сид",
        ],
        [
            "Е3",
            "гипотеза 3: задержка",
            "φ = 0,3; 0,6; 0,9; δ = 0,25; 0,5; 1; K = 1, 10, 100",
        ],
        ["Е4", "гипотеза 4: допуск", "φ = 0,3; 0,6; допуск 0,25; δ = 0…1"],
        [
            "Е5",
            "парк и общий фактор",
            "K = 100; ρ = 0; 0,3; 0,6; нет изменений, 10 % ухудшились, общее событие 48 ч",
        ],
        ["Е6", "сезонность", "амплитуда 0,5 и 1 sd; δ = 0 и 0,5"],
        [
            "Е8",
            "границы применимости",
            "рост автокорреляции 0,6 → 0,85; рост дисперсии в 1,5 раза",
        ],
    ],
    widths=[2.2, 5.0, 9.3],
)

# ------------------------------------------------------------------ 2 методы
heading("2 Методы")
heading("2.1 Детекторы как непрерывные скоры", level=2)
para(
    "Детектор рассматривается не как источник бинарного сигнала, а как скор – число, которое растёт при ухудшении. "
    f"CUSUM {cite('page1954')} накапливает превышение отклонений над поправкой $k$:"
)
eq("S_t=\\max\\left(0,\\ S_{t-1}+z_t-k\\right),\\quad S_0=0.")
para(
    "Поправка $k$ настраивает детектор на сдвиг около $2k$ sd: $k$ = 0,25 – на 0,5 sd, $k$ = 0,5 – на 1 sd. EWMA "
    "сглаживает отклонения с памятью около $1/\\lambda$ шагов:",
    indent=False,
)
eq("E_t=(1-\\lambda)E_{t-1}+\\lambda z_t.")
para(
    "Тест средней сравнивает среднее $z_t$ в непересекающихся окнах длины $L$ (24 и 168 ч) с нулём, скользящее "
    "среднее делает то же в окне, сдвигающемся на каждом шаге. Все эти детекторы сравнивают ошибку с "
    "фиксированной референсной выборкой, поэтому к ним применим допуск (подраздел 2.4). Статистикой траектории за период служит "
    "максимум скора $M=\\max_{t\\le H}S_t$. Для сравнения взяты детекторы библиотеки river "
    f"{cite('river')} с настройками по умолчанию: ADWIN {cite('bifet2007')}, Page–Hinkley, KSWIN и DDM "
    f"{cite('gama2004')}. DDM рассчитан на бинарную ошибку, поэтому на регрессии ему подаётся признак «ошибка "
    "выше 90-го процентиля референсной выборки»; это отдельное решение, а не настройка.",
    indent=False,
)
heading("2.2 Калибровка траектории детектора", level=2)
para(
    "Калибруется траектория детектора на фиксированном горизонте – целом периоде. По референсной выборке строится $B$ искусственных периодов "
    "без изменений, на каждом прогоняется детектор и берётся максимум скора $M^*_b$. Бутстреп повторяет всю "
    "процедуру: среднее и sd оцениваются заново по бутстреп-выборке длины $n$, поэтому неопределённость референсной выборки "
    f"учитывается. p-значение наблюдаемого максимума $M$ {cite('phipson2010')}:"
)
eq("p=\\frac{1+\\#\\{b:\\ M^*_b\\ge M\\}}{B+1}.")
para(
    "При $B$ = 4000 наименьшее p-значение равно 1/4001, что ниже уровня 0,0005 для парка из 100 моделей. Для "
    "мониторинга в реальном времени удобнее порог: тревога в момент $t$, когда скор превысил квантиль уровня "
    f"$1-\\alpha/K$ распределения $M^*$. Такой порог показан на рисунке {fig('example')}.",
    indent=False,
)
heading("2.3 Схемы бутстрепа", level=2)
para(
    "Схема бутстрепа определяет, насколько искусственные периоды похожи на настоящие. Сравниваются пять схем."
)
bullets(
    [
        (
            "Независимый бутстреп (iid) выбирает значения референсной выборки по одному и разрушает автокорреляцию; это контроль, "
            "показывающий цену её игнорирования."
        ),
        (
            f"Блочный бутстреп MBB {cite('kunsch1989')} склеивает период из блоков референсной выборки длины $\\ell$; внутри блоков "
            "зависимость сохраняется. Длина блока выбирается правилом Политиса–Уайта "
            f"{cite('politis2004')}. Блочная калибровка CUSUM предложена для панелей рядов {cite('mathieu2020panel')}."
        ),
        f"Стационарный бутстреп SB {cite('politis1994')} использует блоки случайной геометрической длины.",
        (
            f"AR-sieve {cite('buhlmann1997')} оценивает по референсной выборке модель AR($p$), порядок $p \\le 10$ выбирается по "
            "AIC, и генерирует новые ряды из перемешанных остатков $\\hat{\\varepsilon}$:"
        ),
    ]
)
eq(
    "x^*_t=\\sum_{i=1}^{p}\\hat{a}_i x^*_{t-i}+\\varepsilon^*_t,\\quad \\varepsilon^*_t\\in\\{\\hat{\\varepsilon}_1,\\dots,\\hat{\\varepsilon}_m\\}."
)
para(
    "Вариант AR-sieve с t-инновациями отличается источником инноваций – случайных возмущений "
    "$\\varepsilon^*_t$ AR-модели, которые на каждом шаге добавляются к прогнозу по прошлым значениям. "
    "Вместо остатков референсной выборки они берутся из распределения Стьюдента (t-распределения), "
    "параметры которого подобраны к остаткам методом максимального правдоподобия:",
)
eq(
    "\\varepsilon^*_t=\\hat{s}\\,\\xi_t,\\quad \\xi_t\\sim t_{\\hat{\\nu}},\\quad "
    "(\\hat{\\nu},\\hat{s})=\\mathrm{arg\\,max}_{\\nu,s}\\,L(\\nu,s\\mid\\hat{\\varepsilon}),"
)
para(
    "где $\\nu$ – число степеней свободы, $s$ – масштаб, $L$ – функция правдоподобия остатков "
    "$\\hat{\\varepsilon}$. Чем меньше $\\nu$, тем тяжелее хвосты распределения.",
    indent=False,
)
para(
    "Различие принципиально для малых уровней. Блочные схемы и обычный sieve собирают период из значений, "
    "которые уже были в референсной выборке, и не могут породить всплеск сильнее наблюдённого. Модель AR с параметрическими "
    "инновациями порождает и такие всплески.",
    indent=False,
)
heading("2.4 Допуск: проверка существенного ухудшения", level=2)
para(
    "Сдвиг, который почти не меняет ошибку, не повод переобучать модель. Вместо гипотезы «изменений нет» "
    f"проверяется гипотеза «ошибка выросла не больше допуска $\\delta$» {cite('podkopaev2022')}:"
)
eq("H_0:\\ \\mathrm{E}[z_t]\\le\\delta,\\quad t\\le H.")
para(
    "Бутстреп-траектории строятся на границе этой гипотезы: каждое искусственное отклонение сдвигается на $\\delta$. "
    "Сдвиг действует только на детекторы с фиксированной референсной выборкой; ADWIN и Page–Hinkley с running mean "
    "сравнивают ошибку с её же прошлым и постоянного сдвига не видят.",
    indent=False,
)
heading("2.5 Решение по парку и вычитание медианы", level=2)
para(
    "Решение по $K$ p-значениям принимает поправка Бонферрони (формула 2). Для сравнения взята процедура "
    f"BH {cite('benjamini1995')}, контролирующая долю ложных среди тревог: она находит больше изменений, но "
    "её мера другая. Если у моделей парка есть общий фактор, например погода, общее событие сдвигает ошибки "
    "сразу у многих моделей. Против этого из ошибки каждой модели вычитается медиана по парку в тот же момент:"
)
eq("\\tilde{e}_{k,t}=e_{k,t}-\\mathrm{med}_{j}\\,e_{j,t}.")
para(
    "Медиана устойчива к тому, что часть моделей действительно испортилась; сам медианный ряд при этом можно "
    "мониторить отдельно, чтобы не пропустить деградацию всего парка.",
    indent=False,
)
heading("2.6 Сезонность", level=2)
para(
    "Суточная сезонность ошибки мешает и уровню, и мощности. Сравниваются: исходный ряд; вычитание среднего "
    f"профиля по часу суток, оценённого на референсной выборке; вычитание сезонной составляющей STL {cite('cleveland1990')}; "
    "сезонный блочный бутстреп, в котором блоки кратны суткам и начинаются в той же фазе."
)
heading("2.7 Базовые линии", level=2)
para(
    "Метод должен выигрывать у простых решений, поэтому в сравнения включены: штатные пороги, рассчитанные для "
    "независимой ошибки; детекторы river по умолчанию; whitening – удаление автокорреляции AR-моделью и CUSUM со "
    "штатным порогом на остатках; тест средней в непересекающихся окнах; простое правило «скользящее среднее "
    "отклонения за 168 ч выше допуска»."
)

# ------------------------------------------------------------------ 3 реализация
heading("3 Техническая реализация")
heading("3.1 Программная реализация методов", level=2)
para(
    "Методы реализованы на языке Python в виде программного пакета. Вычисление скоров детекторов и все схемы "
    "бутстрепа выполнены с JIT-компиляцией: для каждого искусственного периода траектория генерируется и сразу "
    "сворачивается в максимумы скоров, сами траектории в памяти не хранятся. Поэтому объём памяти не зависит от "
    "числа повторов $B$, а калибровка одной модели (референсная выборка 2000 ч, период 720 ч, $B$ = 4000, девять детекторов "
    "одновременно) занимает 0,04–0,35 с. Правильность вычисления скоров проверена сравнением с прямой "
    f"поэлементной реализацией. Работа калибровки на одном ряде показана на рисунке {fig('example')}."
)
ex = T["example"]
figure(
    "example",
    "Калибровка на одном ряде (φ = 0,6): а – ошибка в референсной выборке и периоде, с "
    f"{ex['tau']}-го часа среднее выросло на 1 sd; б – скор CUSUM, штатный порог и пороги AR-sieve для парков "
    "из 1, 10 и 100 моделей",
)
para(
    f"Штатный порог для парка из 100 моделей равен {ex['thr_iid']:.1f}".replace(
        ".", ","
    )
    + f" и пересекается уже на {ex['early']}-м часу, когда модель ещё исправна. Калиброванный порог равен "
    + f"{ex['thr'][2]:.1f}".replace(".", ",")
    + f": автокорреляция делает блуждания скора длиннее, и порог учитывает это. Ухудшение он находит через "
    f"{ex['hit'] - ex['tau']} ч после начала."
)
heading("3.2 Организация расчётов и воспроизводимость", level=2)
c = T["counts"]["reps"]
para(
    "Расчёты разбиты на независимые части по 5–500 повторов. Результат каждой части сохраняется сразу после её "
    "завершения, поэтому прерванный расчёт продолжается с места остановки без потери выполненной работы. "
    "Случайные числа каждой части порождаются от начального значения, которое однозначно определяется "
    "конфигурацией эксперимента и номером части; поэтому результаты не зависят от числа параллельных процессов "
    "и порядка выполнения и полностью воспроизводимы. Для проверки устойчивости часть конфигураций повторена с "
    "другим начальным значением. Объём расчётов приведён в таблице "
    + str(tab("runs"))
    + "."
)
table(
    "runs",
    "Объём расчётов",
    ["Эксперимент", "Повторов", "Единица повтора"],
    [
        [
            "Е1",
            f"{c['e1']:,}".replace(",", " "),
            "поток ошибки, 4 детектора river и 9 скоров",
        ],
        [
            "Е2",
            f"{c['e2']:,}".replace(",", " "),
            "поток и 2–4 схемы бутстрепа по 4000 траекторий",
        ],
        [
            "Е3",
            f"{c['e3']:,}".replace(",", " "),
            "поток с изменением, 10 000 траекторий",
        ],
        ["Е4", f"{c['e4']:,}".replace(",", " "), "поток, калибровка с допуском и без"],
        [
            "Е5",
            f"{c['e5']:,}".replace(",", " "),
            "парк из 100 моделей, два варианта ошибки",
        ],
        ["Е6", f"{c['e6']:,}".replace(",", " "), "поток с сезонностью, 3–4 метода"],
        [
            "Е8",
            f"{c['e8']:,}".replace(",", " "),
            "поток с изменением без роста среднего",
        ],
        ["Итого", f"{T['counts']['files']} частей", "около 13,7 ч на трёх процессах"],
    ],
    widths=[3.0, 3.5, 10.0],
)
para(
    "Все рисунки и таблицы раздела 4 построены непосредственно по сохранённым результатам расчётов."
)
heading("3.3 Метрики", level=2)
para(
    "Фактический уровень – доля периодов без изменений, в которых модель подняла тревогу; для него приводится "
    f"95 %-й интервал Уилсона {cite('wilson1927')}. На уровне 0,0005 при 20 000 повторов ожидается 10 превышений, "
    "так что отклонение в 1,5–2 раза различимо; при 5000 повторов уровень 0,0005 оценивается грубо. Для потоков "
    "с изменением считаются доля изменений, найденных до конца периода, и медианная задержка в часах; ложные "
    "тревоги до начала изменения во всех конфигурациях эксперимента Е3 не превышают "
    + f"{100 * T['h3_early']:.1f} %".replace(".", ",")
    + ". Для парка считаются E[V], вероятность пачки из трёх и более ложных тревог P(V ≥ 3) и доля найденных "
    "ухудшившихся моделей."
)

# ------------------------------------------------------------------ 4 результаты
heading("4 Результаты экспериментов")
heading("4.1 Гипотеза 1: штатные пороги", level=2)
para(
    "Пороги CUSUM, EWMA и теста средней рассчитаны штатно – по моделированию независимой гауссовой ошибки на "
    "уровень 0,0005 за период, то есть на 0,05 ложной тревоги на парк из 100 моделей. Детекторы river работают "
    "с настройками по умолчанию на стандартизованной ошибке. Каждая конфигурация – 2000 потоков. Результаты – "
    f"в таблице {tab('h1')} и на рисунке {fig('h1')}."
)
table(
    "h1",
    "Ложные тревоги на парк из 100 моделей за период при штатных порогах (номинал 0,05)",
    [
        "φ",
        "Шум",
        "CUSUM, k = 0,5",
        "EWMA, λ = 0,2",
        "Тест средней, 168 ч",
        "ADWIN",
        "Page–Hinkley",
        "DDM",
        "KSWIN",
    ],
    [[*r[:3], r[3].split(" [")[0], r[4].split(" [")[0], *r[5:]] for r in T["h1"]],
    size=9,
    first_left=False,
    note="Примечание – В квадратных скобках 95 %-й интервал Уилсона. Для детекторов river – среднее число "
    "срабатываний, умноженное на 100; KSWIN считался на 40 потоках каждой части из-за времени счёта.",
)
figure(
    "h1",
    "Ложные тревоги на парк при штатных порогах в зависимости от автокорреляции ошибки: а – гауссов шум; б – шум $t_3$",
)
para(
    "На независимой ошибке штатные пороги наших детекторов близки к номиналу: 0,05–0,15 на парк. Уже при "
    "φ = 0,3 CUSUM даёт 7,5 ложной тревоги на парк, при φ = 0,6 – 66,5, при φ = 0,9 – 98, то есть почти каждая "
    "исправная модель срабатывает раз в период. ADWIN растёт с 0,1 до 61 и 464, а Page–Hinkley и KSWIN с "
    "настройками по умолчанию дают 44 и 88 тревог даже на независимой ошибке. Тяжёлые хвосты сами по себе "
    "ломают пороги: при φ = 0 и шуме $t_3$ EWMA даёт 31,6 тревоги. Гипотеза 1 подтверждается: без калибровки "
    "число ложных тревог на парке неуправляемо."
)

heading("4.2 Гипотеза 2: уровень калибровки", level=2)
para(
    "На нулевых данных для каждой схемы бутстрепа считалась доля периодов с $p \\le$ 0,05 и $p \\le$ 0,0005. В "
    f"таблице {tab('h2')} приведено отношение факт/номинал для CUSUM с $k$ = 0,5; на рисунке {fig('h2')} – оно же "
    "с интервалами."
)
table(
    "h2",
    "Отношение факт/номинал для CUSUM (k = 0,5) на уровнях 0,05 / 0,0005",
    ["φ", "Повторов", "Независимый", "Блочный (MBB)", "Стационарный (SB)", "AR-sieve"],
    T["h2"],
    size=11,
    first_left=False,
)
figure(
    "h2",
    "Фактический уровень калибровки относительно номинала: а – уровень 0,05 (одна модель); б – уровень "
    "0,0005 (парк из 100 моделей); серая полоса – отклонение не более чем в 2 раза, отрезки – 95 %-е интервалы",
)
para(
    "Независимый бутстреп на автокоррелированной ошибке бесполезен: при φ ≥ 0,6 частота ложных тревог выше "
    "номинала в 19–20 раз на уровне 0,05 и в 1200–1960 раз на уровне 0,0005. Блочный и стационарный бутстреп "
    "держат уровень 0,05 с завышением в 1,9–2,9 раза, но на уровне парка завышают его в 7–26 раз. AR-sieve "
    "отклоняется от номинала в 1,1–1,3 раза на уровне 0,05 и в 1,2–3 раза на уровне 0,0005."
)
q = T["tail"]
para(
    "Причину провала блочных схем показывает рисунок "
    f"{fig('tail')}: на одной и той же референсной выборке распределение максимума CUSUM, построенное блочным бутстрепом, "
    "спадает быстрее истинного. Квантиль уровня 0,9995 у блочного бутстрепа равен "
    + f"{q['q9995']['блочный (MBB)']:.1f}".replace(".", ",")
    + ", у истинного распределения – "
    + f"{q['q9995']['истина']:.1f}".replace(".", ",")
    + ", у AR-sieve – "
    + f"{q['q9995']['AR-sieve']:.1f}".replace(".", ",")
    + ". Блоки референсной выборки можно переставить, но нельзя получить всплеск сильнее того, что в референсной выборке был. Для уровня "
    "0,0005 решают как раз редкие всплески, которые в 2000 точках референсной выборки могли не встретиться. Это частный случай "
    f"известной несостоятельности бутстрепа для максимумов {cite('bickel2008')}."
)
figure(
    "tail",
    "Хвост распределения максимума CUSUM за период (φ = 0,6): истинное распределение и два бутстреп-приближения "
    "по одной референсной выборке",
)
para(
    f"Таблица {tab('sens')} показывает, что результат не зависит от второстепенных настроек. Изменение длины блока "
    "вдвое в обе стороны блочный бутстреп не спасает; длинная референсная выборка (8000 ч) помогает всем схемам, потому что в "
    "ней больше редких всплесков. Короткая референсная выборка (500 ч) и тяжёлые хвосты портят и AR-sieve."
)
table(
    "sens",
    "Отношение факт/номинал на уровне 0,0005 для CUSUM (k = 0,5) при φ = 0,6",
    ["Условия", "Повторов", "Независимый", "MBB", "SB", "AR-sieve"],
    T["h2_sens"],
    size=11,
    note="Примечание – При 5000 повторов на уровне 0,0005 ожидается 2,5 превышения, поэтому значения около "
    "единицы оцениваются грубо (например, 0,4 и 2,3 для двух сидов AR-sieve).",
)
heading("4.3 Тяжёлые хвосты", level=2)
para(
    "При шуме $t_3$ AR-sieve с остатками референсной выборки завышает уровень 0,0005 в 7–75 раз по той же причине: остатков "
    "референсной выборки недостаточно, чтобы воспроизвести хвост. Вариант AR-sieve с подобранными t-инновациями решает эту "
    f"проблему (таблица {tab('tails')}, рисунок {fig('tails')}): завышение не больше 2 раз при референсной выборке 2000 ч и "
    "практически номинал при референсной выборке 8000 ч. На гауссовой ошибке этот вариант не хуже обычного AR-sieve. Оговорка: на "
    "этих данных модель t-инноваций совпадает с тем, как данные сгенерированы; на реальной ошибке это нужно "
    "проверить."
)
table(
    "tails",
    "Отношение факт/номинал на уровнях 0,05 / 0,0005: AR-sieve с остатками референсной выборки и с t-инновациями",
    [
        "Шум",
        "φ",
        "Референсная выборка",
        "Детектор",
        "Повторов",
        "Остатки референсной выборки",
        "t-инновации",
    ],
    T["tails"],
    size=10,
    first_left=False,
)
figure(
    "tails",
    "Уровень калибровки на ошибке с тяжёлыми хвостами: а – уровень 0,05; б – уровень 0,0005",
)

heading("4.4 Гипотеза 3: задержка при одинаковом уровне", level=2)
para(
    "Сдвиг среднего на δ начинался в случайный момент между 3-ми и 15-ми сутками периода. Пороги всех детекторов "
    "откалиброваны AR-sieve по 10 000 траекторий, то есть сравнение идёт при одинаковом фактическом уровне. В таблице "
    f"{tab('h3')} – доля найденных до конца периода и медианная задержка для парка из 100 моделей; на рисунке "
    f"{fig('h3')} – они же и зависимость задержки от размера парка."
)
table(
    "h3",
    "Доля найденных изменений / медианная задержка, ч (K = 100, калибровка AR-sieve)",
    ["φ", "Метод", "δ = 0,25", "δ = 0,5", "δ = 1"],
    T["h3"],
    size=10,
    first_left=False,
)
figure(
    "h3",
    "Обнаружение ухудшения при одинаковом уровне: а, б – доля найденных изменений в зависимости от величины "
    "сдвига; в – медианная задержка в зависимости от числа моделей в парке",
)
para(
    "CUSUM находит крупный сдвиг (1 sd) в 2–4 раза быстрее теста средней в непересекающихся окнах: 39 ч против "
    "162 ч при φ = 0,3 и 80 ч против 188 ч при φ = 0,6. На сдвиге 0,5 sd при φ = 0,6 CUSUM с $k$ = 0,25 находит "
    "84 % изменений, тест средней – 54 %. Поправку $k$ нужно согласовать с размером сдвига, который важно ловить: "
    "$k$ = 0,5 быстрее на крупных сдвигах, $k$ = 0,25 – на средних. Скользящее среднее за 168 ч близко к CUSUM, "
    "поэтому оно остаётся сильной базовой линией. Поправка на размер парка увеличивает задержку умеренно: у CUSUM "
    "с 40 ч при одной модели до 80 ч при ста. Whitening со штатным порогом при φ = 0,6 находит 7 % сдвигов 0,5 sd: "
    "AR-фильтр превращает постоянный сдвиг в сдвиг остатков, уменьшенный в $1-\\varphi$ раз. При φ = 0,9 все "
    "детекторы теряют мощность, потому что сильно автокоррелированная ошибка сама похожа на сдвиги. Гипотеза 3 "
    "подтверждается по отношению к тесту средней в непересекающихся окнах."
)

heading("4.5 Гипотеза 4: допуск", level=2)
para(
    "Среднее ошибки сдвигалось на δ с начала периода, допуск – 0,25 sd: сдвиги до 0,25 считаются безвредными, "
    f"тревога на них означает лишнее переобучение. Результаты для парка из 100 моделей – в таблице {tab('h4')} и "
    f"на рисунке {fig('h4')}."
)
table(
    "h4",
    "Доля периодов с тревогой при постоянном сдвиге (допуск 0,25 sd, K = 100, калибровка AR-sieve)",
    [
        "φ",
        "δ",
        "CUSUM с допуском",
        "CUSUM без допуска",
        "Тест средней с допуском",
        "Тест средней без допуска",
        "Правило 168 ч",
        "ADWIN",
        "Page–Hinkley",
    ],
    T["h4"],
    size=9,
    first_left=False,
)
figure(
    "h4",
    "Доля периодов с тревогой в зависимости от постоянного сдвига ошибки: а – φ = 0,3; б – φ = 0,6",
)
para(
    "На безвредных сдвигах калибровка с допуском почти не тревожит: 0–0,1 % периодов. Без допуска CUSUM тревожит "
    "в 6–7 % периодов на сдвиге 0,25 sd, тест средней – в 8–28 %. Простое правило по скользящему среднему без "
    "статистики срабатывает в 16–99 % периодов, ADWIN – в 4–88 %, Page–Hinkley – в 72–98 %: детекторы river видят "
    "скачок между референсной выборкой и периодом и о допуске ничего не знают. Вредный сдвиг 1 sd находят все методы. Цена "
    "допуска – меньшая мощность у его границы: при сдвиге 0,5 sd CUSUM с допуском находит 20–44 % изменений против "
    "66–88 % без допуска. Гипотеза 4 подтверждается."
)

heading("4.6 Парк: общий фактор и вычитание медианы", level=2)
para(
    "Парк из 100 моделей: ошибки связаны общим фактором с долей дисперсии ρ и медленной автокорреляцией 0,9. "
    "Сценарии: изменений нет; у 10 % моделей сдвиг 0,5 sd; общее событие – все модели на 48 ч сдвинуты на 1 sd. "
    f"Детектор – CUSUM с $k$ = 0,25, калибровка AR-sieve. Результаты – в таблице {tab('fleet')} и на рисунке "
    f"{fig('fleet')}."
)
table(
    "fleet",
    "Парк из 100 моделей: ложные тревоги и мощность (номинал E[V] = 0,05)",
    [
        "Сценарий",
        "ρ",
        "Ошибка",
        "Повторов",
        "E[V], Бонф.",
        "P(V ≥ 3), Бонф.",
        "Мощность, Бонф.",
        "E[V], BH",
        "P(V ≥ 3), BH",
        "Мощность, BH",
    ],
    T["fleet"],
    size=9,
)
figure(
    "fleet",
    "Решение по парку: а – ложные тревоги на парк в зависимости от сценария и обработки ошибки; б – доля "
    "найденных ухудшившихся моделей",
)
para(
    "На независимых моделях Бонферрони держит номинал: 0,03 ложной тревоги на парк. Сильный медленный общий "
    "фактор ломает калибровку отдельных моделей (0,62 при ρ = 0,6): модель AR одной модели не описывает общую "
    "составляющую. Общее событие даёт 2,19 ложной тревоги на парк и пачку из трёх и более тревог в 37 % "
    "периодов, а процедура BH превращает его в 39 ложных тревог: малые p-значения многих моделей тянут друг "
    "друга. Вычитание медианы по парку решает обе проблемы: 0,03–0,10 ложной тревоги на парк в любом сценарии и "
    "ни одной пачки. Мощность при этом растёт: при ρ = 0,6 медиана находит 99 % ухудшившихся моделей, исходная "
    "ошибка – 23 %. При ρ = 0 вычитание медианы немного теряет мощность (68 % против 79 %), потому что добавляет "
    "в ошибку шум медианы. BH находит больше изменений, чем Бонферрони, но контролирует другую меру и без "
    "медианы опасна при общем событии."
)

heading("4.7 Сезонность", level=2)
para(
    f"Ошибка содержала суточную сезонность с амплитудой 0,5 или 1 sd поверх AR(1) с φ = 0,6 (таблица {tab('season')}, "
    f"рисунок {fig('season')})."
)
table(
    "season",
    "Сезонность: уровень и мощность CUSUM (k = 0,5), калибровка AR-sieve",
    [
        "Амплитуда, sd",
        "Обработка",
        "Уровень 0,05",
        "Уровень 0,0005",
        "Мощность при δ = 0,5, K = 100",
    ],
    T["season"],
    size=10,
    first_left=False,
)
figure(
    "season",
    "Сезонность ошибки: а – фактический уровень при номинале 0,05; б – мощность при сдвиге 0,5 sd",
)
para(
    "Уровень держится при любой обработке, но без вычитания сезонности калибровка становится консервативной, и "
    "при амплитуде 1 sd мощность падает до 18 %. Вычитание профиля по часу суток и STL дают одинаковый результат: "
    "53–55 % найденных сдвигов при уровне парка. Профиль по часу проще и не требует STL на каждом шаге."
)

heading("4.8 Границы применимости", level=2)
para(
    "Метод проверяет рост среднего ошибки. В таблице "
    f"{tab('nuis')} показано, как он реагирует на изменения без роста среднего: рост автокорреляции и рост "
    "дисперсии."
)
table(
    "nuis",
    "Доля периодов с тревогой на уровнях 0,05 / 0,0005 при изменениях без роста среднего",
    ["Изменение", "CUSUM, k = 0,5", "EWMA, λ = 0,2", "Тест средней, 168 ч"],
    T["nuisance"],
    size=11,
)
para(
    "CUSUM и EWMA реагируют на рост разброса: 11–20 % периодов с тревогой на уровне парка. Тест средней за 168 ч "
    "устойчивее (3–6 %). Если рост разброса ошибки считается ухудшением, это полезный сигнал; если нет, его нужно "
    "отделять отдельной проверкой дисперсии."
)

heading("4.9 Сводка по гипотезам", level=2)
table(
    "summary",
    "Вердикты по гипотезам на синтетических данных",
    ["Гипотеза", "Вердикт", "Главное число"],
    [
        [
            "1. Проблема",
            "подтверждается",
            "φ = 0,6: 66,5 ложной тревоги на парк против 0,05; ADWIN – 61",
        ],
        [
            "2. Калибровка",
            "подтверждается для AR-sieve; блочные схемы не держат малые уровни",
            "0,0005: AR-sieve ×1,2–3, с t-инновациями на шуме t3 ×0,8–2; MBB ×7–26",
        ],
        [
            "3. Задержка",
            "подтверждается против теста средней в окнах",
            "сдвиг 1 sd: 80 ч против 188 ч; скользящее среднее близко к CUSUM",
        ],
        [
            "4. Допуск",
            "подтверждается",
            "безвредные сдвиги: 0–0,1 % тревог против 16–99 % у простого правила",
        ],
        [
            "Общий фактор",
            "решается вычитанием медианы",
            "общее событие: 2,19 → 0,10 ложной тревоги на парк",
        ],
        ["Границы", "реакция на рост дисперсии", "CUSUM: 11–18 % периодов с тревогой"],
    ],
    widths=[3.2, 5.8, 7.5],
)

# ------------------------------------------------------------------ 5 пайплайн
heading("5 Пайплайн дальнейшей работы")
para(
    f"Эксперименты определили пайплайн, показанный на рисунке {fig('pipeline')}. Его шаги и параметры приведены в "
    f"таблице {tab('pipe')}; для каждого шага указано, какой результат его обосновывает."
)
table(
    "pipe",
    "Шаги пайплайна",
    ["Шаг", "Что делается", "Параметры", "Обоснование"],
    [
        [
            "1. Ошибка",
            "почасовая ошибка каждой модели парка",
            "абсолютная ошибка прогноза",
            "раздел 1.1",
        ],
        [
            "2. Медиана по парку",
            "вычитание медианы по моделям в тот же час; медианный ряд мониторится отдельно",
            "–",
            "подраздел 4.6",
        ],
        [
            "3. Сезонность",
            "вычитание профиля по часу суток, оценённого на референсной выборке",
            "сутки, 24 ч",
            "подраздел 4.7",
        ],
        [
            "4. Референсная выборка",
            "отрезок после обучения без изменений, не пересекается с периодом",
            "≥ 2000 ч, лучше 8000 ч",
            "таблицы 5, 6",
        ],
        [
            "5. Детектор",
            "CUSUM на отклонениях от референсной выборки; скользящее среднее 168 ч – базовая линия",
            "k = 0,25 (сдвиг 0,5 sd)",
            "подраздел 4.4",
        ],
        [
            "6. Калибровка",
            "AR($p$) по AIC с t-инновациями, траектория на периоде, сдвиг на допуск",
            "p ≤ 10; B ≥ 2K/α",
            "подразделы 4.2, 4.3",
        ],
        [
            "7. Допуск",
            "граница существенного ухудшения",
            "0,25 sd, далее из цены переобучения",
            "подраздел 4.5",
        ],
        [
            "8. Решение",
            "Бонферрони по парку; BH только после вычитания медианы",
            "α = 0,05 на парк за 30 сут",
            "подразделы 1.2, 4.6",
        ],
        [
            "9. Действие",
            "тревога – основание для проверки модели инженером",
            "–",
            "обзор литературы",
        ],
    ],
    widths=[3.0, 6.0, 3.8, 3.7],
    size=10,
)
para("Следующие шаги работы:")
bullets(
    [
        (
            "перенести пайплайн на промышленные данные (SCADA ветропарков Kelmarsh и Penmanshiel, набор CARE): измерить "
            "автокорреляцию и хвосты реальной ошибки и проверить, верна ли для неё модель AR с t-инновациями;"
        ),
        (
            "проверить калибровку при неверной модели ошибки, в том числе при медленном общем факторе и смене "
            "сезонного профиля;"
        ),
        "добавить отдельную проверку дисперсии ошибки, чтобы разделять рост разброса и рост среднего;",
        "вывести допуск из цены переобучения и сравнить метод с периодическим переобучением в единицах стоимости;",
        (
            f"построить последовательный вариант на e-детекторах {cite('shin2024')} по образцу прототипа "
            f"{cite('timans2025')} как запасной путь, если оконный вариант окажется недостаточным."
        ),
    ]
)

# ------------------------------------------------------------------ заключение
heading("ЗАКЛЮЧЕНИЕ", center=True)
para(
    "На синтетических данных с известными точками изменения проверены четыре гипотезы обзора. Проблема реальна: "
    "штатные пороги детекторов на автокоррелированной ошибке дают на парке из 100 моделей десятки ложных тревог "
    "за месяц при допустимых 0,05. Калибровка траектории детектора бутстрепом референсной выборки решает её, но только если бутстреп "
    "способен порождать редкие всплески: блочные схемы из литературы на уровне парка завышают частоту ложных "
    "тревог в 7–26 раз, а AR-sieve, с t-инновациями и на тяжёлых хвостах, удерживает её с точностью до 1–3 раз."
)
para(
    "При одинаковом уровне CUSUM находит крупные ухудшения в 2–4 раза быстрее теста средней, допуск убирает "
    "тревоги на безвредных изменениях, а вычитание медианы по парку устраняет пачки ложных тревог от общих "
    "событий и повышает мощность при связанных моделях. Из этих результатов собран пайплайн раздела 5. Главные "
    "открытые вопросы – поведение калибровки на реальной ошибке, точное попадание в номинал на малых уровнях и "
    "разделение роста среднего и роста разброса ошибки."
)

# ------------------------------------------------------------------ источники
heading("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", center=True)
for i, k in enumerate(CITED, 1):
    p = para(f"{i}. {REFS[k]}", indent=True)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
missing = set(REFS) - set(CITED)
assert not missing, missing

out = HERE / "Отчет_проверка_методики.docx"
doc.save(out)
print("saved", out, "refs", len(CITED), "eq", EQ[0])
_ = (WD_SECTION, WD_BREAK)
