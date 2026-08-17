# -*- coding: utf-8 -*-
import json, re

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
MS = f"{OUT}\\manuscript"

crossref = json.load(open(f"{MS}\\crossref_meta.json", encoding="utf-8"))

JOURNAL_ABBR = {
    "Journal of Clinical Medicine": "J Clin Med",
    "Frontiers in Cell and Developmental Biology": "Front Cell Dev Biol",
    "BMC Medical Informatics and Decision Making": "BMC Med Inform Decis Mak",
    "BMC Ophthalmology": "BMC Ophthalmol",
    "Frontiers in Medicine": "Front Med (Lausanne)",
    "Ophthalmic and Physiological Optics": "Ophthalmic Physiol Opt",
    "BMC Public Health": "BMC Public Health",
    "Translational Vision Science &amp; Technology": "Transl Vis Sci Technol",
    "DIGITAL HEALTH": "Digit Health",
    "Scientific Reports": "Sci Rep",
    "Vision": "Vision (Basel)",
    "Graefe's Archive for Clinical and Experimental Ophthalmology": "Graefes Arch Clin Exp Ophthalmol",
    "Ophthalmology and Therapy": "Ophthalmol Ther",
    "Life": "Life (Basel)",
    "Investigative Ophthalmology &amp; Visual Science": "Invest Ophthalmol Vis Sci",
    "Frontiers in Bioengineering and Biotechnology": "Front Bioeng Biotechnol",
    "Frontiers in Public Health": "Front Public Health",
    "JAMA Network Open": "JAMA Netw Open",
    "iScience": "iScience",
    "BMJ Open Ophthalmology": "BMJ Open Ophthalmol",
    "PLOS One": "PLoS One",
    "PLOS ONE": "PLoS One",
    "PLoS ONE": "PLoS One",
    "Eye and Vision": "Eye Vis (Lond)",
    "Diagnostics": "Diagnostics (Basel)",
    "Journal of Medical Internet Research": "J Med Internet Res",
    "Annals of Translational Medicine": "Ann Transl Med",
    "British Journal of Ophthalmology": "Br J Ophthalmol",
    "Computer Methods and Programs in Biomedicine": "Comput Methods Programs Biomed",
    "JMIR mHealth and uHealth": "JMIR Mhealth Uhealth",
    "Frontiers in Neuroscience": "Front Neurosci",
    "Computer Modeling in Engineering &amp; Sciences": "Comput Model Eng Sci",
    "Clinical &amp; Experimental Ophthalmology": "Clin Exp Ophthalmol",
    "Frontiers in Computer Science": "Front Comput Sci",
}

BACKGROUND = {
    "H": {
        "authors": ["Holden BA", "Fricke TR", "Wilson DA", "Jong M", "Naidoo KS", "Sankaridurg P", "Wong TY", "Naduvilath TJ", "Resnikoff S"],
        "title": "Global Prevalence of Myopia and High Myopia and Temporal Trends from 2000 through 2050",
        "journal": "Ophthalmology", "year": 2016, "volume": "123", "issue": "5", "page": "1036-1042",
        "doi": "10.1016/j.ophtha.2016.01.006",
    },
    "Q": {
        "authors": ["Whiting PF", "Rutjes AWS", "Westwood ME", "Mallett S", "Deeks JJ", "Reitsma JB", "Leeflang MMG", "Sterne JAC", "Bossuyt PMM"],
        "title": "QUADAS-2: a revised tool for the quality assessment of diagnostic accuracy studies",
        "journal": "Ann Intern Med", "year": 2011, "volume": "155", "issue": "8", "page": "529-536",
        "doi": "10.7326/0003-4819-155-8-201110180-00009",
    },
    "P": {
        "authors": ["McInnes MDF", "Moher D", "Thombs BD", "McGrath TA", "Bossuyt PM", "et al"],
        "title": "Preferred Reporting Items for a Systematic Review and Meta-analysis of Diagnostic Test Accuracy Studies: The PRISMA-DTA Statement",
        "journal": "JAMA", "year": 2018, "volume": "319", "issue": "4", "page": "388-396",
        "doi": "10.1001/jama.2017.19163",
    },
    "PR": {
        "authors": ["Page MJ", "McKenzie JE", "Bossuyt PM", "Boutron I", "Hoffmann TC", "Mulrow CD", "et al"],
        "title": "The PRISMA 2020 statement: an updated guideline for reporting systematic reviews",
        "journal": "BMJ", "year": 2021, "volume": "372", "issue": "", "page": "n71",
        "doi": "10.1136/bmj.n71",
    },
    "T": {
        "authors": ["Tiong EWW", "Soon CYS", "Ong ZZ", "Liu SH", "Qureshi R", "Rauz S", "Ting DSJ"],
        "title": "Deep learning for diagnosing and grading pterygium: a systematic review and meta-analysis",
        "journal": "Comput Biol Med", "year": 2025, "volume": "196", "issue": "Pt A", "page": "110743",
        "doi": "10.1016/j.compbiomed.2025.110743",
    },
}

def html_unescape(s):
    return (s or "").replace("&amp;", "&")

def format_authors(authors):
    if len(authors) > 6:
        return ", ".join(authors[:6]) + ", et al"
    return ", ".join(a for a in authors if a != "et al")

def build_entry(key):
    if key in BACKGROUND:
        b = BACKGROUND[key]
        authors_str = format_authors(b["authors"])
        vol = b["volume"]
        iss = f"({b['issue']})" if b["issue"] else ""
        page = b["page"]
        cite = f"{authors_str}. {b['title']}. {b['journal']}. {b['year']};{vol}{iss}:{page}."
        if b.get("doi"):
            cite += f" doi:{b['doi']}."
        return cite
    else:
        eid = int(key)
        c = crossref.get(str(eid))
        if not c or c.get("error"):
            return f"[reference metadata unavailable for study {eid}]"
        authors_str = format_authors(c.get("authors", []))
        journal = JOURNAL_ABBR.get(c.get("container_title", ""), html_unescape(c.get("container_title", "")))
        vol = c.get("volume", "")
        iss = f"({c['issue']})" if c.get("issue") else ""
        page = c.get("page", "") or c.get("article_number", "")
        year = c.get("year", "")
        title = c.get("title", "").rstrip(".")
        doi = c.get("doi", "")
        if vol:
            cite = f"{authors_str}. {title}. {journal}. {year};{vol}{iss}:{page}."
        else:
            cite = f"{authors_str}. {title}. {journal}. {year}."
        if doi:
            cite += f" doi:{doi}."
        return cite

text = open(f"{MS}\\draft_content.md", encoding="utf-8").read()

pattern = re.compile(r"\{C:([^}]+)\}")
order = []
seen = set()
for m in pattern.finditer(text):
    tokens = [t.strip() for t in m.group(1).split(",")]
    for t in tokens:
        if t not in seen:
            seen.add(t)
            order.append(t)

all_ext_ids = sorted(int(k) for k in crossref.keys())
for eid in all_ext_ids:
    tok = str(eid)
    if tok not in seen:
        seen.add(tok)
        order.append(tok)

number_of = {tok: i + 1 for i, tok in enumerate(order)}
print("Total unique references cited:", len(order))

def repl(m):
    tokens = [t.strip() for t in m.group(1).split(",")]
    nums = [str(number_of[t]) for t in tokens]
    return "\u27e6" + ",".join(nums) + "\u27e7"

new_text = pattern.sub(repl, text)
open(f"{MS}\\draft_content_numbered.md", "w", encoding="utf-8").write(new_text)

references = []
for tok in order:
    references.append(build_entry(tok))

with open(f"{MS}\\references_ordered.json", "w", encoding="utf-8") as f:
    json.dump({"order": order, "references": references}, f, ensure_ascii=False, indent=1)

ext_id_to_refnum = {int(tok): i + 1 for i, tok in enumerate(order) if tok.isdigit()}
json.dump(ext_id_to_refnum, open(f"{MS}\\ext_id_to_refnum.json", "w", encoding="utf-8"), indent=1)

for i, (tok, ref) in enumerate(zip(order, references), 1):
    print(i, tok, "->", ref[:140])
