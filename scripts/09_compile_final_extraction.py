# -*- coding: utf-8 -*-
import json

EXT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev\extraction"

ft_records = {}
for label in ["A", "B", "C", "D"]:
    d = json.load(open(f"{EXT}\\ft_result_{label}.json", encoding="utf-8"))
    for r in d:
        ft_records[r["ext_id"]] = r

abstract_records = {}
d = json.load(open(f"{EXT}\\merged_extraction.json", encoding="utf-8"))
for r in d:
    abstract_records[r["ext_id"]] = r

final = []
n_ft = 0
n_ab = 0
for eid in range(1, 76):
    if eid in ft_records:
        r = ft_records[eid]
        r["data_source"] = "full_text"
        final.append(r)
        n_ft += 1
    else:
        r = abstract_records[eid]
        r["data_source"] = "abstract_only"
        final.append(r)
        n_ab += 1

print("total:", len(final), "| full text based:", n_ft, "| abstract only:", n_ab)
missing = [eid for eid in range(1, 76) if eid not in ft_records and eid not in abstract_records]
print("missing entirely:", missing)

json.dump(final, open(f"{EXT}\\FINAL_merged_extraction_v2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
