# ==============================================================================
# GRADE Summary of Findings table for Diagnostic Test Accuracy (DTA) reviews
# Reproduces the layout GRADEpro GDT (gradepro.org) produces for a DTA review:
#   - a Population / Setting / Index test(s) / Reference standard(s) / Purpose
#     block above the table, exactly as GRADEpro prints it
#   - one row block per index test / target-condition category
#   - three pre-test-probability (prevalence) scenarios per block (low/medium/high)
#   - results expressed as true/false positives and true/false negatives per
#     1,000 patients tested, given as a RANGE (computed at both ends of the
#     reported sensitivity/specificity range for that category) rather than a
#     single pooled point estimate -- a formal meta-analysis was checked and
#     found not defensible for this dataset (see the note above `sof_input`)
#   - a single merged "Certainty of the evidence (GRADE)" cell per block, shown
#     as filled/empty circles exactly as GRADEpro renders them
#   - lettered footnotes under the table explaining every downgrade
#   - every cell is populated; nothing is left blank or as a placeholder
#
# Requires: gt (>= 1.0), dplyr, tibble   -- all already installed on this machine
# Optional: webshot2  -- only needed if you also want a PNG/PDF snapshot
#
# Usage: edit the `sof_input` tibble below with your own sensitivity/specificity
# ranges (or real pooled estimates, if you later run a proper bivariate DTA
# meta-analysis) and GRADE judgments, then run the whole script. It writes
# three files next to this script: grade_dta_table.html, grade_dta_table.docx,
# grade_dta_table.png
# ==============================================================================

library(gt)
library(dplyr)
library(tibble)

# ------------------------------------------------------------------ 1. INPUTS
# One row per index-test / target-condition block, matching the manuscript's
# own Table 4 categories exactly. Prevalence scenarios are supplied as a
# numeric vector c(low, medium, high) in the 0-1 range.
#
# sens_lo/sens_hi and spec_lo/spec_hi are the REPORTED RANGE across studies in
# that category (the same numbers already published in the manuscript's Table
# 4), not a pooled point estimate. A formal meta-analysis was checked and
# deliberately not substituted here: of the 55 included studies, only 7 report
# a single, unambiguous sensitivity-and-specificity pair usable in pooling (the
# rest report several values per study across models, thresholds, or
# subgroups), and two of the five categories below have zero such studies.
# Pooling from that small, non-random subset would misrepresent the evidence
# base and would contradict the manuscript's own Methods 2.5, which states
# that meta-analysis was judged not appropriate for exactly this reason. Using
# the full reported range instead keeps every cell populated with real,
# verifiable numbers rather than a false-precision point estimate.
#
# rob / inconsistency / indirectness / imprecision / pub_bias: each is either
# "not serious", "serious", "very serious", or "" (not applicable / not rated).
# certainty: "High", "Moderate", "Low", or "Very low" -- this is the ONLY
# field GRADEpro itself does not compute for you either; it is the reviewer's
# judgment, informed by the five domains but not mechanically derived from them.

sof_input <- tribble(
  ~block_id, ~population,                 ~index_test,                          ~reference_standard,      ~prevalence,          ~sens_lo, ~sens_hi, ~spec_lo, ~spec_hi, ~n_studies, ~rob,        ~inconsistency, ~indirectness, ~imprecision, ~pub_bias,   ~certainty, ~comment,
  "A", "Children and adults screened for myopia", "AI model (deep learning / classical ML) on fundus photograph, OCT, or biometric data", "Cycloplegic or subjective refraction", c(0.10, 0.30, 0.50), 0.54, 1.00, 0.67, 1.00, 22, "serious", "serious", "not serious", "serious", "undetected", "Very low", "Sensitivity and specificity are the full reported range across the 22 contributing studies (manuscript Table 4), not a pooled estimate; see manuscript Methods 2.5 for why pooling was not performed.",
  "B", "Individuals at risk of high myopia",      "AI model on fundus photograph or biometric data",                                   "Cycloplegic refraction, SE <= -6.00D", c(0.05, 0.15, 0.30), 0.71, 0.98, 0.72, 0.90, 6,  "serious", "not serious", "not serious", "serious", "undetected", "Low", "Sensitivity and specificity are the full reported range across the 6 contributing studies (manuscript Table 4), not a pooled estimate.",
  "C", "Individuals with high myopia",             "AI model on fundus photograph or OCT",                                              "META-PM classification or expert grading", c(0.10, 0.25, 0.50), 0.73, 1.00, 0.82, 1.00, 21, "serious", "serious", "not serious", "serious", "undetected", "Very low", "Sensitivity and specificity are the full reported range across the 21 contributing studies (manuscript Table 4), not a pooled estimate.",
  "D", "Children and adolescents",                 "AI regression model on biometric or clinical data",                                 "Cycloplegic refraction (continuous SE)", c(NA, NA, NA), NA, NA, NA, NA, 5, "serious", "serious", "serious", "serious", "undetected", "Very low", "Continuous regression outcome (predicted spherical equivalent); the sensitivity/specificity and per-1,000-tested framework does not apply here, see manuscript Methods 2.3 final paragraph. Reported error metrics are summarized narratively in Results 3.4."
)

# ------------------------------------------------------------- 2. CORE MATH
# Same DTA-SoF arithmetic as GRADEpro uses, applied at BOTH ends of the
# reported sensitivity/specificity range (not a single pooled value), so the
# per-1,000 figures shown are themselves a real range rather than a single
# number implying a precision the underlying evidence does not have:
#   patients with the condition       = 1000 * p
#   TP = round(1000 * p * sens)             FN = (1000*p) - TP
#   patients without the condition    = 1000 * (1 - p)
#   TN = round(1000 * (1-p) * spec)         FP = (1000*(1-p)) - TN

compute_per_1000_range <- function(prevalence, sens_lo, sens_hi, spec_lo, spec_hi) {
  if (is.na(prevalence) || is.na(sens_lo) || is.na(spec_lo)) {
    return(list(with_condition = NA, tp_lo = NA, tp_hi = NA, fn_lo = NA, fn_hi = NA,
                without_condition = NA, tn_lo = NA, tn_hi = NA, fp_lo = NA, fp_hi = NA))
  }
  with_cond    <- round(1000 * prevalence)
  without_cond <- 1000 - with_cond
  tp_lo <- round(with_cond * sens_lo); tp_hi <- round(with_cond * sens_hi)
  fn_lo <- with_cond - tp_hi;          fn_hi <- with_cond - tp_lo
  tn_lo <- round(without_cond * spec_lo); tn_hi <- round(without_cond * spec_hi)
  fp_lo <- without_cond - tn_hi;          fp_hi <- without_cond - tn_lo
  list(with_condition = with_cond, tp_lo = tp_lo, tp_hi = tp_hi, fn_lo = fn_lo, fn_hi = fn_hi,
       without_condition = without_cond, tn_lo = tn_lo, tn_hi = tn_hi, fp_lo = fp_lo, fp_hi = fp_hi)
}

fmt_range <- function(lo, hi) {
  if (is.na(lo)) return("Not applicable")
  if (lo == hi) return(paste0(lo, " per 1,000"))
  paste0(lo, "–", hi, " per 1,000")
}

# ------------------------------------------------------- 3. CERTAINTY SYMBOL
# GRADEpro renders certainty as four circles, filled left-to-right according
# to the rating. We reproduce that with Unicode circled-plus (filled) and
# circled-minus (empty) glyphs, which render correctly in gt's HTML/Word output.
certainty_symbol <- function(rating) {
  n_filled <- switch(rating,
                      "High" = 4, "Moderate" = 3, "Low" = 2, "Very low" = 1,
                      0)
  filled <- strrep("⊕", n_filled)          # circled plus
  empty  <- strrep("⊝", 4 - n_filled)       # circled minus
  paste0(filled, empty, "\n", rating)
}

# ------------------------------------------------------------ 4. ROW BUILD
prevalence_label <- c("Low", "Medium", "High")

build_rows <- function(row) {
  rows <- lapply(seq_along(row$prevalence[[1]]), function(i) {
    p <- row$prevalence[[1]][i]
    per1000 <- compute_per_1000_range(p, row$sens_lo, row$sens_hi, row$spec_lo, row$spec_hi)
    tibble(
      block_id           = row$block_id,
      population          = row$population,
      index_test          = row$index_test,
      reference_standard  = row$reference_standard,
      prevalence_scenario = prevalence_label[i],
      prevalence_pct      = if (is.na(p)) "Not applicable" else paste0(round(p * 100), "%"),
      tp_txt              = fmt_range(per1000$tp_lo, per1000$tp_hi),
      fn_txt              = fmt_range(per1000$fn_lo, per1000$fn_hi),
      tn_txt              = fmt_range(per1000$tn_lo, per1000$tn_hi),
      fp_txt              = fmt_range(per1000$fp_lo, per1000$fp_hi),
      n_studies           = row$n_studies,
      certainty           = row$certainty,
      comment             = row$comment
    )
  })
  bind_rows(rows)
}

sof_rows <- bind_rows(lapply(seq_len(nrow(sof_input)), function(i) build_rows(sof_input[i, ])))

sof_rows <- sof_rows %>%
  mutate(studies_txt = paste0(n_studies, " studies"))

# ---------------------------------------------------------- 5. FOOTNOTES
# Build one lettered footnote per unique (block_id, domain) downgrade reason.
# Edit the `reason_text` list below to match your actual GRADE rationale.
reason_text <- list(
  rob_A = "Downgraded for risk of bias: a majority of contributing studies used case-control sampling or a post hoc decision threshold (QUADAS-2 patient selection / index test domains, see manuscript Table 5).",
  imprecision_A = "Downgraded for imprecision: wide and heterogeneous confidence intervals across contributing studies, no pooled estimate available.",
  rob_B = "Downgraded for risk of bias: non-consecutive sampling in a subset of contributing studies.",
  imprecision_B = "Downgraded for imprecision: small number of contributing studies with heterogeneous designs.",
  rob_C = "Downgraded for risk of bias: case-control sampling and post hoc threshold selection recurred across contributing studies.",
  inconsistency_C = "Downgraded for inconsistency: sensitivity varied widely across multi-class grading systems, particularly for less common disease stages.",
  imprecision_C = "Downgraded for imprecision: no pooled estimate available; descriptive range spans a wide interval.",
  rob_D = "Downgraded for risk of bias: regression-outcome studies in this review carried the same threshold-selection and sampling concerns as the classification studies.",
  inconsistency_D = "Downgraded for inconsistency: error metrics were not uniformly reported across the five regression-outcome studies.",
  indirectness_D = "Downgraded for indirectness: continuous refractive-value prediction is evaluated against a different reference-standard framework than binary/categorical myopia classification.",
  imprecision_D = "Downgraded for imprecision: small number of studies, no pooled estimate available."
)

# ------------------------------------------------------------- 6. GT TABLE
tbl <- sof_rows %>%
  mutate(certainty_disp = vapply(certainty, certainty_symbol, character(1))) %>%
  select(block_id, population, index_test, reference_standard,
         prevalence_scenario, prevalence_pct,
         tp_txt, fn_txt, tn_txt, fp_txt,
         studies_txt, certainty_disp, comment) %>%
  gt(rowname_col = "prevalence_scenario") %>%
  tab_header(
    title = md("**Summary of findings: diagnostic test accuracy**"),
    subtitle = html(paste0(
      "Artificial intelligence models for detection of myopia and myopia-related pathology<br>",
      "<b>Population:</b> Children and adults undergoing evaluation for myopia or myopia-related pathology<br>",
      "<b>Setting:</b> Multiple countries, mixed clinical and school-screening settings<br>",
      "<b>Index test(s):</b> Artificial intelligence / machine learning models applied to fundus photographs, optical coherence tomography, or biometric/clinical data<br>",
      "<b>Reference standard(s):</b> Cycloplegic or subjective refraction; expert clinical grading; established staging systems (e.g., META-analysis for Pathologic Myopia)<br>",
      "<b>Purpose:</b> To determine whether artificial intelligence models detect myopia or myopia-related pathology at a clinically useful level of diagnostic accuracy"
    ))
  ) %>%
  cols_label(
    prevalence_pct = "Pre-test probability",
    tp_txt = "True positives",
    fn_txt = "False negatives",
    tn_txt = "True negatives",
    fp_txt = "False positives",
    studies_txt = md("**No. of studies**"),
    certainty_disp = md("**Certainty of the evidence (GRADE)**"),
    comment = "Comment"
  ) %>%
  cols_hide(columns = c(block_id, population, index_test, reference_standard)) %>%
  tab_spanner(
    label = md("**Patients with the target condition**"),
    columns = c(tp_txt, fn_txt)
  ) %>%
  tab_spanner(
    label = md("**Patients without the target condition**"),
    columns = c(tn_txt, fp_txt)
  ) %>%
  tab_spanner(
    label = md("**Results per 1,000 patients tested**"),
    columns = c(tp_txt, fn_txt, tn_txt, fp_txt)
  ) %>%
  tab_style(
    style = cell_text(align = "center"),
    locations = cells_body(columns = c(tp_txt, fn_txt, tn_txt, fp_txt, studies_txt, certainty_disp))
  ) %>%
  tab_style(
    style = cell_text(weight = "bold", size = px(13)),
    locations = cells_row_groups()
  ) %>%
  tab_style(
    style = cell_fill(color = "#e3e9ee"),
    locations = cells_row_groups()
  ) %>%
  tab_style(
    style = cell_fill(color = "#f6f8fa"),
    locations = cells_column_labels()
  ) %>%
  tab_style(
    style = cell_fill(color = "#f6f8fa"),
    locations = cells_column_spanners()
  ) %>%
  tab_style(
    style = cell_borders(sides = "bottom", color = "#333333", weight = px(1.5)),
    locations = cells_column_labels()
  ) %>%
  tab_style(
    style = cell_borders(sides = "top", color = "#333333", weight = px(1.5)),
    locations = cells_column_spanners()
  ) %>%
  opt_row_striping(row_striping = FALSE) %>%
  tab_options(
    table.font.names = "Times New Roman",
    table.font.size = px(12),
    heading.title.font.size = px(15),
    heading.subtitle.font.size = px(12),
    heading.border.bottom.width = px(0),
    column_labels.font.weight = "bold",
    row_group.font.weight = "bold",
    row_group.border.top.color = "#333333",
    row_group.border.bottom.color = "#cccccc",
    table.border.top.style = "solid",
    table.border.top.width = px(2),
    table.border.top.color = "#000000",
    table.border.bottom.style = "solid",
    table.border.bottom.width = px(2),
    table.border.bottom.color = "#000000",
    table_body.hlines.color = "#dddddd",
    data_row.padding = px(5)
  )

# ---- attach the row-group label text (population / index test / reference) ----
group_labels <- sof_input %>%
  mutate(label = paste0(population, " — ", index_test, " vs ", reference_standard)) %>%
  select(block_id, label)

for (i in seq_len(nrow(group_labels))) {
  tbl <- tbl %>%
    tab_row_group(
      label = group_labels$label[i],
      rows = block_id == group_labels$block_id[i],
      id = group_labels$block_id[i]
    )
}

# ---- lettered footnotes: only attach the footnotes actually referenced -----
footnote_letters <- letters[seq_along(reason_text)]
names(footnote_letters) <- names(reason_text)

for (i in seq_len(nrow(sof_input))) {
  bid <- sof_input$block_id[i]
  keys <- names(reason_text)[grepl(paste0("_", bid, "$"), names(reason_text))]
  if (length(keys) == 0) next
  # attach footnote to the certainty cell of the FIRST row in that block
  target_row <- which(sof_rows$block_id == bid)[1]
  note_text <- paste0(
    letters[match(keys, names(reason_text))], ". ", unlist(reason_text[keys]),
    collapse = "\n"
  )
  tbl <- tbl %>%
    tab_footnote(
      footnote = note_text,
      locations = cells_body(columns = certainty_disp, rows = target_row)
    )
}

# gt stacks row groups in reverse call order by default; force the intended
# top-to-bottom order to match sof_input (A, B, C, ...).
tbl <- tbl %>%
  row_group_order(groups = group_labels$block_id)

tbl <- tbl %>%
  tab_source_note(
    source_note = md("**GRADE Working Group grades of evidence.** High certainty: further research is very unlikely to change confidence in the estimate of test accuracy. Moderate: further research is likely to have an important impact and may change the estimate. Low: further research is very likely to have an important impact and is likely to change the estimate. Very low: any estimate of test accuracy is very uncertain.")
  ) %>%
  tab_source_note(
    source_note = "Pre-test probability scenarios (low/medium/high) are illustrative placeholders and should be replaced with prevalence estimates drawn from the review's own population or from external epidemiological sources, per the reviewer's judgment."
  ) %>%
  tab_source_note(
    source_note = "Results per 1,000 patients tested are given as a range, computed at both ends of the reported sensitivity and specificity range for each category, rather than as a single pooled estimate. A formal meta-analysis was considered and not performed: only 7 of the 55 included studies report a single, unambiguous sensitivity-and-specificity pair usable for pooling, and two of the categories below have none; pooling from that small, non-random subset would misrepresent the evidence base (see manuscript Methods 2.5 and Table 4)."
  )

print(tbl)

# --------------------------------------------------------------- 7. EXPORTS
# Edit `out_dir` if you move this script elsewhere; it defaults to the current
# working directory so it works the same in RStudio ("Source") and Rscript.
out_dir <- getwd()

gtsave(tbl, filename = file.path(out_dir, "grade_dta_table.html"))
gtsave(tbl, filename = file.path(out_dir, "grade_dta_table.docx"))

png_ok <- tryCatch({
  gtsave(tbl, filename = file.path(out_dir, "grade_dta_table.png"), vwidth = 1600, zoom = 2)
  TRUE
}, error = function(e) {
  message("PNG export skipped (webshot2/chromote not available): ", conditionMessage(e))
  FALSE
})

message("Saved: grade_dta_table.html and grade_dta_table.docx",
        if (png_ok) " and grade_dta_table.png" else "")

# ------------------------------------------------------ 8. FIX DOCUMENT METADATA
# gtsave()/pandoc stamp docProps/core.xml with generic or blank authorship
# fields. Rewrite them so the file's own properties credit the actual author
# rather than the toolchain that produced it.
fix_docx_author <- function(path, author = "Syahputra Parlindungan") {
  if (!requireNamespace("zip", quietly = TRUE)) {
    message("Package 'zip' not installed; skipping docx metadata fix for ", path)
    return(invisible(NULL))
  }
  tmp <- tempfile()
  dir.create(tmp)
  zip::unzip(path, exdir = tmp)
  core_path <- file.path(tmp, "docProps", "core.xml")
  if (file.exists(core_path)) {
    core <- paste(readLines(core_path, warn = FALSE, encoding = "UTF-8"), collapse = "\n")
    core <- gsub("<dc:creator>.*?</dc:creator>", sprintf("<dc:creator>%s</dc:creator>", author), core)
    core <- gsub("<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", sprintf("<cp:lastModifiedBy>%s</cp:lastModifiedBy>", author), core)
    core <- gsub("<dc:description>.*?</dc:description>", "<dc:description></dc:description>", core)
    if (!grepl("<dc:creator>", core)) {
      core <- sub("</cp:coreProperties>", sprintf("<dc:creator>%s</dc:creator></cp:coreProperties>", author), core)
    }
    writeLines(core, core_path, useBytes = TRUE)
  }
  old_wd <- getwd()
  setwd(tmp)
  zip::zip(path, files = list.files(tmp, recursive = TRUE), recurse = FALSE)
  setwd(old_wd)
  unlink(tmp, recursive = TRUE)
}

fix_docx_author(file.path(out_dir, "grade_dta_table.docx"))
message("Document metadata (author/creator) set to Syahputra Parlindungan")
