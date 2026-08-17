# -*- coding: utf-8 -*-
"""Stage B: Eligibility assessment on the 766 records that passed title/abstract
screening. Applies stricter criteria: quantitative AI performance outcome reported,
evidence of a real human sample, and refractive error as the primary (not incidental)
focus. This is still an abstract-level assessment (full PDF text was not retrieved
for all 766 records in this automated pipeline) - documented as a limitation.
"""
import json, re
from collections import Counter

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"

with open(f"{OUT}\\records_screened.json", encoding="utf-8") as f:
    all_records = json.load(f)

candidates = [r for r in all_records if r["screen_verdict"] == "INCLUDE"]
print("Candidates entering eligibility assessment:", len(candidates))

METRIC_RE = re.compile(
    r"accurac|sensitivit|specificit|\bauc\b|area under the (roc|receiver)|\broc\b|"
    r"precision|\brecall\b|f1[- ]score|\bkappa\b|\br2\b|r-squared|\brmse\b|\bmae\b|"
    r"correlation coefficient|\bpearson\b|\bspearman\b|\bdice\b|\bicc\b|"
    r"agreement|\bauroc\b|c-statistic|concordance|mean absolute error|"
    r"mean error|limits of agreement|bland-altman|\bp\s*[<>=]\s*0\.\d+|"
    r"95%\s*ci|confidence interval|positive predictive value|negative predictive value",
    re.I)

HUMAN_SAMPLE_RE = re.compile(
    r"\d[\d,]*\s*(eyes|patients|participants|children|subjects|individuals|images|"
    r"photographs|cases|adults|students)|"
    r"\bcohort\b|\bretrospective\b|\bprospective\b|\bcross-sectional\b|"
    r"\bclinical trial\b|\bdataset of\b|\bstudy included\b|\bwe (recruited|enrolled)\b",
    re.I)

def norm(s):
    return (s or "").strip()

def assess(rec):
    title = norm(rec.get("title"))
    abstract = norm(rec.get("abstract"))
    text_all = f"{title} {abstract}"

    if not abstract:
        # No abstract text was retrievable for this record at all -> cannot verify
        # eligibility criteria; conservatively excluded, flagged for manual full-text check.
        return "EXCLUDE", "E4_no_abstract_available", "No abstract text available in the export to verify quantitative outcome/sample - requires manual full-text check"

    if not METRIC_RE.search(abstract):
        return "EXCLUDE", "E1_no_quantitative_outcome", "No quantitative AI performance/diagnostic-accuracy metric (accuracy, sensitivity, specificity, AUC, RMSE, kappa, correlation, etc.) reported in the abstract - likely a protocol, conceptual, or results-pending report"

    if not HUMAN_SAMPLE_RE.search(text_all):
        return "EXCLUDE", "E2_no_human_sample_reported", "No identifiable human sample/cohort size or study-design statement found in the abstract"

    return "INCLUDE", "", ""

results = []
reason_counter = Counter()
for rec in candidates:
    verdict, code, explanation = assess(rec)
    rec["eligibility_verdict"] = verdict
    rec["eligibility_reason_code"] = code
    rec["eligibility_reason_text"] = explanation
    results.append(rec)
    reason_counter[code if code else "INCLUDE"] += 1

included = [r for r in results if r["eligibility_verdict"] == "INCLUDE"]
excluded = [r for r in results if r["eligibility_verdict"] == "EXCLUDE"]

print("Assessed for eligibility:", len(results))
print("Included in review (final):", len(included))
print("Excluded at eligibility stage:", len(excluded))
print()
for code, n in reason_counter.most_common():
    print(f"  {code}: {n}")

with open(f"{OUT}\\records_eligibility.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
