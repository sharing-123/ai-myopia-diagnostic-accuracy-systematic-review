# -*- coding: utf-8 -*-
import json, re

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
MS = f"{OUT}\\manuscript"

final55 = json.load(open(f"{OUT}\\extraction\\FINAL_merged_extraction_v2.json", encoding="utf-8"))
studies = [r for r in final55 if r.get("data_source") == "full_text"]
refnum = json.load(open(f"{MS}\\ext_id_to_refnum.json", encoding="utf-8"))
crossref = json.load(open(f"{MS}\\crossref_meta.json", encoding="utf-8"))

TARGET_LABEL = {1: "Myopia status classification", 2: "High myopia detection",
                3: "Pathologic myopia / maculopathy detection or grading",
                4: "Refraction value estimation", 5: "Other"}

def nums(s):
    if not s or s == "NR":
        return []
    vals = re.findall(r"\d{1,3}(?:[.,]\d+)?", s.replace("%", ""))
    out = []
    for v in vals:
        f = float(v.replace(",", "."))
        if f <= 1.0:
            f *= 100
        if 0 < f <= 100:
            out.append(f)
    return out

groups = {}
for r in studies:
    tc = r["coded"].get("target_code")
    groups.setdefault(tc, []).append(r)

table4 = []
for tc in [1, 2, 3, 4, 5]:
    items = groups.get(tc, [])
    if not items:
        continue
    sens_all, spec_all = [], []
    ext_val = sum(1 for r in items if r["coded"].get("validation_code") == 2)
    high_rob = sum(1 for r in items if r["quadas2"].get("overall_risk_of_bias") == "Tinggi")
    for r in items:
        s = nums(r["raw"].get("sensitivity_value", "NR"))
        sp = nums(r["raw"].get("specificity_value", "NR"))
        if s:
            sens_all.append(max(s))
        if sp:
            spec_all.append(max(sp))
    table4.append({
        "category": TARGET_LABEL[tc],
        "n": len(items),
        "sens_range": f"{min(sens_all):.0f}-{max(sens_all):.0f}" if sens_all else "NR",
        "spec_range": f"{min(spec_all):.0f}-{max(spec_all):.0f}" if spec_all else "NR",
        "n_ext_val": ext_val,
        "n_high_rob": high_rob,
    })

json.dump(table4, open(f"{MS}\\table4_rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Table 4 rows:", len(table4))
for row in table4:
    print(row)

DOMAIN_LABEL = {
    "domain1_patient_selection_risk": "Patient selection",
    "domain2_index_test_risk": "Index test",
    "domain3_reference_standard_risk": "Reference standard",
    "domain4_flow_timing_risk": "Flow and timing",
}
CONCERN_PHRASE = {
    "Patient selection": "non-consecutive or case-control-style sampling",
    "Index test": "decision threshold selected after inspecting the results",
    "Reference standard": "non-cycloplegic or otherwise weak reference standard",
    "Flow and timing": "unexplained or extensive participant exclusions",
}

high = [r for r in studies if r["quadas2"].get("overall_risk_of_bias") == "Tinggi"]
table5 = []
for r in high:
    eid = r["ext_id"]
    flagged = [DOMAIN_LABEL[d] for d in DOMAIN_LABEL if r["quadas2"].get(d) == "Tinggi"]
    concern = " and ".join(CONCERN_PHRASE[f] for f in flagged)
    c = crossref.get(str(eid), {})
    authors = c.get("authors", [])
    year = c.get("year", "")
    if authors:
        last = authors[0].rsplit(" ", 1)[0]
        label = f"{last} et al ({year})" if len(authors) > 1 else f"{last} ({year})"
    else:
        label = r["raw"].get("first_author_year", "NR")
    table5.append({
        "ref": refnum.get(str(eid), "?"),
        "study": label,
        "domains": ", ".join(flagged),
        "concern": concern.capitalize(),
    })

table5.sort(key=lambda x: x["ref"])
json.dump(table5, open(f"{MS}\\table5_rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nTable 5 rows:", len(table5))
