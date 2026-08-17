# -*- coding: utf-8 -*-
import json, re
from collections import Counter

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
final55 = json.load(open(f"{OUT}\\extraction\\FINAL_merged_extraction_v2.json", encoding="utf-8"))
studies = [r for r in final55 if r.get("data_source") == "full_text"]
print("N studies:", len(studies))

ai_type = Counter(r["coded"].get("ai_type_code") for r in studies)
modality = Counter(r["coded"].get("modality_code") for r in studies)
target = Counter(r["coded"].get("target_code") for r in studies)
age = Counter(r["coded"].get("age_group_code") for r in studies)
validation = Counter(r["coded"].get("validation_code") for r in studies)
design = Counter(r["coded"].get("design_code") for r in studies)
samplecat = Counter(r["coded"].get("sample_size_cat") for r in studies)
overall_rob = Counter(r["quadas2"].get("overall_risk_of_bias") for r in studies)

print("AI type:", dict(ai_type))
print("Modality:", dict(modality))
print("Target:", dict(target))
print("Age group:", dict(age))
print("Validation:", dict(validation))
print("Design:", dict(design))
print("Sample size cat:", dict(samplecat))
print("Overall RoB:", dict(overall_rob))

years = []
for r in studies:
    y = r["raw"].get("year")
    try:
        years.append(int(str(y)[:4]))
    except (ValueError, TypeError):
        pass
print("Year range:", min(years), max(years), "median approx", sorted(years)[len(years)//2])

# sample sizes numeric extraction
sizes = []
for r in studies:
    s = str(r["raw"].get("sample_size_n", ""))
    nums = re.findall(r"[\d,]+", s)
    if nums:
        try:
            sizes.append(int(nums[0].replace(",", "")))
        except ValueError:
            pass
sizes.sort()
if sizes:
    print("Sample size n=", len(sizes), "min", sizes[0], "max", sizes[-1], "median", sizes[len(sizes)//2])

# sens/spec pairs
pairs = []
for r in studies:
    sens = r["raw"].get("sensitivity_value", "NR")
    spec = r["raw"].get("specificity_value", "NR")
    if sens not in ("NR", "", None) and spec not in ("NR", "", None):
        pairs.append((r["ext_id"], r["raw"].get("first_author_year"), sens, spec))
print("Studies with sens+spec pair:", len(pairs))
for p in pairs:
    print(" ", p)

# domain-level RoB tallies
domains = ["domain1_patient_selection_risk", "domain2_index_test_risk", "domain3_reference_standard_risk", "domain4_flow_timing_risk"]
for d in domains:
    c = Counter(r["quadas2"].get(d) for r in studies)
    print(d, dict(c))

json.dump({
    "n": len(studies),
    "ai_type": dict(ai_type), "modality": dict(modality), "target": dict(target),
    "age": dict(age), "validation": dict(validation), "design": dict(design),
    "samplecat": dict(samplecat), "overall_rob": dict(overall_rob),
    "year_min": min(years), "year_max": max(years),
    "sample_min": sizes[0] if sizes else None, "sample_max": sizes[-1] if sizes else None,
    "n_sens_spec_pairs": len(pairs),
}, open(f"{OUT}\\manuscript\\summary_stats.json", "w", encoding="utf-8"), indent=1)
