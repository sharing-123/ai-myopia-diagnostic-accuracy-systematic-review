# -*- coding: utf-8 -*-
import json

EXT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev\extraction"
OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"

pmcid_map = json.load(open(f"{EXT}\\pmcid_map.json", encoding="utf-8"))
recs = json.load(open(f"{OUT}\\FINAL_DIAGNOSTIC_included.json", encoding="utf-8"))
oa_status = json.load(open(f"{EXT}\\oa_status.json", encoding="utf-8"))
oa_by_id = {r["ext_id"]: r for r in oa_status}

fulltext_by_pmcid = {}
for i in range(1, 8):
    d = json.load(open(f"{EXT}\\fulltext_batch0{i}.json", encoding="utf-8"))
    for a in d["articles"]:
        pmcid = a["identifiers"].get("pmcid")
        if pmcid:
            fulltext_by_pmcid[pmcid] = a["full_text"]

print("full text articles collected:", len(fulltext_by_pmcid))

manual_fulltext = {}
manual_notes = {}
import os
for fn in os.listdir(EXT):
    if fn.startswith("manual_fulltext_") and fn.endswith(".json"):
        m = json.load(open(f"{EXT}\\{fn}", encoding="utf-8"))
        manual_fulltext[m["ext_id"]] = m["full_text"]
        manual_notes[m["ext_id"]] = m.get("source_note", "")
print("manual full text collected:", len(manual_fulltext))

merged = []
n_full = 0
n_abstract_only = 0
for r in recs:
    eid = r["ext_id"]
    doi = r.get("doi", "")
    pmcid = pmcid_map.get(doi)
    oa = oa_by_id.get(eid, {})
    entry = {
        "ext_id": eid,
        "title": r["title"],
        "authors": r.get("authors", ""),
        "year": r.get("year", ""),
        "journal": r.get("journal", ""),
        "doi": doi,
        "source_database": r.get("source", ""),
        "abstract": r.get("abstract", ""),
        "pmcid": pmcid,
        "full_text": None,
        "full_text_available": False,
        "is_oa_unpaywall": oa.get("is_oa", False),
    }
    if pmcid and pmcid in fulltext_by_pmcid and fulltext_by_pmcid[pmcid]:
        entry["full_text"] = fulltext_by_pmcid[pmcid]
        entry["full_text_available"] = True
        entry["full_text_source_note"] = "PubMed Central full text"
        n_full += 1
    elif eid in manual_fulltext:
        entry["full_text"] = manual_fulltext[eid]
        entry["full_text_available"] = True
        entry["full_text_source_note"] = manual_notes.get(eid, "manually retrieved open access PDF")
        n_full += 1
    else:
        n_abstract_only += 1
    merged.append(entry)

print("studies with full text obtained:", n_full)
print("studies abstract only (full text not retrievable in this pipeline):", n_abstract_only)

json.dump(merged, open(f"{EXT}\\merged_with_fulltext.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
