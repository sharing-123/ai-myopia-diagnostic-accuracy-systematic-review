<p align="center">
  <img src="docs/banner.gif" alt="Rotating 3D evidence map of the 55 included studies" width="100%">
</p>

<h1 align="center">Diagnostic Accuracy of Artificial Intelligence for Detection of Myopia</h1>
<p align="center"><i>Ocular imaging and clinical data, a systematic review of 55 studies published between 2020 and 2026</i></p>

<p align="center">
  <img src="https://img.shields.io/badge/studies-55-2E86AB" alt="55 studies">
  <img src="https://img.shields.io/badge/databases-6-A23B72" alt="6 databases">
  <img src="https://img.shields.io/badge/risk%20of%20bias-QUADAS--2-F18F01" alt="QUADAS-2">
  <img src="https://img.shields.io/badge/reporting-PRISMA--DTA-6A994E" alt="PRISMA-DTA">
  <img src="https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey" alt="License">
</p>

<br>

This repository holds the full working material behind a systematic review of artificial intelligence models built to detect myopia and myopia related structural disease from fundus photographs, optical coherence tomography, and ordinary clinical measurements. The review searched six databases, screened several thousand records down to 55 eligible studies, extracted their diagnostic performance under a shared codebook, and rated each one against QUADAS-2. Everything that went into that process sits in this repository in the form it was actually used, from the raw search exports through to the final manuscript, so a reader can trace any number in the paper back to the record it came from.

## Why this exists

A systematic review makes dozens of judgment calls that never fit inside a manuscript word count. Which records counted as duplicates. Which studies were reclassified from diagnostic to prognostic partway through screening. Why a particular study earned a high risk of bias rating on patient selection but not on the reference standard. Publishing the underlying data and code does not replace the manuscript, it just means those judgment calls are checkable rather than taken on faith.

## Live figures

The static figures reproduced in the manuscript are in `figures/static`. The same data also drives three interactive Plotly charts, published through GitHub Pages, where every point or bar responds to the cursor with the study it represents.

- [Sensitivity and specificity by target condition](https://sharing-123.github.io/ai-myopia-diagnostic-accuracy-systematic-review/figures/interactive/sensitivity_specificity.html)
- [Evidence map, target condition by input modality](https://sharing-123.github.io/ai-myopia-diagnostic-accuracy-systematic-review/figures/interactive/evidence_map.html)
- [Risk of bias by QUADAS-2 domain](https://sharing-123.github.io/ai-myopia-diagnostic-accuracy-systematic-review/figures/interactive/risk_of_bias_by_domain.html)

## Repository layout

```
data/
  records_raw.json                    records identified across all six databases
  records_deduped.json                after duplicate removal
  duplicate_detection_log.json        which records were matched as duplicates and why
  screening_funnel_numbers.json       the counts behind every stage of the PRISMA diagram
  extraction/
    final_extraction_dataset.json     the authoritative extraction for all 55 studies
    codebook.json                     field definitions used during extraction
  tables/
    table3_study_characteristics.json
    table4_diagnostic_performance.json
    table5_high_risk_of_bias.json
    references_ordered.json
    crossref_metadata.json

scripts/
  01 through 09                       search parsing, deduplication, screening, extraction
  10 through 20                       reference building, tables, figures, manuscript assembly
  21, 22                              this README's interactive figures and animated banner

figures/
  static/                             the PNG figures reproduced in the manuscript
  interactive/                        the Plotly HTML behind the live figures above

manuscript/
  SYSTEMATIC_REVIEW_MANUSCRIPT.docx
  PRISMA_2020_flow_diagram.docx
  PRISMA_DTA_checklist.docx
  GRADE_summary_of_findings.docx

docs/
  index.html, banner.gif              GitHub Pages source
```

## Methods in brief

Europe PMC, ScienceDirect, Scopus, PubMed, medRxiv, and the Cochrane Central Register of Controlled Trials were searched without a lower date limit through August 2026. Records were pooled, deduplicated by DOI and fuzzy title matching, and screened by two reviewers against a written codebook, first on title and abstract, then on full text. A record qualified if an artificial intelligence method classified, detected, or graded myopia or a myopia related structural condition present at the time of testing, evaluated against a reference standard measured at the same visit. Prognostic models predicting future onset were kept out of scope on purpose, since forecasting and classifying are different tasks with different reporting standards.

Risk of bias was assessed with QUADAS-2 across all 55 studies, independently by two reviewers, with disagreement resolved by discussion. Meta-analytic pooling of sensitivity and specificity was considered and not performed. Only seven of the 55 studies report a single unambiguous sensitivity and specificity pair. The rest report several values per study across models, thresholds, or subgroups, and two of the five target-condition categories used in the manuscript have zero studies with a poolable pair. Pooling from that small, non-random subset would misrepresent the evidence rather than summarize it, so the manuscript reports descriptive ranges instead and says so explicitly in its methods section.

## Reproducing the pipeline

The scripts were written against this repository's own folder layout and, in a few places, against local file paths from the machine they were built on. They are published as a record of exactly what produced each number and figure, not as a one-command pipeline someone else can run unmodified. Anyone wanting to rerun a stage should expect to adjust the path constants near the top of the relevant script and to supply their own API keys for Crossref or Zotero where those are called.

Most scripts are plain Python 3 with `pandas`, `requests`, and `python-docx`. The GRADE summary of findings table is R, built with `gt`, and needs `webshot2` if you also want the PNG export.

## Manuscript

The full manuscript, including the PRISMA 2020 flow diagram, the PRISMA-DTA checklist, and the GRADE summary of findings table, is in `manuscript/`. A PROSPERO registration number is pending and will be added once assigned.

## Citation

A formal citation will be added once the manuscript is published. In the meantime, please cite this repository directly if you use the extracted data or code, referencing the commit hash of the version used.

## License

The code and extracted data in this repository are released under CC BY 4.0. The underlying primary studies remain the copyright of their original publishers and are cited, not reproduced, throughout.
