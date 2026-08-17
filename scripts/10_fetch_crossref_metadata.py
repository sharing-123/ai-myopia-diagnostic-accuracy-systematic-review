# -*- coding: utf-8 -*-
import json, time, requests

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
recs = json.load(open(f"{OUT}\\records_raw.json", encoding="utf-8"))
final75 = json.load(open(f"{OUT}\\FINAL_DIAGNOSTIC_included.json", encoding="utf-8"))
final55 = json.load(open(f"{OUT}\\extraction\\FINAL_merged_extraction_v2.json", encoding="utf-8"))
final55_ft = [r for r in final55 if r.get("data_source") == "full_text"]
doi_by_extid = {r["ext_id"]: r.get("doi", "") for r in final75}

HEADERS = {"User-Agent": "systematic-review-tool/1.0 (mailto:allam.rafi123@gmail.com)"}

results = {}
for r in final55_ft:
    eid = r["ext_id"]
    doi = doi_by_extid.get(eid, "")
    entry = {"ext_id": eid, "doi": doi}
    try:
        resp = requests.get(f"https://api.crossref.org/works/{doi}", headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            m = resp.json()["message"]
            entry["container_title"] = (m.get("container-title") or [""])[0]
            entry["volume"] = m.get("volume", "")
            entry["issue"] = m.get("issue", "")
            entry["page"] = m.get("page", "")
            entry["article_number"] = m.get("article-number", "")
            authors = []
            for a in m.get("author", []):
                fam = a.get("family", "")
                giv = a.get("given", "")
                initials = "".join(p[0] for p in giv.replace("-", " ").split() if p)
                if fam:
                    authors.append(f"{fam} {initials}")
            entry["authors"] = authors
            pub = m.get("published-print") or m.get("published-online") or m.get("published") or {}
            parts = pub.get("date-parts", [[None]])[0]
            entry["year"] = parts[0] if parts else None
            entry["title"] = (m.get("title") or [""])[0]
        else:
            entry["error"] = f"http {resp.status_code}"
    except Exception as e:
        entry["error"] = str(e)
    results[eid] = entry
    print(eid, entry.get("container_title"), entry.get("volume"), entry.get("page"), "authors:", len(entry.get("authors", [])))
    time.sleep(0.15)

json.dump(results, open(f"{OUT}\\manuscript\\crossref_meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
