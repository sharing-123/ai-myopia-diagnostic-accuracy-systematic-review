# -*- coding: utf-8 -*-
"""Compute final PRISMA 2020 flow-diagram numbers and export the full audit workbook."""
import json
from collections import Counter

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"

raw = json.load(open(f"{OUT}\\records_raw.json", encoding="utf-8"))
deduped = json.load(open(f"{OUT}\\records_deduped.json", encoding="utf-8"))
screened = json.load(open(f"{OUT}\\records_screened.json", encoding="utf-8"))
elig = json.load(open(f"{OUT}\\records_eligibility.json", encoding="utf-8"))

by_source_raw = Counter(r["source"] for r in raw)

n_identified = len(raw)
n_duplicates = len(raw) - len(deduped)
n_screened = len(deduped)
n_ta_included = sum(1 for r in screened if r["screen_verdict"] == "INCLUDE")
n_ta_excluded = n_screened - n_ta_included

sought = [r for r in elig]  # == n_ta_included records entered stage B
not_retrieved = [r for r in elig if r["eligibility_reason_code"] == "E4_no_abstract_available"]
assessed = [r for r in elig if r["eligibility_reason_code"] != "E4_no_abstract_available"]
elig_excluded = [r for r in assessed if r["eligibility_verdict"] == "EXCLUDE"]
final_included = [r for r in assessed if r["eligibility_verdict"] == "INCLUDE"]

n_sought = len(sought)
n_not_retrieved = len(not_retrieved)
n_assessed = len(assessed)
n_elig_excluded = len(elig_excluded)
n_included = len(final_included)

elig_reason_counts = Counter(r["eligibility_reason_code"] for r in elig_excluded)
ta_reason_counts = Counter(r["screen_reason_code"] for r in screened if r["screen_verdict"] == "EXCLUDE")

numbers = {
    "by_source_raw": dict(by_source_raw),
    "n_identified": n_identified,
    "n_duplicates": n_duplicates,
    "n_screened": n_screened,
    "n_ta_excluded": n_ta_excluded,
    "n_sought": n_sought,
    "n_not_retrieved": n_not_retrieved,
    "n_assessed": n_assessed,
    "n_elig_excluded": n_elig_excluded,
    "n_included": n_included,
    "elig_reason_counts": dict(elig_reason_counts),
    "ta_reason_counts": dict(ta_reason_counts),
}
print(json.dumps(numbers, indent=2))

with open(f"{OUT}\\final_numbers.json", "w", encoding="utf-8") as f:
    json.dump(numbers, f, indent=2)

with open(f"{OUT}\\final_included_335.json", "w", encoding="utf-8") as f:
    json.dump(final_included, f, ensure_ascii=False, indent=1)
with open(f"{OUT}\\final_excluded_eligibility.json", "w", encoding="utf-8") as f:
    json.dump(elig_excluded, f, ensure_ascii=False, indent=1)
