# -*- coding: utf-8 -*-
"""Deduplicate records: pass 1 by normalized DOI, pass 2 by normalized exact title,
pass 3 by fuzzy title similarity (bucketed) for near-duplicates across sources."""
import json, re, difflib
from collections import defaultdict

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"

with open(f"{OUT}\\records_raw.json", encoding="utf-8") as f:
    records = json.load(f)

for i, r in enumerate(records):
    r["_id"] = i
    doi = r.get("doi", "") or ""
    doi = doi.strip().lower()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    doi = doi.rstrip(".")
    r["_doi_norm"] = doi
    t = (r.get("title") or "").lower()
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    r["_title_norm"] = t

SOURCE_PRIORITY = {"Scopus": 0, "Europe PMC": 1, "PubMed": 2, "ScienceDirect": 3}

def better(a, b):
    """Return the record that should be kept as canonical (prefer one with abstract, then source priority)."""
    a_has_abs = bool(a.get("abstract"))
    b_has_abs = bool(b.get("abstract"))
    if a_has_abs != b_has_abs:
        return a if a_has_abs else b
    return a if SOURCE_PRIORITY.get(a["source"], 9) <= SOURCE_PRIORITY.get(b["source"], 9) else b

# ---- Pass 1: DOI ----
doi_groups = defaultdict(list)
no_doi = []
for r in records:
    if r["_doi_norm"]:
        doi_groups[r["_doi_norm"]].append(r)
    else:
        no_doi.append(r)

canonical = []
dup_log = []
for doi, group in doi_groups.items():
    keep = group[0]
    for g in group[1:]:
        keep = better(keep, g)
    others = [g for g in group if g["_id"] != keep["_id"]]
    keep["_dup_count"] = len(others)
    keep["_dup_sources"] = [g["source"] for g in others]
    for o in others:
        dup_log.append({"kept_id": keep["_id"], "dup_id": o["_id"], "reason": "same DOI", "title": o["title"][:80]})
    canonical.append(keep)

# ---- Pass 2: exact normalized title (for records without DOI, and cross-check remaining) ----
title_groups = defaultdict(list)
for r in no_doi:
    key = r["_title_norm"]
    title_groups[key].append(r)

for key, group in title_groups.items():
    if not key:
        # empty/garbage title - keep all as-is (can't dedupe safely)
        canonical.extend(group)
        continue
    keep = group[0]
    for g in group[1:]:
        keep = better(keep, g)
    others = [g for g in group if g["_id"] != keep["_id"]]
    keep["_dup_count"] = keep.get("_dup_count", 0) + len(others)
    keep["_dup_sources"] = keep.get("_dup_sources", []) + [g["source"] for g in others]
    for o in others:
        dup_log.append({"kept_id": keep["_id"], "dup_id": o["_id"], "reason": "same normalized title (no DOI)", "title": o["title"][:80]})
    canonical.append(keep)

print("After DOI + exact-title dedup:", len(canonical), "records (removed", len(records) - len(canonical), ")")

# ---- Pass 3: fuzzy title match across ALL canonical records (bucketed by first 4 significant words) ----
def bucket_key(title_norm):
    words = title_norm.split()
    sig = [w for w in words if len(w) > 3][:4]
    return " ".join(sig)

buckets = defaultdict(list)
for r in canonical:
    if r["_title_norm"]:
        buckets[bucket_key(r["_title_norm"])].append(r)

fuzzy_removed_ids = set()
fuzzy_log = []
for key, group in buckets.items():
    if len(group) < 2:
        continue
    group.sort(key=lambda r: r["_id"])
    for i in range(len(group)):
        if group[i]["_id"] in fuzzy_removed_ids:
            continue
        for j in range(i + 1, len(group)):
            if group[j]["_id"] in fuzzy_removed_ids:
                continue
            a, b = group[i], group[j]
            ratio = difflib.SequenceMatcher(None, a["_title_norm"], b["_title_norm"]).ratio()
            if ratio >= 0.93:
                keep = better(a, b)
                drop = b if keep is a else a
                fuzzy_removed_ids.add(drop["_id"])
                keep["_dup_count"] = keep.get("_dup_count", 0) + 1
                keep["_dup_sources"] = keep.get("_dup_sources", []) + [drop["source"]]
                fuzzy_log.append({"kept_id": keep["_id"], "dup_id": drop["_id"], "reason": f"fuzzy title match ({ratio:.2f})",
                                   "title_a": a["title"][:80], "title_b": b["title"][:80]})

final = [r for r in canonical if r["_id"] not in fuzzy_removed_ids]

print("After fuzzy-title dedup:", len(final), "records (additional", len(canonical) - len(final), "removed)")
print()
print("TOTAL records identified:", len(records))
print("TOTAL duplicates removed:", len(records) - len(final))
print("TOTAL unique records for screening:", len(final))

by_source = defaultdict(int)
for r in final:
    by_source[r["source"]] += 1
print(json.dumps(by_source, indent=2))

with open(f"{OUT}\\records_deduped.json", "w", encoding="utf-8") as f:
    json.dump(final, f, ensure_ascii=False, indent=1)
with open(f"{OUT}\\dup_log.json", "w", encoding="utf-8") as f:
    json.dump(dup_log + fuzzy_log, f, ensure_ascii=False, indent=1)
