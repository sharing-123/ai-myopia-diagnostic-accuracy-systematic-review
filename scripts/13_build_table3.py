# -*- coding: utf-8 -*-
import json, re

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
MS = f"{OUT}\\manuscript"

final55 = json.load(open(f"{OUT}\\extraction\\FINAL_merged_extraction_v2.json", encoding="utf-8"))
studies = [r for r in final55 if r.get("data_source") == "full_text"]
refnum = json.load(open(f"{MS}\\ext_id_to_refnum.json", encoding="utf-8"))
crossref = json.load(open(f"{MS}\\crossref_meta.json", encoding="utf-8"))
overrides = json.load(open(f"{MS}\\table3_english_overrides.json", encoding="utf-8"))

studies.sort(key=lambda r: refnum.get(str(r["ext_id"]), 999))

AI_LABEL = {1: "Deep learning", 2: "Machine learning", 3: "Hybrid/ensemble", 4: "LLM", 5: "NR"}
MOD_LABEL = {1: "Fundus photograph", 2: "OCT", 3: "Biometric/clinical", 4: "Multimodal", 5: "Other"}

def clean(s):
    s = str(s) if s is not None else "NR"
    s = s.strip()
    return s if s else "NR"

def short_metric(raw):
    sens = raw.get("sensitivity_value", "NR")
    spec = raw.get("specificity_value", "NR")
    auc = raw.get("auc_value", "NR")
    acc = raw.get("accuracy_value", "NR")
    def first_num(s):
        if not s or s == "NR":
            return None
        m = re.search(r"\d{1,3}(?:[.,]\d+)?", s.replace("%", ""))
        return m.group(0) if m else None
    sn = first_num(sens)
    sp = first_num(spec)
    if sn and sp:
        return f"Sensitivity {sn}, specificity {sp}"
    au = first_num(auc)
    if au:
        return f"AUC {au}"
    ac = first_num(acc)
    if ac:
        return f"Accuracy {ac}"
    return "NR"

def author_label(eid, raw):
    c = crossref.get(str(eid), {})
    authors = c.get("authors", [])
    year = c.get("year", raw.get("year", ""))
    if authors:
        last = authors[0].rsplit(" ", 1)[0]
        suffix = " et al" if len(authors) > 1 else ""
        return f"{last}{suffix} ({year})"
    author_short = raw.get("first_author_year", "").split(",")[0].split(" dkk")[0].strip()
    author_short = author_short.replace(" dan ", " and ")
    if author_short.upper().startswith("NR"):
        author_short = "NR"
    return f"{author_short} ({year})" if year else author_short

rows = []
for i, r in enumerate(studies, 1):
    eid = r["ext_id"]
    raw = r["raw"]
    n = refnum.get(str(eid), "?")
    ov = overrides.get(str(eid), {})
    row = {
        "no": i,
        "ref": n,
        "author_year": author_label(eid, raw),
        "country": clean(ov.get("country", raw.get("country_setting"))),
        "n": clean(ov.get("n", raw.get("sample_size_n"))),
        "ai_type": AI_LABEL.get(r["coded"].get("ai_type_code"), "NR"),
        "modality": MOD_LABEL.get(r["coded"].get("modality_code"), "NR"),
        "target": clean(ov.get("target", raw.get("target_condition"))),
        "reference_standard": clean(ov.get("reference_standard", raw.get("reference_standard"))),
        "metric": short_metric(raw),
    }
    rows.append(row)

json.dump(rows, open(f"{MS}\\table3_rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows), "rows built")
for row in rows[:3]:
    print(row)
