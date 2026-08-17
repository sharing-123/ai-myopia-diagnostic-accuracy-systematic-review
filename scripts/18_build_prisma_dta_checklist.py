# -*- coding: utf-8 -*-
"""Build a standalone PRISMA-DTA reporting checklist mapped to this manuscript's sections.
Adapted from McInnes MDF, Moher D, Thombs BD, et al. Preferred Reporting Items for a
Systematic Review and Meta-analysis of Diagnostic Test Accuracy Studies: The PRISMA-DTA
Statement. JAMA. 2018;319(4):388-396.
"""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

MS = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev\manuscript"
OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev\PRISMA_DTA_Checklist.docx"

FONT = "Times New Roman"

def add_run(p, text, bold=False, italic=False, size=Pt(10)):
    r = p.add_run(text)
    r.font.name = FONT
    r.bold = bold
    r.italic = italic
    r.font.size = size
    rPr = r._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), FONT)
    return r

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

def set_cell(cell, text, bold=False, italic=False, size=Pt(9), align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    add_run(p, text, bold=bold, italic=italic, size=size)

# (section, item_no, item_topic, item_description, page_or_section, reported)
ITEMS = [
    ("TITLE", "1", "Title", "Identify the report as a systematic review (and meta-analysis, if applicable) of diagnostic test accuracy studies.", "Title page", "Yes"),
    ("ABSTRACT", "2", "Abstract", "Structured summary including, as applicable, background, objectives, data sources, eligibility criteria, index test(s), reference standard, rationale, methods for data synthesis, results, limitations, and conclusions.", "Abstract", "Yes"),
    ("INTRODUCTION", "3", "Rationale", "Describe the rationale for the review in the context of what is already known.", "Chapter I, Introduction, para. 1-3", "Yes"),
    ("INTRODUCTION", "4", "Objectives", "State the review question(s) explicitly in terms of participants, index test(s), reference standard, and target condition(s).", "Chapter I, Introduction, final para.; Methods 2.1 PICO", "Yes"),
    ("METHODS", "5", "Protocol and registration", "Indicate whether a review protocol exists and, if so, where it can be accessed, and provide the registration number and registry name.", "Methods 2.1, first sentence", "Partial (registration number left for the author to insert; PROSPERO placeholder present)"),
    ("METHODS", "6", "Eligibility criteria", "Specify study characteristics used as inclusion/exclusion criteria and provide rationale.", "Methods 2.2, Inclusion and Exclusion criteria lists", "Yes"),
    ("METHODS", "7", "Information sources", "Describe all information sources searched and the date last searched.", "Methods 2.1, para. 2", "Yes"),
    ("METHODS", "8", "Search strategy", "Present the full search strategy for at least one database, including limits used.", "Table 1", "Yes"),
    ("METHODS", "9", "Study selection", "State the process for selecting studies (screening, eligibility, included in the review) and, if applicable, in the meta-analysis.", "Methods 2.2, para. 1-2", "Yes"),
    ("METHODS", "10", "Data collection process", "Describe the method of data extraction and any processes for obtaining/confirming data from investigators.", "Methods 2.4", "Yes"),
    ("METHODS", "11", "Definitions used for data extraction", "List and define all variables for which data were sought, including positivity threshold(s) and index test(s), reference standard, target condition(s), and study design.", "Methods 2.1 PICO; Methods 2.4", "Yes"),
    ("METHODS", "12", "Risk of bias and applicability", "Describe methods used for assessing risk of bias and concerns regarding applicability, including tool(s) used, number of reviewers, and process for resolving disagreements.", "Methods 2.3", "Yes"),
    ("METHODS", "13", "Diagnostic accuracy measures", "State the principal diagnostic accuracy measure(s) reported, planned methods of handling multiple thresholds, and unit of analysis.", "Methods 2.4; Methods 2.5", "Yes"),
    ("METHODS", "14", "Synthesis methods", "Describe methods of handling data, combining results, and quantifying heterogeneity, if meta-analysis was performed.", "Methods 2.5", "Yes (states meta-analysis was not performed and why)"),
    ("METHODS", "15", "Additional analyses", "Describe methods of additional analyses (e.g., meta-regression, subgroup analyses, sensitivity analyses), if done.", "Not applicable", "No (not performed; no meta-analysis was conducted, see Methods 2.5)"),
    ("RESULTS", "16", "Study selection", "Give the number of studies screened, assessed for eligibility, and included, with reasons for exclusion at each stage, ideally with a flow diagram.", "Results 3.1; Figure 1 (PRISMA flow diagram, supplementary file)", "Yes"),
    ("RESULTS", "17", "Study characteristics", "For each included study, present characteristics for which data were extracted and the citation.", "Results 3.2; Table 3", "Yes"),
    ("RESULTS", "18", "Risk of bias and applicability", "Present findings from risk of bias and applicability concerns for each study, and, if done, at outcome or group level.", "Results 3.3; Figure 3; Figure 4 (traffic light plot); Table 5", "Yes"),
    ("RESULTS", "19", "Results of individual studies", "For each study, present the 2x2 data and estimates of diagnostic accuracy with confidence intervals, ideally with a forest plot.", "Table 3; Table 4; Figure 5 (sensitivity-specificity scatter)", "Partial (per-study sensitivity/specificity presented; a forest plot was not constructed because pooling was not performed)"),
    ("RESULTS", "20", "Synthesis of results", "Present the results of any synthesis, including measures of statistical heterogeneity, if meta-analysis was done.", "Not applicable", "No (not applicable, no meta-analysis performed)"),
    ("RESULTS", "21", "Additional analysis", "Give results of additional analyses (e.g., sensitivity or subgroup analyses, meta-regression), if done.", "Not applicable", "No (not performed)"),
    ("RESULTS", "22", "Amendments", "Report any amendments to the protocol, with rationale.", "[to be completed by the author against the registered protocol]", "Partial (dependent on PROSPERO registration, item 5)"),
    ("DISCUSSION", "23", "Summary of evidence", "Summarize the main findings, including the strength of evidence for the primary index test(s), and consider relevance to key groups.", "Chapter IV, Discussion, para. 1-6", "Yes"),
    ("DISCUSSION", "24", "Limitations", "Discuss limitations at the study and review level (e.g., risk of bias, applicability concerns, indirectness, imprecision).", "Chapter IV, Discussion, final para.", "Yes"),
    ("DISCUSSION", "25", "Conclusions", "Provide a general interpretation in the context of other evidence, and implications for future research and clinical practice.", "Chapter V, Conclusion", "Yes"),
    ("OTHER INFORMATION", "26", "Funding", "Describe sources of funding and other support, and the role of funders in the review.", "Chapter VI, 6.1 Funding", "Yes (no funding received)"),
    ("OTHER INFORMATION", "27", "Registration and protocol", "Provide registration number and name of registry for the review, and indicate where the protocol can be accessed.", "Methods 2.1, first sentence", "Partial (registration number left for the author to insert)"),
]

doc = Document()
for s in doc.sections:
    s.left_margin = Cm(2.0)
    s.right_margin = Cm(2.0)
    s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(2.0)
    s.orientation = 1  # landscape via page size swap below

from docx.enum.section import WD_ORIENT
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = sec.page_height, sec.page_width

style = doc.styles["Normal"]
style.font.name = FONT
style.font.size = Pt(10)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(title, "PRISMA-DTA Checklist", bold=True, size=Pt(14))

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(sub, "Diagnostic Accuracy of Artificial Intelligence for Detection of Myopia from Ocular Imaging and Clinical Data: A Systematic Review", italic=True, size=Pt(10.5))

note = doc.add_paragraph()
note.alignment = WD_ALIGN_PARAGRAPH.CENTER
note.paragraph_format.space_after = Pt(14)
add_run(note, "Checklist items adapted from McInnes MDF et al. PRISMA-DTA Statement. JAMA. 2018;319(4):388-396.", italic=True, size=Pt(9))

cols = ["Section/topic", "#", "Checklist item", "Reported in", "Reported"]
table = doc.add_table(rows=1, cols=len(cols))
table.alignment = WD_TABLE_ALIGNMENT.CENTER
style_table_borders(table)
hdr = table.rows[0].cells
for i, c in enumerate(cols):
    set_cell(hdr[i], c, bold=True, size=Pt(9.5))
widths = [2.8, 0.9, 8.5, 6.5, 5.0]
for i, w in enumerate(widths):
    table.columns[i].width = Cm(w)

prev_section = None
for section, num, topic, desc, loc, reported in ITEMS:
    row = table.add_row().cells
    set_cell(row[0], section if section != prev_section else "", bold=True, size=Pt(9))
    prev_section = section
    set_cell(row[1], num, size=Pt(9), align=WD_ALIGN_PARAGRAPH.CENTER)
    p = row[2].paragraphs[0]
    add_run(p, f"{topic}. ", bold=True, size=Pt(9))
    add_run(p, desc, size=Pt(9))
    set_cell(row[3], loc, size=Pt(9))
    set_cell(row[4], reported, size=Pt(9))

cp = doc.core_properties
cp.author = "Syahputra Parlindungan"
cp.last_modified_by = "Syahputra Parlindungan"
cp.title = "PRISMA-DTA Checklist"
cp.subject = "Systematic Review"
cp.comments = ""
cp.category = ""

doc.save(OUT)
print("Saved:", OUT)
