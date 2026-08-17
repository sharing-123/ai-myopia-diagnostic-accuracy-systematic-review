# -*- coding: utf-8 -*-
"""Parse all 4 available source exports into one unified JSON list of records."""
import bibtexparser, csv, json, re, sys
csv.field_size_limit(2**31 - 1)

DL = r"C:\Users\allam\Downloads"
OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"

records = []

def clean(s):
    if not s:
        return ""
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace("{", "").replace("}", "")
    return s

# ---------- Europe PMC bib ----------
with open(f"{DL}\\europepmc.bib", encoding="utf-8") as f:
    bib = bibtexparser.load(f)
for e in bib.entries:
    records.append({
        "source": "Europe PMC",
        "title": clean(e.get("title", "")),
        "authors": clean(e.get("author", "")),
        "year": clean(e.get("year", "")),
        "journal": clean(e.get("journal", "")),
        "doi": clean(e.get("doi", "")).lower(),
        "abstract": clean(e.get("abstract", "")),
        "pmid": e.get("ID", "").replace("PMID:", "").strip(),
        "entrytype": e.get("ENTRYTYPE", ""),
    })

# ---------- ScienceDirect bib x4 ----------
sd_files = [
    "ScienceDirect_citations_1786627948865.bib",
    "ScienceDirect_citations_1786627931535.bib",
    "ScienceDirect_citations_1786627917083.bib",
    "ScienceDirect_citations_1786627073073.bib",
]
for fn in sd_files:
    with open(f"{DL}\\{fn}", encoding="utf-8") as f:
        bib = bibtexparser.load(f)
    for e in bib.entries:
        records.append({
            "source": "ScienceDirect",
            "title": clean(e.get("title", "")),
            "authors": clean(e.get("author", "")),
            "year": clean(e.get("year", "")),
            "journal": clean(e.get("journal", "")),
            "doi": clean(e.get("doi", "")).lower().replace("https://doi.org/", ""),
            "abstract": clean(e.get("abstract", "")),
            "pmid": "",
        })

# ---------- Scopus CSV ----------
with open(f"{DL}\\scopus_export_Aug 13-2026_ff5ec6ef-8070-4a76-bcff-6a641800ea90.csv", encoding="utf-8-sig") as f:
    r = csv.DictReader(f)
    for row in r:
        records.append({
            "source": "Scopus",
            "title": clean(row.get("Title", "")),
            "authors": clean(row.get("Authors", "")),
            "year": clean(row.get("Year", "")),
            "journal": clean(row.get("Source title", "")),
            "doi": clean(row.get("DOI", "")).lower(),
            "abstract": clean(row.get("Abstract", "")),
            "pmid": clean(row.get("PubMed ID", "")),
            "doc_type": clean(row.get("Document Type", "")),
            "language": clean(row.get("Language of Original Document", "")),
        })

# ---------- PubMed CSV (csv-artificial-set.csv) ----------
with open(f"{DL}\\csv-artificial-set.csv", encoding="utf-8-sig") as f:
    r = csv.DictReader(f)
    for row in r:
        records.append({
            "source": "PubMed",
            "title": clean(row.get("Title", "")),
            "authors": clean(row.get("Authors", "")),
            "year": clean(row.get("Publication Year", "")),
            "journal": clean(row.get("Journal/Book", "")),
            "doi": clean(row.get("DOI", "")).lower(),
            "abstract": "",  # not exported by PubMed CSV
            "pmid": clean(row.get("PMID", "")),
        })

print("Total parsed records:", len(records))
by_source = {}
for rec in records:
    by_source[rec["source"]] = by_source.get(rec["source"], 0) + 1
print(json.dumps(by_source, indent=2))

with open(f"{OUT}\\records_raw.json", "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)
