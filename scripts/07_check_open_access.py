# -*- coding: utf-8 -*-
import json, time, requests

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
recs = json.load(open(f"{OUT}\\FINAL_DIAGNOSTIC_included.json", encoding="utf-8"))

EMAIL = "allam.rafi123@gmail.com"
results = []
for r in recs:
    doi = (r.get("doi") or "").strip()
    eid = r["ext_id"]
    entry = {"ext_id": eid, "doi": doi, "title": r["title"], "is_oa": False, "pdf_url": None, "landing_url": None, "error": None}
    if not doi:
        entry["error"] = "no doi"
        results.append(entry)
        continue
    try:
        resp = requests.get(f"https://api.unpaywall.org/v2/{doi}", params={"email": EMAIL}, timeout=15)
        if resp.status_code != 200:
            entry["error"] = f"http {resp.status_code}"
        else:
            data = resp.json()
            entry["is_oa"] = data.get("is_oa", False)
            best = data.get("best_oa_location") or {}
            entry["pdf_url"] = best.get("url_for_pdf")
            entry["landing_url"] = best.get("url") or best.get("url_for_landing_page")
    except Exception as e:
        entry["error"] = str(e)
    results.append(entry)
    print(eid, doi, entry["is_oa"], entry["pdf_url"] or entry["landing_url"] or entry["error"])
    time.sleep(0.3)

json.dump(results, open(f"{OUT}\\extraction\\oa_status.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n_oa = sum(1 for r in results if r["is_oa"])
n_pdf = sum(1 for r in results if r["pdf_url"])
print()
print("total:", len(results), "| open access:", n_oa, "| has direct pdf url:", n_pdf)
