#!/usr/bin/env Rscript
# Follow-up verification against updated cskemp/parity commit 6411ace
# (May 7 2025 Kinbank snapshot + read_demonstratives.R) for Kemp (2026),
# Nature Communications 17, 358 (DOI: 10.1038/s41467-025-67463-4).
# Repo URL: https://github.com/cskemp/parity (commit 6411ace96cb785a49a1f53abe343dc4e45ff9da8)
# Usage: Rscript verify_followup_2026-12-26.R <path-to-parity-repo>

args <- commandArgs(trailingOnly = TRUE)
repo <- if (length(args) >= 1) args[1] else "/tmp/audit_kemp_2026_symmetry/parity"

suppressPackageStartupMessages({
  library(lingtypology)
  library(tidyverse)
  library(glmmTMB)
  library(stringi)
})

logistic <- function(x) 1 / (1 + exp(-x))
uniques <- c("", "Bookkeeping", "Mixed Language", "Pidgin", "Sign Language", "Speech register", "Unattested", "Unclassifiable")
gl <- glottolog %>%
  select(language, glottocode, iso, area, affiliation, longitude, latitude) %>%
  mutate(langfamily = map_chr(str_split(affiliation, ", "), 1)) %>%
  mutate(rownum = row_number()) %>%
  mutate(langfamily = if_else(langfamily %in% uniques, paste0(langfamily, rownum), langfamily)) %>%
  select(glottocode, langfamily)

clean_kinterms <- function(kinterm) {
  kinterm <- tolower(kinterm)
  kinterm <- stringr::str_remove_all(kinterm, "\\(.*\\)")
  kinterm <- gsub("^(.*?)(,|;).*", "\\1", kinterm)
  kinterm <- stringi::stri_replace_all_charclass(kinterm, "\\p{WHITE_SPACE}", "")
  stringi::stri_trans_nfc(kinterm)
}

cat("=== 1. EXACT KINBANK BUG-FIX IMPACT ON MAY 7 2025 SNAPSHOT (commit 6411ace) ===\n")
kf <- read_csv(file.path(repo, "data", "rawdata", "kinbank", "forms.csv"), show_col_types = FALSE)
kl <- read_csv(file.path(repo, "data", "rawdata", "kinbank", "languages.csv"), show_col_types = FALSE) %>%
  rename(Language_ID = ID) %>%
  select(Language_ID, Glottocode, Glottolog_Name)
kb_pub <- read_csv(file.path(repo, "data", "kinbank_kinship.csv"), show_col_types = FALSE)

k_ps_pub <- c("mMB","mMZ","mFeB","mFyB","mFeZ","mFyZ","mMeZ","mMyZ","mMeB","mMyB",
              "fMB","fMZ","fFeB","fFyB","fFeZ","fFyZ","fMeZ","fMyZ","fMeB","fMyB")
k_ps_fix <- c(k_ps_pub, "mFB", "mFZ", "fFB", "fFZ")
k_cous_pub <- c("mFZD","mFBD","mBD","mZD","mFBS","mFZS","mMBS","mMZS",
                "mFeBS","mFyBS","mFeZS","mFyZS","mFeBD","mFyBD","mFeZD","mFyZD",
                "mMeBS","mMyBS","mMeZS","mMyZS","mMeBD","mMyBD","mMeZD","mMyZD",
                "mFBeS","mFByS","mFZeS","mFZyS","mFBeD","mFByD","mFZeD","mFZyD",
                "mMBeS","mMByS","mMZeS","mMZyS","mMBeD","mMByD","mMZeD","mMZyD",
                "fFZD","fFBD","fBD","fZD","fFBS","fFZS","fMBS","fMZS",
                "fFeBS","fFyBS","fFeZS","fFyZS","fFeBD","fFyBD","fFeZD","fFyZD",
                "fMeBS","fMyBS","fMeZS","fMyZS","fMeBD","fMyBD","fMeZD","fMyZD",
                "fFBeS","fFByS","fFZeS","fFZyS","fFBeD","fFByD","fFZeD","fFZyD",
                "fMBeS","fMByS","fMZeS","fMZyS","fMBeD","fMByD","fMZeD","fMZyD")
k_cous_fix <- recode(k_cous_pub, "mBD" = "mMBD", "mZD" = "mMZD", "fBD" = "fMBD", "fZD" = "fMZD")

compute_kb <- function(klist) {
  kf %>%
    select(Language_ID, Parameter_ID, Form) %>%
    filter(Parameter_ID %in% klist) %>%
    mutate(Form = clean_kinterms(Form)) %>%
    left_join(kl, by = "Language_ID") %>%
    group_by(Language_ID, Glottocode, Glottolog_Name, Form) %>%
    summarize(ext = paste(sort(unique(Parameter_ID)), collapse = ","), .groups = "drop") %>%
    select(-Form) %>%
    distinct() %>%
    group_by(Language_ID, Glottocode, Glottolog_Name) %>%
    summarize(size = n(), .groups = "drop") %>%
    rename(glottocode = Glottocode, language_ID = Language_ID) %>%
    mutate(glottocode = ifelse(glottocode == "tupi1239", "tupi1276", glottocode))
}

analyze_pair <- function(cls_name, pub_list, fix_list) {
  s_pub <- compute_kb(pub_list)
  s_fix <- compute_kb(fix_list)
  saved <- kb_pub %>% filter(class == cls_name)
  exact_match <- identical(
    s_pub %>% arrange(language_ID) %>% select(language_ID, glottocode, size),
    saved %>% arrange(language_ID) %>% select(language_ID, glottocode, size) %>% mutate(size = as.integer(size))
  )
  m <- full_join(s_pub %>% select(language_ID, glottocode, size_pub = size),
                 s_fix %>% select(language_ID, glottocode, size_fix = size),
                 by = c("language_ID", "glottocode"))
  changed <- sum(is.na(m$size_pub) | is.na(m$size_fix) | m$size_pub != m$size_fix)
  flips_gt1 <- sum(!is.na(m$size_pub) & !is.na(m$size_fix) & m$size_pub > 1 & m$size_fix > 1 & ((m$size_pub %% 2) != (m$size_fix %% 2)))
  only_pub <- sum(!is.na(m$size_pub) & is.na(m$size_fix))
  only_pub_gt1 <- sum(!is.na(m$size_pub) & m$size_pub > 1 & is.na(m$size_fix))
  only_fix <- sum(is.na(m$size_pub) & !is.na(m$size_fix))

  fit_one <- function(df) {
    d <- df %>% filter(size > 1) %>%
      mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even"))) %>%
      left_join(gl, by = "glottocode")
    mod <- glmmTMB(parity ~ 1 + (1 | glottocode) + (1 | langfamily), data = d, family = "binomial")
    ci <- confint(mod)[1, 1:2]
    list(nsys = nrow(d), nlang = n_distinct(d$glottocode), raw_even = mean(d$parity == "even"),
         prob = logistic(fixef(mod)$cond[1]), lb = logistic(ci[1]), ub = logistic(ci[2]))
  }
  r_pub <- fit_one(s_pub)
  r_fix <- fit_one(s_fix)
  cat(sprintf("\n>>> %s (reproduces published CSV exactly? %s) <<<\n", cls_name, exact_match))
  cat(sprintf("  Total union systems: %d | changed=%d (%.1f%%) | parity flips (size>1 in both)=%d | only_pub=%d (gt1=%d) | only_fix=%d\n",
              nrow(m), changed, 100 * changed / nrow(m), flips_gt1, only_pub, only_pub_gt1, only_fix))
  cat(sprintf("  PUB (size>1): nsys=%4d, nlang=%4d, raw_even=%.4f, glmmTMB=%.4f [%.4f, %.4f]\n",
              r_pub$nsys, r_pub$nlang, r_pub$raw_even, r_pub$prob, r_pub$lb, r_pub$ub))
  cat(sprintf("  FIX (size>1): nsys=%4d, nlang=%4d, raw_even=%.4f, glmmTMB=%.4f [%.4f, %.4f]\n",
              r_fix$nsys, r_fix$nlang, r_fix$raw_even, r_fix$prob, r_fix$lb, r_fix$ub))
}

analyze_pair("parent_siblings", k_ps_pub, k_ps_fix)
analyze_pair("cousins", k_cous_pub, k_cous_fix)

cat("\n=== 2. CHECK KINBANK PARAMETERS COUNTS IN MAY 7 2025 SNAPSHOT ===\n")
cat("  Languages with misincluded niece types (mBD/mZD/fBD/fZD):", n_distinct(kf$Language_ID[kf$Parameter_ID %in% c("mBD","mZD","fBD","fZD")]), "\n")
cat("  Languages with omitted cousin types (mMBD/mMZD/fMBD/fMZD):", n_distinct(kf$Language_ID[kf$Parameter_ID %in% c("mMBD","mMZD","fMBD","fMZD")]), "\n")
cat("  Languages with omitted paternal uncle/aunt types (mFB/mFZ/fFB/fFZ):", n_distinct(kf$Language_ID[kf$Parameter_ID %in% c("mFB","mFZ","fFB","fFZ")]), "\n")
