# -*- coding: utf-8 -*-
"""Stage A: Title/Abstract screening against PICO eligibility criteria.
Applies rule-based, documented exclusion reasons. Every record gets exactly
one primary exclusion reason (first rule that fires) or is marked INCLUDE.
"""
import json, re
from collections import defaultdict, Counter

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"

with open(f"{OUT}\\records_deduped.json", encoding="utf-8") as f:
    records = json.load(f)

# ---------------- keyword sets ----------------
STRONG_AI = [
    "artificial intelligence", "machine learning", "deep learning", "neural network",
    "convolutional neural network", r"\bcnn\b", "support vector machine", r"\bsvm\b",
    "random forest", "deep-learning", "machine-learning", "transfer learning",
    "computer vision", "ai-based", "ai-assisted", "ai model", "ai algorithm", "ai system",
    "gradient boosting", "xgboost", "ensemble learning", "ensemble machine",
    "generative adversarial network", r"\bgan\b", "large language model", "chatgpt",
    "artificial neural network", r"\bann\b",
    "reinforcement learning", "natural language processing", "u-net", "resnet",
    "efficientnet", "vision transformer", "supervised learning", "unsupervised learning",
    "genetic algorithm", "fuzzy logic", "k-nearest neighbor", "naive bayes",
    "decision tree model", "decision-tree", "boosting model", "quantum machine learning",
    "intelligent grading", "intelligent diagnos", "intelligent screening",
    "intelligent detection", "intelligent classification", "intelligent recognition",
    "automated grading system", "automated diagnostic system", "computer-aided diagnosis",
    "computer-aided detection", r"\bcad system\b", "backbone network", "softmax",
    "long-tail(ed)? learning", "image recognition model", "attention mechanism",
    "encoder-decoder", "feature extraction network", "few-shot learning",
]
STRONG_AI_RE = re.compile("|".join(STRONG_AI), re.I)

# hedging/future-outlook language: if EVERY AI-term mention is wrapped in this kind of
# language, the AI term is being cited as background/future-direction, not as the
# study's actual method -> not a genuine AI/ML primary study
HEDGE_RE = re.compile(
    r"future|promis|potential(?!ly validated)|likely to|may (aid|help|improve|assist|"
    r"offer|enhance)|could (aid|help|improve|assist|offer|enhance)|emerging role|"
    r"hold(s)? promise|growing interest|increasingly being|advent of|advancement of|"
    r"in the coming|next[- ]generation|expected to|remains to be|yet to be|"
    r"further (research|studies) (is|are) needed|avenues for|is likely to increase",
    re.I)

def ai_is_methodological(title, abstract):
    """True if at least one AI/ML mention is not merely hedged background/future-outlook text."""
    if STRONG_AI_RE.search(title):
        return True  # AI named in the title = core topic, trust it
    if not abstract:
        return False
    for m in STRONG_AI_RE.finditer(abstract):
        s, e = max(0, m.start() - 130), min(len(abstract), m.end() + 130)
        if not HEDGE_RE.search(abstract[s:e]):
            return True
    return False

REFRACTIVE_TERMS = [
    "refractive error", "myopia", "myopic", "nearsighted", "near-sighted", "shortsighted",
    "short-sighted", "hyperopia", "hyperopic", "farsighted", "far-sighted", "astigmatism",
    "astigmatic", "ametropia", "spherical equivalent", "presbyopia", "presbyopic",
    "anisometropia", "refractive status", "emmetropia", "emmetropization",
]
REFRACTIVE_RE = re.compile("|".join(REFRACTIVE_TERMS), re.I)

# study-type exclusions (title-first, checked also in abstract)
REVIEW_RE = re.compile(r"systematic review|meta-analysis|meta analysis|scoping review|"
                        r"narrative review|literature review|umbrella review|^review\b", re.I)
CASE_REPORT_RE = re.compile(r"\bcase report\b|\bcase series\b|\ba case of\b", re.I)
EDITORIAL_RE = re.compile(r"^letter\b|^comment\b|^reply\b|^response to\b|^erratum\b|"
                           r"^corrigendum\b|^retraction\b|^author'?s? reply\b|^editorial\b|"
                           r"^correspondence\b", re.I)
PROTOCOL_RE = re.compile(r"\bstudy protocol\b|\btrial protocol\b|\bprotocol for\b", re.I)
CONFERENCE_JOURNAL_RE = re.compile(r"conference|proceedings|symposium abstracts?", re.I)
NOT_PRIMARY_SOURCE_RE = re.compile(
    r"statpearls|research square|medrxiv|biorxiv|preprints\.org|ssrn|arxiv|"
    r"authorea|f1000research(?! - version)|wellcome open research", re.I)

ANIMAL_RE = re.compile(
    r"\bmice\b|\bmouse\b|\bmurine\b|\brat model\b|\brats\b|\brabbit(s)?\b|\bguinea pig(s)?\b|"
    r"\bchick embryo\b|\bzebrafish\b|\bnon-human primate\b|\bin vitro\b|\bex vivo\b|"
    r"\bcanine\b|\bfeline\b|\bporcine\b|\bbovine\b|\bchicken(s)?\b(?!.*(child|patient|human))",
    re.I)
HUMAN_RESCUE_RE = re.compile(r"\bpatients?\b|\bchildren\b|\badults?\b|\bhuman(s)?\b|\bparticipants?\b|"
                              r"\bsubjects?\b|\bclinical\b", re.I)

# Off-topic disease anchors (used only when title lacks refractive term AND abstract mention is likely incidental)
OFFTOPIC_TITLE_RE = re.compile(
    r"diabetic retinopathy|glaucoma|macular degeneration|retinopathy of prematurity|"
    r"retinal vein occlusion|uveitis|dry eye disease|corneal ulcer|keratitis|trachoma|"
    r"conjunctivitis|orbital|eyelid|strabismus surgery outcome|retinal detachment(?! .*refract)",
    re.I)

EYE_CONTEXT_RE = re.compile(
    r"\beye(s)?\b|ocular|\bvision\b|visual|retina|retinal|cornea|corneal|spectacle|"
    r"\bdiopter|refraction|refractive|ophthalm|optomet|fundus|axial length|cycloplegic|"
    r"\bsphere\b|contact lens|intraocular|pupil|iris\b|lens\b|orthokeratology|"
    r"\bpatients?\b|\bchildren\b|\bpediatric\b|\bclinical\b|vision screening", re.I)

OUTCOME_RE = re.compile(
    r"detect|diagnos|screen|predict|classif|manage|management|treatment|control|monitor|"
    r"progression|onset|risk|assess|estimat|forecast", re.I)

def norm(s):
    return (s or "").strip()

def screen(rec):
    title = norm(rec.get("title"))
    abstract = norm(rec.get("abstract"))
    journal = norm(rec.get("journal"))
    text_all = f"{title} {abstract}".strip()
    lang = norm(rec.get("language"))

    if not title:
        return "EXCLUDE", "R0_no_title", "Record has no retrievable title"

    # R6 language (only Scopus provides this field reliably)
    if lang and lang.lower() != "english":
        return "EXCLUDE", "R6_language", f"Non-English language ({lang})"

    # PubMed-authoritative article type tags (more reliable than title regex)
    pm_types = [t.lower() for t in rec.get("pubmed_article_types", [])]
    if pm_types:
        if any("review" in t for t in pm_types) and "systematic review" not in title.lower():
            return "EXCLUDE", "R4a_review_type", f"PubMed article type: {rec.get('pubmed_article_types')}"
        if any("case reports" in t for t in pm_types):
            return "EXCLUDE", "R4b_case_report", f"PubMed article type: {rec.get('pubmed_article_types')}"
        if any(t in ("editorial", "letter", "comment", "news") for t in pm_types):
            return "EXCLUDE", "R4c_editorial", f"PubMed article type: {rec.get('pubmed_article_types')}"

    # R1 not peer-reviewed / grey literature source
    if NOT_PRIMARY_SOURCE_RE.search(journal) or NOT_PRIMARY_SOURCE_RE.search(title):
        return "EXCLUDE", "R1_preprint_grey_lit", f"Preprint/grey literature source ({journal or 'n/a'}), not a peer-reviewed publication"

    # R4 wrong publication type - title-based
    if REVIEW_RE.search(title):
        return "EXCLUDE", "R4a_review_type", "Publication type is a systematic/narrative/scoping review or meta-analysis (background literature, not a primary study)"
    if CASE_REPORT_RE.search(title) or CASE_REPORT_RE.search(abstract[:300]):
        return "EXCLUDE", "R4b_case_report", "Case report/case series (single or few cases, not eligible primary study design)"
    if EDITORIAL_RE.search(title):
        return "EXCLUDE", "R4c_editorial", "Letter/comment/editorial/erratum/reply, not original research"
    if PROTOCOL_RE.search(title):
        return "EXCLUDE", "R4d_protocol", "Study protocol only, no results reported yet"
    if CONFERENCE_JOURNAL_RE.search(journal):
        return "EXCLUDE", "R4e_conference_abstract", f"Conference proceedings/abstract only ({journal})"
    if journal.lower() in ("statpearls",) or "statpearls" in journal.lower():
        return "EXCLUDE", "R4f_reference_chapter", "Reference textbook chapter, not original research"

    has_ref = bool(REFRACTIVE_RE.search(text_all))
    has_outcome = bool(OUTCOME_RE.search(text_all))
    title_has_ref = bool(REFRACTIVE_RE.search(title))
    title_offtopic = bool(OFFTOPIC_TITLE_RE.search(title)) and not title_has_ref
    has_eye_context = bool(EYE_CONTEXT_RE.search(text_all))

    # R2 population/topic mismatch
    if not has_ref:
        return "EXCLUDE", "R2_no_refractive_error", "No mention of refractive error / myopia / hyperopia / astigmatism / ametropia / presbyopia in title or abstract"
    if not has_eye_context:
        return "EXCLUDE", "R2_nonophthalmic_usage", "Refractive-error term (e.g. 'myopia') used in a non-ophthalmic/metaphorical sense (e.g. algorithmic 'myopia', short-term financial 'myopia') - no eye/vision/clinical context found"
    if title_offtopic:
        return "EXCLUDE", "R2_offtopic_primary_focus", f"Title indicates primary focus is a different ocular condition, refractive error only incidental in abstract"

    # R3 no genuine AI/ML intervention (methodological use, not just a hedged background mention)
    if not ai_is_methodological(title, abstract):
        return "EXCLUDE", "R3_no_ai_ml", "No artificial intelligence / machine learning method used as the actual study methodology (either absent, or only mentioned as background/future-outlook text, e.g. 'AI may aid future diagnosis')"

    # R5 animal / non-human study
    if ANIMAL_RE.search(text_all) and not HUMAN_RESCUE_RE.search(text_all):
        return "EXCLUDE", "R5_animal_nonhuman", "Animal model / in-vitro / ex-vivo study, no human clinical data"

    # R7 outcome mismatch (AI + refractive term present, but no detection/management framing)
    if not has_outcome:
        return "EXCLUDE", "R7_outcome_mismatch", "AI/ML and refractive error both mentioned, but no detection, diagnosis, screening, prediction or management outcome framing found"

    return "INCLUDE", "", ""

results = []
reason_counter = Counter()
for rec in records:
    verdict, code, explanation = screen(rec)
    rec["screen_verdict"] = verdict
    rec["screen_reason_code"] = code
    rec["screen_reason_text"] = explanation
    results.append(rec)
    reason_counter[code if code else "INCLUDE"] += 1

included = [r for r in results if r["screen_verdict"] == "INCLUDE"]
excluded = [r for r in results if r["screen_verdict"] == "EXCLUDE"]

print("Total screened:", len(results))
print("Passed title/abstract screening (-> sought for retrieval):", len(included))
print("Excluded at title/abstract stage:", len(excluded))
print()
print("Exclusion reason breakdown:")
for code, n in reason_counter.most_common():
    print(f"  {code}: {n}")

with open(f"{OUT}\\records_screened.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
