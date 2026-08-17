# -*- coding: utf-8 -*-
import json, re, copy
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import zotero_fields as zf

MS = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev\manuscript"

FONT = "Times New Roman"
BODY_SIZE = Pt(12)

# ---------------------------------------------------------------- helpers
def set_default_style(doc):
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = BODY_SIZE
    rpr = style.element.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), FONT)
    pf = style.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_after = Pt(6)

def set_margins(doc):
    for section in doc.sections:
        section.page_height = Cm(29.7)
        section.page_width = Cm(21.0)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)

def add_page_number_field(paragraph):
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)

def add_footer_pagenum(doc):
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(p)

def add_run(paragraph, text, bold=False, italic=False, size=None, superscript=False, underline=False):
    run = paragraph.add_run(text)
    run.font.name = FONT
    run.bold = bold
    run.italic = italic
    run.underline = underline
    run.font.size = size or BODY_SIZE
    if superscript:
        run.font.superscript = True
        run.font.size = Pt(12)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), FONT)
    return run

CITE_RE = re.compile(r"\u27e6([\d,]+)\u27e7")
NUM_TO_TOKEN = {v: k for k, v in zf.refnum.items()}

def _insert_citation(p, nums_str, size):
    nums = [int(x) for x in nums_str.split(",")]
    tokens = [NUM_TO_TOKEN[n] for n in nums]
    zf.add_zotero_citation_run(p, tokens, add_run, size=size)

# ---------------------------------------------------------- SEQ captions / REF cross-references
# Figures and tables are numbered with real Word SEQ fields (Insert > Caption
# equivalent), each wrapped in a bookmark; inline prose mentions use REF
# fields pointing at those bookmarks. Renumbering (adding/removing/reordering
# a figure or table) is then just Ctrl+A, F9 in Word -- nothing is hand-typed.
# The cached_number given here is only the value shown before the first
# refresh; it is set to match this script's own figure/table order so the
# document already reads correctly even without pressing F9.
FIG_BOOKMARKS = {
    "prisma":       ("bm_fig_prisma", 1),
    "evidmap":      ("bm_fig_evidmap", 2),
    "trafficlight": ("bm_fig_trafficlight", 3),
    "sroc":         ("bm_fig_sroc", 4),
}
TAB_BOOKMARKS = {
    "searchstrings": ("bm_tbl_searchstrings", 1),
    "studychar":     ("bm_tbl_studychar", 2),
    "diagperf":      ("bm_tbl_diagperf", 3),
    "grade":         ("bm_tbl_grade", 4),
    "highrob":       ("bm_tbl_highrob", 5),
}

_bm_id_counter = [500]

def add_seq_caption(doc, label, bookmark_name, cached_number, description, size=Pt(10.5), bold=True):
    p = doc.add_paragraph()
    add_run(p, f"{label} ", bold=bold, size=size)
    bm_id = str(_bm_id_counter[0]); _bm_id_counter[0] += 1
    bm_start = OxmlElement("w:bookmarkStart")
    bm_start.set(qn("w:id"), bm_id)
    bm_start.set(qn("w:name"), bookmark_name)
    p._p.append(bm_start)
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = f" SEQ {label} \\* ARABIC "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    add_run(p, str(cached_number), bold=bold, size=size)
    run2 = p.add_run()
    fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")
    run2._r.append(fld3)
    bm_end = OxmlElement("w:bookmarkEnd")
    bm_end.set(qn("w:id"), bm_id)
    p._p.append(bm_end)
    add_run(p, f". {description}", bold=bold, size=size)
    return p

def add_ref_field(p, bookmark_name, cached_number, size=None):
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = f" REF {bookmark_name} \\h "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    add_run(p, str(cached_number), size=size)
    run2 = p.add_run()
    fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")
    run2._r.append(fld3)

REF_RE = re.compile(r"\{(FIGREF|TABREF):(\w+)\}")
INLINE_MARKER_RE = re.compile(r"\u27e6([\d,]+)\u27e7|\{(FIGREF|TABREF):(\w+)\}")

def _insert_inline_marker(p, m, size):
    if m.group(1) is not None:
        _insert_citation(p, m.group(1), size)
    else:
        kind, key = m.group(2), m.group(3)
        table = FIG_BOOKMARKS if kind == "FIGREF" else TAB_BOOKMARKS
        bookmark_name, cached_number = table[key]
        add_ref_field(p, bookmark_name, cached_number, size=size)

def add_paragraph_with_citations(doc_or_cell, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None,
                                  space_after=Pt(10), first_line_indent=None):
    p = doc_or_cell.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = space_after
    if first_line_indent is not None:
        p.paragraph_format.first_line_indent = first_line_indent
    pos = 0
    for m in INLINE_MARKER_RE.finditer(text):
        if m.start() > pos:
            add_run(p, text[pos:m.start()], size=size)
        _insert_inline_marker(p, m, size)
        pos = m.end()
    if pos < len(text):
        add_run(p, text[pos:], size=size)
    return p

def add_heading_chapter(doc, roman, title):
    doc.add_page_break()
    p = doc.add_paragraph(style=doc.styles["Heading 1"])
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    p.paragraph_format.page_break_before = False
    add_run(p, f"CHAPTER {roman} {title.upper()}", bold=True, size=Pt(12))
    return p

def add_subheading(doc, number, title):
    p = doc.add_paragraph(style=doc.styles["Heading 2"])
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    add_run(p, f"{number}  {title}", bold=True, size=Pt(12))
    return p

def configure_heading_styles(doc):
    h1 = doc.styles["Heading 1"]
    h1.font.name = FONT
    h1.font.size = Pt(12)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_before = Pt(0)
    h2 = doc.styles["Heading 2"]
    h2.font.name = FONT
    h2.font.size = Pt(12)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

def add_bullet(doc, text, size=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    pos = 0
    for m in CITE_RE.finditer(text):
        if m.start() > pos:
            add_run(p, text[pos:m.start()], size=size)
        _insert_citation(p, m.group(1), size)
        pos = m.end()
    if pos < len(text):
        add_run(p, text[pos:], size=size)
    return p

def add_numbered(doc, text, size=None):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    add_run(p, text, size=size)
    return p

def set_cell_text(cell, text, bold=False, size=Pt(10), align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    add_run(p, str(text), bold=bold, size=size)

def set_cell_citation(cell, ref_num, size=Pt(8.5), align=WD_ALIGN_PARAGRAPH.CENTER):
    """Put a live Zotero-linked citation field (not plain text) in a table cell,
    so the reference number shown updates automatically with the rest of the
    document when Zotero refreshes citations, and is counted among the
    document's live citations rather than being inert text."""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    token = NUM_TO_TOKEN[int(ref_num)]
    zf.add_zotero_citation_run(p, [token], add_run, size=size)

def style_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)

print("helpers loaded")

# ================================================================== BUILD
doc = Document()
set_margins(doc)
set_default_style(doc)
configure_heading_styles(doc)
add_footer_pagenum(doc)

content = open(f"{MS}\\draft_content_numbered.md", encoding="utf-8").read()

def extract_section(tag):
    pattern = rf"# {tag}\n\n(.*?)(?=\n# [A-Z]|\Z)"
    m = re.search(pattern, content, re.S)
    return m.group(1).strip() if m else ""

title_text = extract_section("TITLE").strip()
abstract_text = extract_section("ABSTRACT").strip()

# ---------------------------------------------------------------- TITLE PAGE
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
add_run(tp, "Systematic Review", size=Pt(12))

for _ in range(2):
    doc.add_paragraph()

ptitle = doc.add_paragraph()
ptitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(ptitle, title_text, bold=True, size=Pt(13))

for _ in range(3):
    doc.add_paragraph()

plogo = doc.add_paragraph()
plogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = plogo.add_run()
run.add_picture(f"{MS}\\ui_logo_clean.png", width=Cm(4.6))

pfak = doc.add_paragraph()
pfak.alignment = WD_ALIGN_PARAGRAPH.CENTER
pfak.paragraph_format.space_before = Pt(6)
add_run(pfak, "FAKULTAS", size=Pt(11))
pked = doc.add_paragraph()
pked.alignment = WD_ALIGN_PARAGRAPH.CENTER
pked.paragraph_format.space_after = Pt(0)
add_run(pked, "KEDOKTERAN", bold=True, size=Pt(16))

for _ in range(3):
    doc.add_paragraph()

pauth = doc.add_paragraph()
pauth.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(pauth, "dr. Syahputra Parlindungan", size=Pt(12))
pnpm = doc.add_paragraph()
pnpm.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(pnpm, "[NPM]", size=Pt(12))

for _ in range(2):
    doc.add_paragraph()

psup = doc.add_paragraph()
psup.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(psup, "Supervisor:", bold=True, size=Pt(12))
psup2 = doc.add_paragraph()
psup2.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(psup2, "[Supervisor Name]", size=Pt(12))

for _ in range(4):
    doc.add_paragraph()

for line in ["REFRACTION AND CONTACT LENS DIVISION", "DEPARTMENT OF OPHTHALMOLOGY",
             "FACULTY OF MEDICINE UNIVERSITAS INDONESIA", "CIPTO MANGUNKUSUMO GENERAL HOSPITAL", "2026"]:
    pl = doc.add_paragraph()
    pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pl.paragraph_format.space_after = Pt(0)
    add_run(pl, line, bold=True, size=Pt(12))

# ---------------------------------------------------------------- ABSTRACT
doc.add_page_break()
ph = doc.add_paragraph()
ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(ph, "ABSTRACT", bold=True, size=Pt(13))
doc.add_paragraph()

for para in abstract_text.split("\n\n"):
    para = para.strip()
    if not para:
        continue
    if para.lower().startswith("keywords"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        add_run(p, para, italic=True)
    else:
        add_paragraph_with_citations(doc, para)

print("title + abstract done")

# ---------------------------------------------------------------- TOC
doc.add_page_break()
pt = doc.add_paragraph()
pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(pt, "TABLE OF CONTENTS", bold=True, size=Pt(13))
doc.add_paragraph()

toc_p = doc.add_paragraph()
run = toc_p.add_run()
fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
instr.text = 'TOC \\o "1-2" \\h \\z \\u'
fld_sep = OxmlElement("w:fldChar"); fld_sep.set(qn("w:fldCharType"), "separate")
txt = OxmlElement("w:t"); txt.text = "Right-click and choose Update Field to generate the table of contents."
fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_sep); run._r.append(txt); run._r.append(fld_end)

def add_toc_like_field(doc, heading, switches, placeholder):
    doc.add_page_break()
    ph = doc.add_paragraph()
    ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(ph, heading, bold=True, size=Pt(13))
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = switches
    fld_sep = OxmlElement("w:fldChar"); fld_sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t"); txt.text = placeholder
    fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_sep); run._r.append(txt); run._r.append(fld_end)

add_toc_like_field(doc, "LIST OF FIGURES", 'TOC \\h \\z \\c "Figure"',
                    "Right-click and choose Update Field to generate the list of figures.")
add_toc_like_field(doc, "LIST OF TABLES", 'TOC \\h \\z \\c "Table"',
                    "Right-click and choose Update Field to generate the list of tables.")

print("toc done")

# ---------------------------------------------------------------- helpers for tables/figures
def insert_table1(doc):
    bm, n = TAB_BOOKMARKS["searchstrings"]
    add_seq_caption(doc, "Table", bm, n, "Search strings and number of records retrieved per database", size=Pt(11))
    rows_data = [
        ("Europe PMC",
         '(TITLE:"artificial intelligence" OR ABSTRACT:"artificial intelligence" OR TITLE:"machine learning" OR '
         'ABSTRACT:"machine learning" OR TITLE:"deep learning" OR ABSTRACT:"deep learning" OR TITLE:"neural network*" OR '
         'ABSTRACT:"neural network*" OR TITLE:algorithm* OR ABSTRACT:algorithm*) AND (TITLE:"refractive error*" OR '
         'ABSTRACT:"refractive error*" OR TITLE:myopia OR ABSTRACT:myopia OR TITLE:hyperopia OR ABSTRACT:hyperopia OR '
         'TITLE:astigmatism OR ABSTRACT:astigmatism OR TITLE:ametropia OR ABSTRACT:ametropia OR TITLE:"spherical equivalent" '
         'OR ABSTRACT:"spherical equivalent" OR TITLE:presbyopia OR ABSTRACT:presbyopia) AND (TITLE:detect* OR '
         'ABSTRACT:detect* OR TITLE:diagnos* OR ABSTRACT:diagnos* OR TITLE:screen* OR ABSTRACT:screen* OR TITLE:predict* '
         'OR ABSTRACT:predict* OR TITLE:classif* OR ABSTRACT:classif* OR TITLE:manage* OR ABSTRACT:manage* OR '
         'TITLE:treatment OR ABSTRACT:treatment OR TITLE:control OR ABSTRACT:control OR TITLE:monitor* OR ABSTRACT:monitor*)',
         "931"),
        ("ScienceDirect",
         'TITLE-ABS-KEY("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network" OR '
         'algorithm) AND ("refractive error" OR myopia OR hyperopia OR astigmatism)',
         "341"),
        ("Scopus",
         'TITLE-ABS-KEY(("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network*" OR '
         '"convolutional neural network*" OR "support vector machine" OR algorithm*) AND ("refractive error*" OR myopia '
         'OR "short-sightedness" OR "near-sightedness" OR hyperopia OR "far-sightedness" OR astigmatism OR ametropia OR '
         '"spherical equivalent" OR presbyopia) AND (detect* OR diagnos* OR screen* OR predict* OR classif* OR manage* '
         'OR treatment OR control OR monitor*))',
         "2,570"),
        ("PubMed",
         '("artificial intelligence"[MeSH Terms] OR "machine learning"[MeSH Terms] OR "deep learning"[MeSH Terms] OR '
         '"neural networks, computer"[MeSH Terms] OR "artificial intelligence"[Title/Abstract] OR "machine '
         'learning"[Title/Abstract] OR "deep learning"[Title/Abstract] OR "neural network*"[Title/Abstract] OR '
         '"convolutional neural network*"[Title/Abstract] OR algorithm*[Title/Abstract]) AND ("refractive '
         'errors"[MeSH Terms] OR "refractive error*"[Title/Abstract] OR myopia[MeSH Terms] OR myopia[Title/Abstract] OR '
         'hyperopia[MeSH Terms] OR hyperopia[Title/Abstract] OR astigmatism[MeSH Terms] OR astigmatism[Title/Abstract] OR '
         'ametropia[Title/Abstract] OR "spherical equivalent"[Title/Abstract] OR presbyopia[MeSH Terms]) AND '
         '(detect*[Title/Abstract] OR diagnos*[Title/Abstract] OR screen*[Title/Abstract] OR predict*[Title/Abstract] OR '
         'classif*[Title/Abstract] OR manage*[Title/Abstract] OR treatment[Title/Abstract] OR control[Title/Abstract] OR '
         'monitor*[Title/Abstract])',
         "1,099"),
        ("medRxiv",
         'Abstract/Title: "artificial intelligence" OR "machine learning" OR "deep learning" AND Abstract/Title: '
         '"refractive error" OR myopia',
         "56"),
        ("Cochrane Central Register of Controlled Trials",
         '(("artificial intelligence" OR "machine learning" OR "deep learning" OR (neural NEXT network*) OR algorithm*) '
         'AND ("refractive error*" OR myopia OR hyperopia OR astigmatism OR ametropia OR "spherical equivalent" OR '
         'presbyopia) AND (detect* OR diagnos* OR screen* OR predict* OR classif* OR manage* OR treatment OR control OR '
         'monitor*)):ti,ab,kw',
         "112"),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    style_table_borders(table)
    hdr = table.rows[0].cells
    set_cell_text(hdr[0], "Database", bold=True)
    set_cell_text(hdr[1], "Search string", bold=True)
    set_cell_text(hdr[2], "Records", bold=True)
    table.columns[0].width = Cm(2.6)
    table.columns[1].width = Cm(11.5)
    table.columns[2].width = Cm(1.7)
    for db, query, hits in rows_data:
        row = table.add_row().cells
        set_cell_text(row[0], db, size=Pt(10))
        set_cell_text(row[1], query, size=Pt(8.5))
        set_cell_text(row[2], hits, size=Pt(10), align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()

def set_section_landscape(section, landscape=True):
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width, section.page_height = Cm(29.7), Cm(21.0)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

def insert_table3(doc):
    land_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_landscape(land_section, landscape=True)
    bm, n = TAB_BOOKMARKS["studychar"]
    add_seq_caption(doc, "Table", bm, n, "Characteristics of the 55 included studies", size=Pt(11))
    note = doc.add_paragraph()
    add_run(note, "No. is the sequential study number used in the text; Ref. is the citation number in the reference list.", italic=True, size=Pt(9))
    rows = json.load(open(f"{MS}\\table3_rows.json", encoding="utf-8"))
    rows.sort(key=lambda r: r["no"])
    cols = ["No.", "Ref.", "Study", "Country/setting", "Sample size", "AI method", "Modality", "Target condition", "Reference standard", "Key diagnostic metric"]
    table = doc.add_table(rows=1, cols=len(cols))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    style_table_borders(table)
    hdr = table.rows[0].cells
    for i, c in enumerate(cols):
        set_cell_text(hdr[i], c, bold=True, size=Pt(9))
    widths = [1.0, 1.0, 2.6, 2.9, 3.2, 2.3, 2.3, 4.6, 3.6, 2.8]
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    for row in rows:
        cells = table.add_row().cells
        vals = [row["no"], row["author_year"], row["country"], row["n"], row["ai_type"],
                row["modality"], row["target"], row["reference_standard"], row["metric"]]
        set_cell_text(cells[0], vals[0], size=Pt(8.5))
        set_cell_citation(cells[1], row["ref"], size=Pt(8.5))
        for i, v in enumerate(vals[1:], start=2):
            set_cell_text(cells[i], v, size=Pt(8.5))
    doc.add_paragraph()
    port_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_landscape(port_section, landscape=False)

def insert_figure_landscape(doc, path, fig_key, description, width_cm=25.0):
    land_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_landscape(land_section, landscape=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    bm, n = FIG_BOOKMARKS[fig_key]
    cap = add_seq_caption(doc, "Figure", bm, n, description)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    port_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_landscape(port_section, landscape=False)

def insert_figure(doc, path, fig_key, description, width_cm=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    bm, n = FIG_BOOKMARKS[fig_key]
    cap = add_seq_caption(doc, "Figure", bm, n, description)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()

def insert_figure_slot(doc, caption, note, height_cm=9.0):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    style_table_borders(tbl)
    cell = tbl.rows[0].cells
    cell[0].width = Cm(15.0)
    tbl.rows[0].height = Cm(height_cm)
    p = cell[0].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(int(height_cm * 14))
    add_run(p, note, italic=True, size=Pt(10.5))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(cap, caption, bold=True, size=Pt(10.5))
    doc.add_paragraph()

def insert_table4(doc):
    bm, n = TAB_BOOKMARKS["diagperf"]
    add_seq_caption(doc, "Table", bm, n, "Diagnostic performance by target condition", size=Pt(11))
    note = doc.add_paragraph()
    add_run(note, "Ranges reflect the highest sensitivity and specificity values reported by each study within the category, including different thresholds, subgroups, or model variants where a study reported more than one; they describe the spread across a heterogeneous literature rather than a pooled estimate.", italic=True, size=Pt(9))
    rows = json.load(open(f"{MS}\\table4_rows.json", encoding="utf-8"))
    cols = ["Target condition", "Studies (n)", "Sensitivity range (%)", "Specificity range (%)", "With external validation (n)", "High risk of bias (n)"]
    table = doc.add_table(rows=1, cols=len(cols))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    style_table_borders(table)
    hdr = table.rows[0].cells
    for i, c in enumerate(cols):
        set_cell_text(hdr[i], c, bold=True, size=Pt(9.5))
    widths = [5.5, 2.2, 3.0, 3.0, 3.3, 2.8]
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    for row in rows:
        cells = table.add_row().cells
        vals = [row["category"], row["n"], row["sens_range"], row["spec_range"], row["n_ext_val"], row["n_high_rob"]]
        for i, v in enumerate(vals):
            set_cell_text(cells[i], v, size=Pt(9.5), align=WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT)
    doc.add_paragraph()

def insert_table_grade(doc):
    bm, n = TAB_BOOKMARKS["grade"]
    add_seq_caption(doc, "Table", bm, n, "GRADE certainty of evidence, by target condition category", size=Pt(11))
    note = doc.add_paragraph()
    add_run(note, "Certainty ratings are left for the author to complete using the GRADE approach for diagnostic test accuracy; cells are intentionally blank in this draft.", italic=True, size=Pt(9))
    categories = [
        "Myopia status classification",
        "High myopia detection",
        "Pathologic myopia / maculopathy detection or grading",
        "Refraction value estimation",
        "Other",
    ]
    cols = ["Target condition category", "Studies (n)", "Risk of bias", "Inconsistency", "Indirectness", "Imprecision", "Publication bias", "Overall certainty"]
    table = doc.add_table(rows=1, cols=len(cols))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    style_table_borders(table)
    hdr = table.rows[0].cells
    for i, c in enumerate(cols):
        set_cell_text(hdr[i], c, bold=True, size=Pt(9))
    widths = [5.0, 1.8, 2.2, 2.2, 2.2, 2.2, 2.2, 2.5]
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    for cat in categories:
        cells = table.add_row().cells
        set_cell_text(cells[0], cat, size=Pt(9))
        for i in range(1, len(cols)):
            set_cell_text(cells[i], "", size=Pt(9), align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()

def insert_table5(doc):
    bm, n = TAB_BOOKMARKS["highrob"]
    add_seq_caption(doc, "Table", bm, n, "Studies rated at high overall risk of bias, by QUADAS-2 domain and nature of concern", size=Pt(11))
    rows = json.load(open(f"{MS}\\table5_rows.json", encoding="utf-8"))
    cols = ["Ref.", "Study", "Domain(s) rated high risk", "Nature of the concern"]
    table = doc.add_table(rows=1, cols=len(cols))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    style_table_borders(table)
    hdr = table.rows[0].cells
    for i, c in enumerate(cols):
        set_cell_text(hdr[i], c, bold=True, size=Pt(9.5))
    widths = [1.5, 3.2, 4.0, 7.5]
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    for row in rows:
        cells = table.add_row().cells
        vals = [row["ref"], row["study"], row["domains"], row["concern"]]
        for i, v in enumerate(vals):
            set_cell_text(cells[i], v, size=Pt(9))
    doc.add_paragraph()

MARKERS = {
    "[TABLE1]": lambda: insert_table1(doc),
    "[TABLE3]": lambda: insert_table3(doc),
    "[TABLE4]": lambda: insert_table4(doc),
    "[TABLE5]": lambda: insert_table5(doc),
    "[TABLE_GRADE]": lambda: insert_table_grade(doc),
    "[FIGURE1]": lambda: insert_figure(doc, f"{MS}\\figure1_prisma.png", "prisma",
                                        "PRISMA 2020 flow diagram of study identification and selection", width_cm=13.5),
    "[FIGURE_EVIDMAP]": lambda: insert_figure(doc, f"{MS}\\figure4_evidence_map.png", "evidmap",
                                        "Evidence map of the 55 included studies by target condition and input modality", width_cm=15.0),
    "[FIGURE_TRAFFICSLOT]": lambda: insert_figure_landscape(doc,
                                        f"{MS}\\quadas2_traffic_light_A4.png", "trafficlight",
                                        "QUADAS-2 traffic light plot by individual study, including the risk of bias by domain summary", width_cm=25.0),
    "[FIGURE_SROC]": lambda: insert_figure(doc, f"{MS}\\figure3_sroc.png", "sroc",
                                        "Sensitivity and specificity of the 55 included studies, by target condition and overall risk of bias", width_cm=12.5),
}

print("table/figure helpers ready")

# ---------------------------------------------------------------- CHAPTER BODY
ROMAN = {"I": "I", "II": "II", "III": "III", "IV": "IV", "V": "V"}
chapter_pattern = re.compile(r"# CHAPTER ([IVX]+)\n# (.+?)\n\n(.*?)(?=\n# CHAPTER [IVX]+|\Z)", re.S)

for m in chapter_pattern.finditer(content):
    roman, title, body = m.group(1), m.group(2).strip(), m.group(3)
    add_heading_chapter(doc, roman, title)

    blocks = re.split(r"\n\n+", body.strip())
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        if block in MARKERS:
            MARKERS[block]()
            continue
        sub_m = re.match(r"^## (\d\.\d)\s+(.+)$", block)
        if sub_m:
            add_subheading(doc, sub_m.group(1), sub_m.group(2))
            continue
        if block.startswith("Inclusion criteria:") or block.startswith("Exclusion criteria:"):
            label, rest = block.split(":", 1)
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(4)
            add_run(p, label + ":", bold=True)
            continue
        lines = block.split("\n")
        if all(re.match(r"^\d+\.\s", ln.strip()) for ln in lines if ln.strip()):
            for ln in lines:
                ln = ln.strip()
                if ln:
                    text = re.sub(r"^\d+\.\s", "", ln)
                    add_numbered(doc, text)
            continue
        if all(ln.strip().startswith("- ") for ln in lines if ln.strip()):
            for ln in lines:
                ln = ln.strip()
                if ln:
                    add_bullet(doc, ln[2:])
            continue
        joined = " ".join(ln.strip() for ln in lines if ln.strip())
        add_paragraph_with_citations(doc, joined, first_line_indent=Cm(0))

print("chapters done")

# ---------------------------------------------------------------- REFERENCES
add_heading_chapter_ref = doc.add_page_break()
prh = doc.add_paragraph(style=doc.styles["Heading 1"])
prh.alignment = WD_ALIGN_PARAGRAPH.CENTER
prh.paragraph_format.space_after = Pt(18)
add_run(prh, "REFERENCES", bold=True, size=Pt(12))

ref_data = json.load(open(f"{MS}\\references_ordered.json", encoding="utf-8"))
references = ref_data["references"]
ref_order = ref_data["order"]

bibl_props = json.dumps({"uncited": [], "omitted": [], "custom": []})

for i, (tok, ref) in enumerate(zip(ref_order, references), 1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-1.0)
    p.paragraph_format.space_after = Pt(8)
    if i == 1:
        run = p.add_run()
        fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
        instr.text = f" ADDIN ZOTERO_BIBL {bibl_props} CSL_BIBLIOGRAPHY "
        fld_sep = OxmlElement("w:fldChar"); fld_sep.set(qn("w:fldCharType"), "separate")
        run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_sep)
    add_run(p, f"{i}. ", size=Pt(11.5))
    add_run(p, ref, size=Pt(11.5))
    if i == len(references):
        run_end = p.add_run()
        fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
        run_end._r.append(fld_end)

print("references done, total:", len(references))

cp = doc.core_properties
cp.author = "Syahputra Parlindungan"
cp.last_modified_by = "Syahputra Parlindungan"
cp.title = title_text
cp.subject = "Systematic Review"
cp.comments = ""
cp.category = ""
cp.keywords = "artificial intelligence, deep learning, myopia, diagnostic accuracy, systematic review"

try:
    doc.save(f"{MS}\\SYSTEMATIC_REVIEW_MANUSCRIPT.docx")
    print("SAVED FINAL DOCX")
except PermissionError:
    doc.save(f"{MS}\\SYSTEMATIC_REVIEW_MANUSCRIPT_NEW.docx")
    print("Original file is locked (likely open in Word) -- saved to SYSTEMATIC_REVIEW_MANUSCRIPT_NEW.docx instead")




