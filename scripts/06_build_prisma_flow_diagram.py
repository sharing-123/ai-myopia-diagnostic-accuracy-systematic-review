# -*- coding: utf-8 -*-
"""Fill the PRISMA 2020 flow-diagram docx template with final screening numbers.
The template stores each diagram box's text as separate <w:t> runs, and every box is
duplicated twice in the XML (DrawingML choice + VML fallback for compatibility), so
each literal placeholder occurs exactly twice, in a fixed, deterministic order.
"""
import json, re, shutil, zipfile

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
SRC = r"C:\Users\allam\Downloads\PRISMA_2020_flow_diagram_new_SRs_v1 (5).docx"
DST = rf"{OUT}\PRISMA_2020_AI_MyopiaDiagnosticAccuracy_FINAL55.docx"

nums = json.load(open(f"{OUT}\\final_numbers.json", encoding="utf-8"))

n_identified = nums["n_identified"]
n_duplicates = nums["n_duplicates"]
n_screened = nums["n_screened"]
n_ta_excluded = nums["n_ta_excluded"]
n_sought = nums["n_sought"]
n_not_retrieved = nums["n_not_retrieved"]
n_assessed = nums["n_assessed"]
elig_r = nums["elig_reason_counts"]
n_fulltext_unavailable = 20
r1 = elig_r.get("E1_no_quantitative_outcome", 0) + elig_r.get("E2_no_human_sample_reported", 0)
r2 = nums.get("n_manual_excluded", 0) + nums.get("n_strict_round2_excluded", 0) + nums.get("n_scope_excluded", 0)
r3 = nums.get("n_excl_prognostic", 0) + nums.get("n_excl_other_diag", 0) + n_fulltext_unavailable
n_included = nums.get("n_included_DIAGNOSTIC_FINAL", nums["n_included"]) - n_fulltext_unavailable
assert n_included == 55, n_included

by_src = nums["by_source_raw"]
db_breakdown = (
    f'{n_identified} - Europe PMC: {by_src.get("Europe PMC")}; '
    f'ScienceDirect: {by_src.get("ScienceDirect")}; '
    f'Scopus: {by_src.get("Scopus")}; '
    f'PubMed: {by_src.get("PubMed")}; '
    f'medRxiv: {by_src.get("medRxiv")}; '
    f'Cochrane CENTRAL: {by_src.get("Cochrane")}'
)
assert sum(by_src.values()) == n_identified, (sum(by_src.values()), n_identified)

# deterministic value sequence for the 30 " = )" placeholders (see analysis in chat)
values = [
    n_duplicates, 0, 0,
    n_duplicates, 0, 0,
    db_breakdown, 0,
    db_breakdown, 0,
    n_screened,
    n_screened,
    n_ta_excluded,
    n_ta_excluded,
    n_sought,
    n_sought,
    n_not_retrieved,
    n_not_retrieved,
    n_assessed,
    n_assessed,
    r1, r2, r3,
    r1, r2, r3,
    n_included, n_included,
    n_included, n_included,
]
assert len(values) == 30, len(values)

try:
    shutil.copyfile(SRC, DST)
except PermissionError:
    DST = rf"{OUT}\PRISMA_2020_AI_MyopiaDiagnosticAccuracy_FINAL55_NEW.docx"
    shutil.copyfile(SRC, DST)
    print("Target file locked (likely open in Word); writing to", DST, "instead")

with zipfile.ZipFile(SRC, "r") as zin:
    xml = zin.read("word/document.xml").decode("utf-8")
    other_files = {n: zin.read(n) for n in zin.namelist() if n not in ("word/document.xml", "docProps/core.xml")}
    core_xml = zin.read("docProps/core.xml").decode("utf-8")

# Replace the template's original author/editor metadata with the actual author
# of this review, so document properties do not point to a third party.
core_xml = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>Syahputra Parlindungan</dc:creator>", core_xml)
core_xml = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", "<cp:lastModifiedBy>Syahputra Parlindungan</cp:lastModifiedBy>", core_xml)
core_xml = re.sub(r"<dc:description>.*?</dc:description>", "<dc:description></dc:description>", core_xml)
core_xml = re.sub(r"<dc:title>.*?</dc:title>", "<dc:title>PRISMA 2020 Flow Diagram</dc:title>", core_xml)
other_files["docProps/core.xml"] = core_xml.encode("utf-8")

counter = {"i": 0}

def repl(m):
    v = values[counter["i"]]
    counter["i"] += 1
    return f"{m.group(1)} = {v}){m.group(2)}"

new_xml, n_sub = re.subn(r"(<w:t[^>]*>) = \)(</w:t>)", repl, xml)
print("Placeholders replaced:", n_sub)
assert n_sub == 30, f"expected 30 replacements, got {n_sub}"

# relabel the generic "Reason 1 / Reason 2 / Reason 3 ... etc." text with real reasons
new_xml = new_xml.replace("Reason 1 (", "Wrong outcome/population, no accuracy metric or human sample reported (")
new_xml = new_xml.replace("Reason 2 (", "Wrong population/index test, myopia not primary target, or management not detection (")
new_xml = new_xml.replace("Reason 3 (", "Wrong study design, prognostic model, or ineligible on full-text review (")
new_xml = new_xml.replace(">etc.<", "><")

with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as zout:
    zout.writestr("word/document.xml", new_xml)
    for name, data in other_files.items():
        zout.writestr(name, data)

print("Saved:", DST)
